"""16 focused regressions, offline; no real queue, network or GUI."""
import argparse
import ast
import contextlib
import hashlib
import importlib.util
import json
from pathlib import Path
import sqlite3
import subprocess
import tempfile
import types
import unittest
from unittest.mock import patch
import uuid
def load_kit(path):
    spec = importlib.util.spec_from_file_location('kit_candidate', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
def run_tests(kit, files):
    host = types.ModuleType('host_candidate')
    exec(compile(files['kit-firefox-host.py'], 'kit-firefox-host.py', 'exec'), host.__dict__)
    OLD = 'https://chatgpt.com/g/project-test/c/old-chat-1234'
    NEW = 'https://chatgpt.com/g/project-test/c/new-chat-1234'
    RAW = '<<<COMMIT kit: synthetic offline publication'
    SHA = 'a'*40
    COMMIT = 'b'*40
    class Tests(unittest.TestCase):
        def setUp(self):
            self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
            self.data = Path(self.tmp.name)
            for mod, name, value in [(kit,'DATA',self.data),(kit,'log',lambda *_:None),(host,'DATA',self.data)]:
                p = patch.object(mod,name,value); p.start(); self.addCleanup(p.stop)
            p=patch.object(kit,'_notice_output'); p.start(); self.addCleanup(p.stop)
            self.call('bind',url=NEW)
        def call(self, op, **kw):
            with contextlib.closing(host.db_open()) as d,d:
                return host.handle(d, dict(op=op,**kw))
        def outgoing(self, op, raw=RAW):
            return self.call('submitBlock',url=NEW,id=op,payload=raw)
        def rows(self, query, args=()):
            with contextlib.closing(kit.delivery_db()) as d:
                return d.execute(query,args).fetchall()
        def simulate_failure(self, stage, change_chat=False):
            op='op-'+str(uuid.uuid4()); self.assertEqual(self.outgoing(op)['state'],'pending')
            def failure(*args, **kwargs):
                if change_chat: self.call('bind',url=OLD)
                raise kit.GitTimeout(stage)
            with contextlib.closing(kit.history()) as db, patch.object(kit,'handle',side_effect=failure) as f:
                kit.process_outgoing(db); kit.process_outgoing(db); self.assertEqual(f.call_count,1)
            self.assertEqual(self.rows('SELECT state,payload FROM outgoing WHERE id=?',(op,)),[('failed','')])
            return op
        def test_timeout_classified_and_sanitized(self):
            with patch.object(kit.subprocess,'run',side_effect=subprocess.TimeoutExpired(['git','secret-url'],45)):
                with self.assertRaises(kit.GitTimeout) as error: kit.git(self.data,'fetch','secret-url')
            self.assertNotIn('secret-url',kit.operation_report('publication',error.exception))
            for stage in kit.GitTimeout.STAGES:
                msg=kit.operation_report('publication',kit.GitTimeout(stage))
                self.assertIn('GIT_TIMEOUT',msg); self.assertIn(kit.GitTimeout.STAGES[stage],msg)
        def test_prepare_fetch_45_and_no_push(self):
            def fake_git(cwd,*args,**kwargs):
                if args[0]=='fetch':
                    self.assertEqual(kwargs['timeout'],45); raise kit.GitTimeout()
            with patch.object(kit,'git',side_effect=fake_git) as g:
                with self.assertRaises(kit.GitTimeout): kit.prepare(self.data,'fake',('n','e'),self.data/'engine',('m',SHA,{},[],''),None)
            self.assertEqual([c.args[1] for c in g.call_args_list],['init','fetch'])
        def exercise_publication(self, failure_stage):
            # Drive the actual publication handler. Only external boundaries are mocked.
            push_calls=[]
            def fake_git(cwd,*args,**kwargs):
                if args[0]=='push':
                    push_calls.append(args)
                    if failure_stage=='push': raise kit.GitTimeout()
                return types.SimpleNamespace(returncode=0)
            def fake_prepare(*args):
                if failure_stage=='prepare': raise kit.GitTimeout()
                return (self.data,SHA,COMMIT,'synthetic diff',False)
            def fake_remote(*args):
                if failure_stage=='remote': raise kit.GitTimeout()
                return SHA
            def fake_refresh(*args):
                if failure_stage in ('verify','recovery'): raise kit.GitTimeout()
                return (self.data,COMMIT)
            with contextlib.closing(kit.history()) as db, contextlib.ExitStack() as stack:
                for name, kwargs in {
                    'parse':{'return_value':('synthetic',SHA,{},[], '')},
                    'repo_info':{'return_value':('fetch','push',('name','mail'),self.data/'engine')},
                    'sync_checkout':{'return_value':'simulated'},
                    'notify':{'return_value':False}, 'speak':{},
                    'prepare':{'side_effect':fake_prepare},
                    'publication_policy':{'return_value':(False,15,'test')},
                    'confirm_publication':{'return_value':True},
                    'remote_tip':{'side_effect':fake_remote},
                    'git':{'side_effect':fake_git}, 'refresh_agents':{'side_effect':fake_refresh},
                    'after_publish':{},
                }.items(): stack.enter_context(patch.object(kit,name,**kwargs))
                if failure_stage=='recovery':
                    db.execute("INSERT INTO publication_intent VALUES (?,?,?,'uncertain')",('digest',SHA,COMMIT)); db.commit()
                with self.assertRaises(kit.GitTimeout) as error: kit.handle(RAW,'digest',db,native_target=NEW)
                self.assertEqual(error.exception.stage,failure_stage)
                if failure_stage in ('prepare','remote','recovery'):
                    self.assertEqual(push_calls,[])
                else:
                    self.assertEqual(len(push_calls),1)
                    expected='published' if failure_stage=='verify' else 'uncertain'
                    self.assertEqual(db.execute('SELECT state FROM publication_intent').fetchone(),(expected,))
                    self.assertEqual(db.execute('SELECT state FROM publication_receipt').fetchone(),('awaiting_remote',))
        def test_handler_prepare_timeout(self): self.exercise_publication('prepare')
        def test_handler_remote_timeout(self): self.exercise_publication('remote')
        def test_handler_push_timeout(self): self.exercise_publication('push')
        def test_handler_verify_timeout(self): self.exercise_publication('verify')
        def test_handler_recovery_timeout(self): self.exercise_publication('recovery')
        def test_native_error_outside_doctor_and_duplicate(self):
            op=self.simulate_failure('prepare'); rid='publication-error-'+op
            self.assertEqual(self.outgoing(op)['state'],'failed')
            self.assertEqual(self.rows('SELECT id,target,state FROM jobs'),[(rid,NEW,'pending')])
            status=self.call('peek'); self.assertFalse(status['autoMode']); self.assertEqual(status['id'],rid)
            claim=self.call('claim',url=NEW,id=rid); self.assertIn('No se inició un push',claim['message']); self.assertIn(op,claim['message'])
            self.assertTrue(self.call('finish',id=rid,state='submitted')['ok'])
            self.assertIsNone(self.call('peek')['id'])
        def test_rebind_during_failure(self):
            self.simulate_failure('prepare',True)
            self.assertEqual(self.rows('SELECT id FROM jobs'),[]); self.assertEqual(self.call('peek')['target'],OLD)
        def test_background_doctor_filter_preserved(self):
            kit.queue_delivery('diag-error-'+uuid.uuid4().hex,NEW,'background diagnostic')
            self.assertIsNone(self.call('peek')['id'])
        def test_kde_timeout_noncritical(self):
            with patch.object(kit,'run',side_effect=kit.KitError('No se pudo completar notify-send: TimeoutExpired.')), patch.object(kit,'dialog') as dialog:
                self.assertFalse(kit.notify('Bloque detectado','Preparando',fallback=False)); dialog.assert_not_called()
        def test_uncertain_push_recovered_without_replay(self):
            with contextlib.closing(kit.history()) as db:
                db.execute("INSERT INTO publication_intent VALUES (?,?,?,'uncertain')",('digest',SHA,COMMIT))
                kit.remember_publication_receipt(db,COMMIT,NEW,15,'test'); db.commit()
                with patch.object(kit,'git',return_value=types.SimpleNamespace(returncode=0)) as g:
                    kit.recover_publications(db,self.data,COMMIT); kit.recover_publications(db,self.data,COMMIT)
                self.assertTrue(all(c.args[1]=='merge-base' for c in g.call_args_list))
                self.assertEqual(db.execute('SELECT state FROM publication_intent').fetchone(),('published',))
                self.assertEqual(db.execute('SELECT state FROM publication_receipt').fetchone(),('queued',))
            self.assertEqual(self.rows('SELECT id,state FROM jobs'),[('publication-'+COMMIT,'pending')])
        def test_multipart_backup(self):
            group='read-'+uuid.uuid4().hex
            with contextlib.closing(kit.delivery_db()) as d,d:
                for i in range(1,4): d.execute("INSERT INTO jobs VALUES (?,?,?,'pending','')",(f'{group}-p{i:04d}',OLD,f'part {i}'))
                original=d.execute('SELECT * FROM jobs ORDER BY id').fetchall()
            with patch('sys.stdin.isatty',return_value=True),patch('builtins.input',return_value='CONFIRMO'):
                kit.migrate_deliveries('old-chat-1234')
            self.assertEqual(self.rows('SELECT * FROM jobs ORDER BY id'),[(r[0],NEW,*r[2:]) for r in original])
            backup=next(self.data.glob('*.bak')); self.assertEqual(backup.stat().st_mode&0o777,0o600)
            with contextlib.closing(sqlite3.connect(backup)) as src, contextlib.closing(sqlite3.connect(self.data/'restored.sqlite3')) as dst:
                src.backup(dst); self.assertEqual(dst.execute('SELECT * FROM jobs ORDER BY id').fetchall(),original); self.assertEqual(dst.execute('PRAGMA integrity_check').fetchone(),('ok',))
        def test_poll_restart_and_recovery(self):
            def poll(error=None):
                with contextlib.closing(kit.history()) as db,patch.object(kit,'poll_completions',side_effect=error): return kit.poll_cycle(db)
            notice=kit.poll_notice
            def interrupted(id_,message):
                self.assertTrue(notice(id_,message)); raise RuntimeError('restart')
            error=kit.KitError('DNS: fallo simulado.')
            self.assertEqual(poll(error),30); self.assertEqual(self.rows('SELECT id FROM jobs'),[])
            with patch.object(kit,'poll_notice',side_effect=interrupted):
                with self.assertRaises(RuntimeError): poll(error)
            self.assertEqual(poll(error),120); self.assertEqual(len(self.rows('SELECT id FROM jobs')),1)
            with patch.object(kit,'poll_notice',side_effect=interrupted):
                with self.assertRaises(RuntimeError): poll()
            self.assertEqual(poll(),kit.POLL_SECONDS); self.assertEqual(len(self.rows('SELECT id FROM jobs')),2)
        def test_queue_restart_and_reconcile(self):
            op='op-'+str(uuid.uuid4()); self.outgoing(op,kit.OP_STATUS)
            class Stop(Exception): pass
            def restart():
                with patch.object(kit,'process_focus_request',side_effect=Stop):
                    with self.assertRaises(Stop): kit.watch()
            restart(); self.assertEqual(self.rows('SELECT state,payload FROM outgoing'),[('pending',kit.OP_STATUS)])
            with contextlib.closing(kit.delivery_db()) as d,d: d.execute("UPDATE outgoing SET state='processing'")
            restart(); self.assertEqual(self.rows('SELECT state,payload FROM outgoing'),[('uncertain','')])
            self.assertEqual(self.outgoing(op,kit.OP_STATUS)['state'],'uncertain')
            first='read-'+uuid.uuid4().hex; second='read-'+uuid.uuid4().hex
            kit.queue_delivery(first,NEW,'one'); kit.queue_delivery(second,NEW,'two')
            with patch.object(host,'boot_id',return_value='A'): self.assertTrue(self.call('claim',url=NEW,id=first)['ok'])
            with patch.object(host,'boot_id',return_value='B'):
                self.assertTrue(self.call('peek')['paused']); self.assertEqual(self.call('confirmSeen',url=NEW,ids=[first])['count'],1); self.assertEqual(self.call('peek')['id'],second)
        def test_nonpublication_timeout_stays_local(self):
            op='op-'+str(uuid.uuid4()); self.outgoing(op,kit.READ+'\ndocs/03-registro-de-decisiones.md\n'+kit.READ_END)
            with contextlib.closing(kit.history()) as db, patch.object(kit,'handle',side_effect=kit.GitTimeout()) as f:
                kit.process_outgoing(db); kit.process_outgoing(db); self.assertEqual(f.call_count,1)
            self.assertEqual(self.rows('SELECT state,payload FROM outgoing'),[('failed','')]); self.assertEqual(self.rows('SELECT id FROM jobs'),[])
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    return result.wasSuccessful(),result.testsRun

if __name__=='__main__':
    here=Path(__file__).resolve().parent
    kit=load_kit(here/'kit-local.py')
    ok,count=run_tests(kit,kit.FIREFOX_FILES)
    if not ok: raise SystemExit(1)
