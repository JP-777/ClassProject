"""Michi Update regression, offline with temporary state. No real install or network."""
import contextlib
import hashlib
import importlib.util
import json
import pathlib
import sqlite3
import subprocess
import sys
import tempfile
import types
import unittest
from unittest.mock import patch
import uuid

HERE=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('kit_update_candidate',HERE/'kit-local.py')
kit=importlib.util.module_from_spec(spec); spec.loader.exec_module(kit)
host=types.ModuleType('host_update_candidate')
exec(compile(kit.FIREFOX_FILES['kit-firefox-host.py'],'kit-firefox-host.py','exec'),host.__dict__)
OLD='https://chatgpt.com/g/project-test/c/old-chat-1234'
NEW='https://chatgpt.com/g/project-test/c/new-chat-1234'
COMMIT='a'*40

class Update(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.data=pathlib.Path(self.tmp.name)
        for m,n,v in [(kit,'DATA',self.data),(host,'DATA',self.data),(kit,'log',lambda *a:None)]:
            p=patch.object(m,n,v); p.start(); self.addCleanup(p.stop)
        p=patch.object(kit,'_notice_output'); p.start(); self.addCleanup(p.stop)
        self.call('bind',url=NEW)
        self.version='0.3.0-pre2.36.'+str(kit.update_version_number(kit.UPDATE_VERSION)+1)
        files={'manifest.json':json.dumps({'version':'0.3.36.'+self.version.rsplit('.',1)[1]}),
               'kit-firefox-host.py':'pass\n','content.js':'','background.js':''}
        self.source=('"""Kit Local '+self.version+': prueba"""\nFIREFOX_FILES = '+repr(files)+'\nraise RuntimeError("No ejecutar durante staging")\n').encode()
        self.contents={'kit-local.py':self.source,'test_stability.py':b'raise RuntimeError("no ejecutar")\n','test_update.py':b'pass\n'}
        self.digest=hashlib.sha256(self.source).hexdigest()
        self.raw=f'<<<KIT-UPDATE {self.version} {COMMIT} {self.digest}>>>'
    def call(self,op,**kw):
        with contextlib.closing(host.db_open()) as d,d: return host.handle(d,dict(op=op,**kw))
    def rows(self,q,args=()):
        with contextlib.closing(kit.delivery_db()) as d: return d.execute(q,args).fetchall()
    def stage(self):
        with patch.object(kit,'update_fetch_package',return_value=self.contents): kit.update_stage(self.raw,NEW)
        return kit.update_read_package(self.digest)
    def test_static_validation_never_executes(self):
        kit.update_inspect(self.source,self.version)
        with self.assertRaises(kit.OperationError): kit.update_inspect(self.source,kit.UPDATE_VERSION)
    def test_native_only_and_strict_grammar(self):
        self.assertIsNotNone(kit.UPDATE_RE.fullmatch(self.raw))
        self.assertFalse(kit.allowed_request(self.raw))
        for raw in [self.raw+'\nls',self.raw.replace(COMMIT,'https://example.com'),self.raw.replace(self.digest,'a'*63)]:
            self.assertIsNone(kit.UPDATE_RE.fullmatch(raw))
            with self.assertRaises(ValueError): self.call('submitBlock',url=NEW,id='op-'+str(uuid.uuid4()),payload=raw)
        op='op-'+str(uuid.uuid4())
        self.assertEqual(self.call('submitBlock',url=NEW,id=op,payload=self.raw)['state'],'pending')
        with contextlib.closing(kit.history()) as d,patch.object(kit,'update_fetch_package',return_value=self.contents): kit.process_outgoing(d)
        self.assertEqual(self.rows('SELECT state FROM outgoing'),[('processed',)])
        self.assertEqual(self.rows('SELECT id,state FROM jobs'),[('update-ready-'+self.digest,'pending')])
        with contextlib.closing(kit.history()) as d:
            with self.assertRaises(kit.OperationError): kit.handle(self.raw,'x',d)
    def test_fetch_requires_main_and_hash(self):
        with patch.object(kit,'refresh_agents',return_value=(self.data,COMMIT)),patch.object(kit,'git',return_value=types.SimpleNamespace(returncode=1)),patch.object(kit,'blob') as b:
            with self.assertRaises(kit.OperationError): kit.update_fetch_package(self.version,COMMIT,self.digest)
            b.assert_not_called()
        def fake_blob(repo,commit,path): return self.contents[path.rsplit('/',1)[1]].decode()
        with patch.object(kit,'refresh_agents',return_value=(self.data,COMMIT)),patch.object(kit,'git',return_value=types.SimpleNamespace(returncode=0)),patch.object(kit,'blob',side_effect=fake_blob):
            self.assertEqual(kit.update_fetch_package(self.version,COMMIT,self.digest),self.contents)
            with self.assertRaises(kit.OperationError): kit.update_fetch_package(self.version,COMMIT,'b'*64)
    def test_stage_idempotent_and_tamper(self):
        folder,meta=self.stage(); self.stage()
        self.assertEqual(len(self.rows('SELECT id FROM jobs')),1)
        self.assertEqual(folder.stat().st_mode&0o777,0o700)
        self.assertEqual((folder/'kit-local.py').stat().st_mode&0o777,0o600)
        (folder/'test_update.py').write_bytes(b'altered')
        with self.assertRaises(kit.OperationError): kit.update_read_package(self.digest)
    def test_rebind_and_no_downgrade(self):
        def rebind(*a): self.call('bind',url=OLD); return self.contents
        with patch.object(kit,'update_fetch_package',side_effect=rebind):
            with self.assertRaises(kit.OperationError): kit.update_stage(self.raw,NEW)
        self.assertEqual(self.rows('SELECT id FROM jobs'),[])
        self.call('bind',url=NEW)
        with patch.object(kit,'update_fetch_package') as fetch:
            with self.assertRaises(kit.OperationError): kit.update_stage(self.raw.replace(self.version,kit.UPDATE_VERSION),NEW)
            fetch.assert_not_called()
    def test_failure_receipt_outside_doctor(self):
        op='op-'+str(uuid.uuid4()); self.call('submitBlock',url=NEW,id=op,payload=self.raw)
        with contextlib.closing(kit.history()) as d,patch.object(kit,'update_fetch_package',side_effect=kit.OperationError('UPDATE_REJECTED','test')): kit.process_outgoing(d); kit.process_outgoing(d)
        self.assertEqual(self.rows('SELECT id,state FROM jobs'),[('update-error-'+op,'pending')])
        self.assertEqual(self.rows('SELECT state FROM outgoing'),[('failed',)])
    def test_invalid_base_classified(self):
        msg=kit.operation_report('publication',kit.OperationError('BASE_MISMATCH','Base distinta.'))
        self.assertIn('BASE_MISMATCH',msg); self.assertNotIn('UNKNOWN',msg)
    def test_idle_guards_and_no_historical_capture_loss(self):
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("INSERT INTO jobs VALUES ('eyes-old',?,'old','uncertain','')",(NEW,))
        kit.update_idle()
        with contextlib.closing(kit.history()) as d,d:
            d.execute("INSERT INTO publication_intent VALUES ('digest',?,?, 'uncertain')",('a'*40,'b'*40))
        with self.assertRaises(kit.OperationError): kit.update_idle()
        self.assertEqual(self.rows('SELECT state FROM jobs'),[('uncertain',)])
    def test_install_requires_tty_and_consent(self):
        self.stage()
        with patch('sys.stdin.isatty',return_value=False),patch.object(kit.subprocess,'run') as r:
            with self.assertRaises(kit.OperationError): kit.update_install(self.digest)
            r.assert_not_called()
        with patch('sys.stdin.isatty',return_value=True),patch('builtins.input',return_value='NO'),patch.object(kit,'update_fetch_package',return_value=self.contents),patch.object(kit.subprocess,'run') as r:
            kit.update_install(self.digest); r.assert_not_called()
    def test_install_and_rollback_simulated(self):
        self.stage(); current=self.data/'kit-local.py'; current.write_bytes(b'old')
        def exercise(fail):
            current.write_bytes(b'old'); calls=[]
            def fake_run(args,**kw):
                p=pathlib.Path(args[1]); calls.append(p.name)
                if args[-1]=='install':
                    if p.name.startswith('rollback-'): current.write_bytes(p.read_bytes())
                    else:
                        current.write_bytes(self.source)
                        if fail: raise subprocess.CalledProcessError(1,args)
                return types.SimpleNamespace(returncode=0)
            with patch.object(kit,'__file__',str(current)),patch('sys.stdin.isatty',return_value=True),patch('builtins.input',side_effect=['PROBAR '+self.version,'INSTALAR '+self.version]),patch.object(kit,'update_fetch_package',return_value=self.contents),patch.object(kit,'run',return_value=types.SimpleNamespace(returncode=0)),patch.object(kit.shutil,'which',return_value=None),patch.object(kit.subprocess,'run',side_effect=fake_run):
                if fail:
                    with self.assertRaises(kit.OperationError): kit.update_install(self.digest)
                    self.assertEqual(current.read_bytes(),b'old'); self.assertTrue(any(n.startswith('rollback-') for n in calls))
                else:
                    kit.update_install(self.digest); self.assertEqual(current.read_bytes(),self.source)
            self.assertEqual(calls[:2],['test_stability.py','test_update.py'])
        exercise(True); exercise(False)
        self.assertIn(('update-installed-'+self.digest,'pending'),self.rows('SELECT id,state FROM jobs'))


class Notices(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.data=pathlib.Path(self.tmp.name)
        self.output=unittest.mock.Mock()
        for n,v in [('DATA',self.data),('log',lambda *_:None),('_notice_output',self.output)]:
            p=patch.object(kit,n,v); p.start(); self.addCleanup(p.stop)
    def test_error_once_and_sanitized(self):
        raw='<<<COMMIT kit: confidential path'
        report='Código: BASE_MISMATCH. secret-url'
        kit.native_failure_notice('op-1',raw,NEW,report,False)
        kit.native_failure_notice('op-1',raw,NEW,report,False)
        self.output.assert_called_once_with('base-error')
        self.assertNotIn('secret-url',str(kit._NOTICE_TEXT))
    def test_update_rejection_and_exact_retry(self):
        raw='example update'
        kit.native_failure_notice('op-1',raw,NEW,'Código: UPDATE_REJECTED.',True)
        kit.prepared_update_notice(raw,NEW,'a'*64)
        kit.prepared_update_notice(raw,NEW,'a'*64)
        self.assertEqual([c.args[0] for c in self.output.call_args_list],['update-error','update-recovered'])
    def test_update_recovery_after_prior_preparation(self):
        raw='example update'; digest='a'*64
        kit.prepared_update_notice(raw,NEW,digest)
        kit.native_failure_notice('op-2',raw,NEW,'Código: UPDATE_REJECTED.',True)
        kit.prepared_update_notice(raw,NEW,digest)
        kit.prepared_update_notice(raw,NEW,digest)
        self.assertEqual([c.args[0] for c in self.output.call_args_list],['update-ready','update-error','update-recovered'])
    def test_publication_recovery_only_for_same_documents(self):
        raw='<<<COMMIT kit: example\n<<<BASE '+'a'*40+'\n<<<ARCHIVO docs/test.md\n# Test\n>>>FIN'
        fixed=raw.replace('a'*40,'b'*40)
        kit.native_failure_notice('op-1',raw,NEW,'Código: BASE_MISMATCH.',False)
        kit.track_publication_notice('1'*40,NEW,fixed.replace('# Test','# Other'))
        kit.confirmed_publication_notice('1'*40)
        kit.track_publication_notice('2'*40,OLD,fixed)
        kit.confirmed_publication_notice('2'*40)
        kit.track_publication_notice('3'*40,NEW,fixed)
        kit.confirmed_publication_notice('3'*40); kit.confirmed_publication_notice('3'*40)
        self.assertEqual([c.args[0] for c in self.output.call_args_list],['base-error','publication-ok','publication-ok','publication-recovered'])
    def test_no_notice_for_untracked_old_commit(self):
        kit.confirmed_publication_notice('4'*40)
        self.output.assert_not_called()
    def test_failed_output_does_not_change_operation(self):
        self.output.side_effect=RuntimeError('simulated audio/window')
        kit.native_failure_notice('op-1','test',NEW,'Código: GIT_TIMEOUT.',False)
        kit.native_failure_notice('op-1','test',NEW,'Código: GIT_TIMEOUT.',False)
        self.output.assert_called_once_with('timeout-error')
    def test_database_private_and_no_document_body(self):
        kit.native_failure_notice('op-1','SECRET_DOCUMENT',NEW,'Código: UNKNOWN.',False)
        path=self.data/'operation-notices.sqlite3'
        self.assertEqual(path.stat().st_mode&0o777,0o600)
        self.assertNotIn(b'SECRET_DOCUMENT',path.read_bytes())


class ThemedNotices(unittest.TestCase):
    def test_fixed_notice_uses_existing_theme_and_three_seconds(self):
        with patch.object(kit,'timed_dialog') as d,patch.object(kit,'_voice_queue') as q,patch.object(kit,'speak') as voice:
            for event,(title,phrase) in kit._NOTICE_TEXT.items():
                kit._notice_visual(event)
                d.assert_called_with('--msgbox',title+'\n\n'+phrase,manual=False,seconds=3,notice_event=event)
            self.assertEqual(q.join.call_count,len(kit._NOTICE_TEXT))
            voice.assert_not_called()
    def test_unknown_event_is_not_an_action(self):
        with patch.object(kit,'timed_dialog') as d,patch.object(kit,'speak') as voice:
            with self.assertRaises(kit.KitError): kit._notice_visual('arbitrary command')
            d.assert_not_called(); voice.assert_not_called()
        self.assertFalse(kit.allowed_request('<<<KIT-NOTICE-WINDOW>>>'))
    def test_visual_failure_keeps_voice_and_no_action(self):
        with patch.object(kit,'timed_dialog',side_effect=RuntimeError('no display')),patch.object(kit,'_voice_thread',None),patch.object(kit,'_voice_queue') as q,patch.object(kit,'speak') as voice,patch.object(kit,'notify') as n,patch.object(kit,'log'):
            kit._notice_visual('base-error')
            title,phrase=kit._NOTICE_TEXT['base-error']
            voice.assert_called_once_with(phrase); n.assert_called_once_with(title,phrase,fallback=False); q.join.assert_called_once()
    def test_no_duplicate_voice_if_window_fails_after_audio_started(self):
        with patch.object(kit,'timed_dialog',side_effect=RuntimeError('late failure')),patch.object(kit,'_voice_thread',object()),patch.object(kit,'_voice_queue'),patch.object(kit,'speak') as voice,patch.object(kit,'notify'),patch.object(kit,'log'):
            kit._notice_visual('publication-ok'); voice.assert_not_called()
    def test_worker_launches_fixed_local_child_and_does_not_speak_twice(self):
        q=unittest.mock.Mock(); q.get.side_effect=[('publication-recovered',kit.time.monotonic()),StopIteration()]
        with patch.object(kit,'_notice_windows',q),patch.object(kit.subprocess,'run') as r,patch.object(kit,'speak') as voice:
            with self.assertRaises(StopIteration): kit._notice_window_worker()
            args=r.call_args.args[0]
            self.assertEqual(args,[sys.executable,str(pathlib.Path(kit.__file__).resolve()),'notice-window','publication-recovered'])
            self.assertEqual(r.call_args.kwargs['timeout'],120)
            q.task_done.assert_called_once(); voice.assert_not_called()
    def test_notice_output_only_queues_event(self):
        q=unittest.mock.Mock(); worker=unittest.mock.Mock(); worker.is_alive.return_value=True
        with patch.object(kit,'_notice_windows',q),patch.object(kit,'_notice_window_thread',worker),patch.object(kit,'speak') as voice:
            kit._notice_output('publication-ok'); kit._notice_output('arbitrary command')
            self.assertEqual(q.put_nowait.call_count,1); self.assertEqual(q.put_nowait.call_args.args[0][0],'publication-ok'); voice.assert_not_called()


class GuiUpdateAndDownload(unittest.TestCase):
    def test_gui_approval_never_timed(self):
        meta={'version':'0.3.0-pre2.36.10','commit':'a'*40}
        with patch.object(kit,'timed_dialog',return_value=True) as d:
            self.assertTrue(kit.update_gui_approval(meta,'b'*64)); self.assertTrue(kit.update_gui_approval(meta,'b'*64,True))
            self.assertEqual([x.kwargs for x in d.call_args_list],[{'manual':True},{'manual':True}])
            self.assertIn('Probar',d.call_args_list[0].args); self.assertIn('Instalar',d.call_args_list[1].args)
    def test_download_grammar(self):
        valid='<<<KIT-DOWNLOAD michi-download-test-1234abcd.txt '+'a'*64+'>>>'
        self.assertIsNotNone(host.DOWNLOAD_RE.fullmatch(valid))
        for bad in [valid.replace('michi-download-test-','../michi-download-test-'),valid.replace('.txt','.sh'),valid+'\nls']: self.assertIsNone(host.DOWNLOAD_RE.fullmatch(bad))
        self.assertFalse(kit.allowed_request(valid))
    def test_download_reject_future_version(self):
        bad='<<<KIT-DOWNLOAD kit-local-pre2.36.'+str(kit.update_version_number(kit.UPDATE_VERSION)+2)+'-generar.py '+'a'*64+'>>>'
        self.assertIsNone(host.DOWNLOAD_RE.fullmatch(bad))
    def test_download_accept_next_version(self):
        valid='<<<KIT-DOWNLOAD kit-local-pre2.36.'+str(kit.update_version_number(kit.UPDATE_VERSION)+1)+'-generar.py '+'a'*64+'>>>'
        self.assertIsNotNone(host.DOWNLOAD_RE.fullmatch(valid))
    def test_download_claim_one_shot_and_verified_receipt(self):
        with tempfile.TemporaryDirectory() as td,patch.object(host,'DATA',pathlib.Path(td)),patch.object(host,'gui_busy',return_value=False),patch.object(host.os.path,'lexists',return_value=False):
            with contextlib.closing(host.db_open()) as d,d:
                host.handle(d,{'op':'bind','url':NEW})
                payload='<<<KIT-DOWNLOAD michi-download-test-1234abcd.txt '+'a'*64+'>>>'
                m={'op':'downloadClaim','url':NEW,'id':'op-'+str(uuid.uuid4()),'payload':payload}
                self.assertFalse(host.handle(d,m)['ok'])
                d.execute("INSERT INTO settings VALUES ('download_arm',?)",(json.dumps({'target':NEW,'expires':host.time.time()+60}),))
                self.assertTrue(host.handle(d,m)['ok']); self.assertFalse(host.handle(d,m)['ok'])
                with patch.object(host,'download_file',return_value='a'*64): host.download_poll(d,NEW); host.download_poll(d,NEW)
                self.assertEqual(d.execute('SELECT state FROM download_attempt').fetchall(),[('verified',)])
                self.assertEqual(d.execute('SELECT id FROM jobs').fetchall(),[('download-'+m['id'],)])
    def test_download_mismatch_is_failure(self):
        with tempfile.TemporaryDirectory() as td,patch.object(host,'DATA',pathlib.Path(td)):
            with contextlib.closing(host.db_open()) as d,d:
                d.execute("INSERT INTO download_attempt VALUES (?,?,?,?,?,'pending')",('op-test',NEW,'michi-download-test-1234abcd.txt','a'*64,host.time.time()-1))
                with patch.object(host,'download_file',return_value='b'*64): host.download_poll(d,NEW)
                self.assertEqual(d.execute('SELECT state FROM download_attempt').fetchone(),('failed',))
                self.assertIn('No ejecutar',d.execute('SELECT message FROM jobs').fetchone()[0])
    def test_file_hash_and_symlink(self):
        with tempfile.TemporaryDirectory() as td,patch.object(host.Path,'home',return_value=pathlib.Path(td)):
            p=pathlib.Path(td)/'Downloads'; p.mkdir(); f=p/'michi-download-test-1234abcd.txt'; f.write_bytes(b'test')
            self.assertEqual(host.download_file(f.name),hashlib.sha256(b'test').hexdigest()); f.unlink(); f.symlink_to('/etc/passwd')
            with self.assertRaises(OSError): host.download_file(f.name)


class IntegratedFlow(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.data=pathlib.Path(self.tmp.name)
        for m,n,v in [(kit,'DATA',self.data),(host,'DATA',self.data),(kit,'log',lambda *_:None)]:
            p=patch.object(m,n,v); p.start(); self.addCleanup(p.stop)
        with contextlib.closing(host.db_open()) as d,d: host.handle(d,{'op':'bind','url':NEW})
    def job(self,id_,target=NEW,state='uncertain',message='PRIVATE BODY',image=False):
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute('INSERT INTO jobs (id,target,message,state) VALUES (?,?,?,?)',(id_,target,message,state))
            if image: d.execute('INSERT INTO images VALUES (?,?)',(id_,b'private'))
    def rows(self,q,args=()):
        with contextlib.closing(kit.delivery_db()) as d: return d.execute(q,args).fetchall()
    def test_report_current_chat_metadata_only(self):
        self.job('eyes-a',image=True); self.job('eyes-other',OLD)
        rid,counts,other=kit.queue_report(NEW)
        self.assertEqual((counts,other),([('uncertain',1)],1))
        msg=self.rows('SELECT message FROM jobs WHERE id=?',(rid,))[0][0]
        self.assertIn('eyes-a',msg); self.assertNotIn('eyes-other',msg); self.assertNotIn('PRIVATE BODY',msg)
    def test_report_window_is_themed_three_seconds(self):
        with patch.object(kit,'timed_dialog') as dialog: kit.delivery_status()
        self.assertEqual(dialog.call_args.kwargs,{'manual':False,'seconds':3,'notice_event':'queue-report'})
    def test_resolution_cancel_idempotent_preserves_image(self):
        self.job('eyes-a',image=True); rid,_,_=kit.queue_report(NEW)
        raw=f'<<<KIT-DELIVERY-RESOLVE {rid} eyes-a cancelled>>>'
        kit.queue_resolve(raw,NEW); kit.queue_resolve(raw,NEW)
        self.assertEqual(self.rows("SELECT state FROM jobs WHERE id='eyes-a'"),[('cancelled',)])
        self.assertEqual(self.rows('SELECT jpeg FROM images'),[(b'private',)])
        self.assertEqual(len(self.rows("SELECT id FROM jobs WHERE id LIKE 'queue-resolution-%'")),1)
    def test_resolution_rejects_stale_cross_chat_and_image_retry(self):
        self.job('eyes-a',image=True); self.job('other',OLD); self.job('text-a')
        rid,_,_=kit.queue_report(NEW)
        with contextlib.closing(kit.delivery_db()) as d,d: d.execute("UPDATE jobs SET note='changed' WHERE id='text-a'")
        for job,act in [('eyes-a','retry'),('other','cancelled'),('text-a','submitted')]: kit.queue_resolve(f'<<<KIT-DELIVERY-RESOLVE {rid} {job} {act}>>>',NEW)
        self.assertEqual(self.rows("SELECT state FROM jobs WHERE id IN ('eyes-a','other','text-a')"),[('uncertain',)]*3)
    def test_expired_snapshot_and_native_only(self):
        self.job('text-a'); rid,_,_=kit.queue_report(NEW)
        with contextlib.closing(kit.delivery_db()) as d,d: d.execute('UPDATE queue_snapshot SET expires=0')
        raw=f'<<<KIT-DELIVERY-RESOLVE {rid} text-a submitted>>>'
        self.assertFalse(kit.allowed_request(raw)); self.assertTrue(host.QUEUE_RESOLVE_RE.fullmatch(raw))
        kit.queue_resolve(raw,NEW); self.assertEqual(self.rows("SELECT state FROM jobs WHERE id='text-a'"),[('uncertain',)])
    def test_update_launch_once_after_receipt_submitted(self):
        sha='a'*64; kit.flow_schedule_update(sha,NEW)
        self.job('update-ready-'+sha,state='pending')
        with patch.object(kit.subprocess,'run') as run:
            kit.flow_tick(); run.assert_not_called()
            with contextlib.closing(kit.delivery_db()) as d,d: d.execute("UPDATE jobs SET state='submitted' WHERE id=?",('update-ready-'+sha,))
            kit.flow_tick(); kit.flow_tick(); run.assert_called_once()
            self.assertEqual(run.call_args.args[0][-2:],['auto-flow','update-'+sha]); self.assertIn('systemd-run',run.call_args.args[0])
    def test_build_launch_only_verified_next_generator(self):
        ident='op-'+str(uuid.uuid4()); sha='b'*64; name='kit-local-pre2.36.'+str(kit.update_version_number(kit.UPDATE_VERSION)+1)+'-generar.py'
        with contextlib.closing(host.db_open()) as d,d:
            d.execute("INSERT INTO download_attempt VALUES (?,?,?,?,?,'verified')",(ident,NEW,name,sha,host.time.time()+90))
            d.execute("INSERT INTO download_attempt VALUES (?,?,?,?,?,'verified')",('op-'+str(uuid.uuid4()),NEW,'michi-download-test-1234abcd.txt',sha,host.time.time()+90))
        self.job('download-'+ident,state='submitted')
        with patch.object(kit.subprocess,'run') as run: kit.flow_tick(); kit.flow_tick(); run.assert_called_once()
        self.assertEqual(self.rows('SELECT kind,state FROM flow_launch'),[('build','launched')])
    def test_rebound_flow_does_not_execute(self):
        sha='a'*64; kit.flow_schedule_update(sha,NEW)
        with contextlib.closing(kit.delivery_db()) as d,d: d.execute("UPDATE flow_launch SET state='launched'")
        with contextlib.closing(host.db_open()) as d,d: host.handle(d,{'op':'bind','url':OLD})
        with patch.object(kit,'update_install') as install: kit.flow_execute('update-'+sha); install.assert_not_called()
    def test_download_arm_requires_local_click(self):
        raw='<<<KIT-DOWNLOAD-ARM>>>'
        self.assertFalse(kit.allowed_request(raw))
        with patch.object(kit,'timed_dialog',return_value=False) as dialog:
            kit.download_arm(NEW)
            self.assertTrue(dialog.call_args.kwargs['manual'])
        self.assertEqual(self.rows("SELECT value FROM settings WHERE key='download_arm'"),[])
        with patch.object(kit,'timed_dialog',side_effect=[True,True]) as dialog:
            kit.download_arm(NEW)
            self.assertTrue(dialog.call_args_list[0].kwargs['manual'])
        arm=json.loads(self.rows("SELECT value FROM settings WHERE key='download_arm'")[0][0]); self.assertEqual(arm['target'],NEW)
        self.assertEqual(len(self.rows("SELECT id FROM jobs WHERE id LIKE 'download-arm-%'")),2)
    def test_embedded_build_requires_exact_digest(self):
        ns={'__name__':'kit_build_test'}; exec(compile(kit.MICHI_BUILD_SOURCE,'embedded','exec'),ns)
        with tempfile.TemporaryDirectory() as td:
            f=pathlib.Path(td)/'candidate.py'; f.write_bytes(b'pass')
            with self.assertRaises(ValueError): ns['verified_generator'](f,'a'*64)
            self.assertEqual(ns['verified_generator'](f,hashlib.sha256(b'pass').hexdigest()),b'pass')

class QueueLane(unittest.TestCase):
    def test_paused_report_lane_cannot_claim_normal_jobs(self):
        with tempfile.TemporaryDirectory() as td,patch.object(host,'DATA',pathlib.Path(td)),patch.object(host,'gui_busy',return_value=False):
            with contextlib.closing(host.db_open()) as d,d:
                host.handle(d,{'op':'bind','url':NEW})
                d.execute("INSERT INTO jobs (id,target,message,state) VALUES ('text-blocked',?,'private','uncertain')",(NEW,))
                d.execute("INSERT INTO jobs (id,target,message,state) VALUES ('normal',?,'normal','pending')",(NEW,))
                d.execute("INSERT INTO jobs (id,target,message,state) VALUES ('queue-report-test',?,'metadata','pending')",(NEW,))
                peek=host.handle(d,{'op':'peek'}); self.assertTrue(peek['paused']); self.assertTrue(peek['queueLane']); self.assertEqual(peek['id'],'queue-report-test')
                with self.assertRaises(ValueError): host.handle(d,{'op':'claim','url':NEW,'id':'normal'})
                self.assertTrue(host.handle(d,{'op':'claim','url':NEW,'id':'queue-report-test'})['ok'])
                self.assertIsNone(host.handle(d,{'op':'peek'})['id'])


class Michi11(unittest.TestCase):
    def test_merge_grammar(self):
        raw='<<<KIT-MERGE 12 '+'a'*40+' '+'b'*40+' '+'c'*64+'>>>'
        self.assertIsNotNone(kit.MICHI_MERGE_RE.fullmatch(raw)); self.assertIsNotNone(host.MICHI_MERGE_RE.fullmatch(raw))
        self.assertFalse(kit.allowed_request(raw))
        for bad in (raw+'\nls',raw.replace(' 12 ',' 0 '),raw.replace('a'*40,'../a')):
            self.assertIsNone(kit.MICHI_MERGE_RE.fullmatch(bad)); self.assertIsNone(host.MICHI_MERGE_RE.fullmatch(bad))
    def test_pr_validate(self):
        p={'state':'open','draft':False,'head':{'repo':{'full_name':kit.MICHI_REPO},'ref':'kit-local/pre2.36.12','sha':'a'*40},'base':{'repo':{'full_name':kit.MICHI_REPO},'ref':'main','sha':'b'*40}}
        kit.michi_pr_validate(p,'kit-local/pre2.36.12','a'*40,'b'*40)
        for key,value in [('state','closed'),('draft',True)]:
            q=dict(p); q[key]=value
            with self.assertRaises(kit.KitError): kit.michi_pr_validate(q,'kit-local/pre2.36.12','a'*40,'b'*40)
        with self.assertRaises(kit.KitError): kit.michi_pr_validate(p,'kit-local/pre2.36.12','d'*40,'b'*40)
    def test_sandbox_missing_is_closed(self):
        with patch.object(kit.shutil,'which',return_value=None):
            with self.assertRaises(kit.KitError): kit.michi_sandbox(pathlib.Path('/tmp'),['/usr/bin/python3','-V'])
    def test_sandbox_arguments(self):
        with tempfile.TemporaryDirectory() as td,patch.object(kit.shutil,'which',return_value='/usr/bin/bwrap'):
            a=kit.michi_sandbox(pathlib.Path(td),['/usr/bin/python3','/work/test_update.py'])
            self.assertIn('--unshare-all',a); self.assertIn('--clearenv',a); self.assertEqual(a[a.index('--setenv')+1:a.index('--setenv')+3],['HOME','/work/home']); self.assertNotIn('/work/home',a[:a.index('--setenv')]); self.assertEqual(a.count('--bind'),1); self.assertEqual(a[a.index('--bind')+1:a.index('--bind')+3],[str(pathlib.Path(td).resolve()),'/work'])
            self.assertEqual(a[-3:],['--','/usr/bin/python3','/work/test_update.py'])
    def test_reviewed_timers(self):
        meta={'version':'0.3.0-pre2.36.12','commit':'a'*40,'target':NEW}
        with patch.object(kit,'michi_reviewed_update',return_value=True),patch.object(kit,'timed_dialog',return_value=True) as d:
            kit.update_gui_approval(meta,'b'*64); kit.update_gui_approval(meta,'b'*64,True)
            self.assertEqual([x.kwargs for x in d.call_args_list],[{'manual':False,'seconds':3}]*2)
    def test_review_record_required(self):
        with tempfile.TemporaryDirectory() as td,patch.object(kit,'DATA',pathlib.Path(td)):
            meta={'target':NEW,'commit':'a'*40}
            self.assertFalse(kit.michi_reviewed_update(meta,'b'*64))
            with contextlib.closing(kit.delivery_db()) as d,d:
                kit.michi_tables(d); d.execute('INSERT INTO michi_pr VALUES (?,?,?,?,?,?,?,?)',(12,NEW,'kit-local/pre2.36.12','c'*40,'d'*40,'b'*64,'merged','a'*40))
            self.assertTrue(kit.michi_reviewed_update(meta,'b'*64)); self.assertFalse(kit.michi_reviewed_update(meta,'c'*64)); self.assertFalse(kit.michi_reviewed_update({'target':OLD,'commit':'a'*40},'b'*64))


class Michi12Diagnostics(unittest.TestCase):
    def test_build_evidence_no_raw_output(self):
        with tempfile.TemporaryDirectory() as td,patch.object(kit,'DATA',pathlib.Path(td)):
            folder=pathlib.Path(td)/'build-logs'; folder.mkdir(); p=folder/'michi-build-test.log'
            p.write_text('token=SECRET-DO-NOT-SEND\nFAIL: test_sandbox_arguments (suite.Test)\nRan 45 tests in 0.489s\nFAILED (failures=1)\n'); p.chmod(0o600)
            report=kit.michi_build_evidence(p,1,False)
            self.assertEqual(report['failed'],['test_sandbox_arguments']); self.assertEqual(report['tests'],45); self.assertEqual(report['failures'],1)
            self.assertNotIn('SECRET',json.dumps(report))
            p.unlink(); p.symlink_to('/etc/passwd'); self.assertEqual(kit.michi_build_evidence(p,1,False)['failed'],[])
    def test_build_status_bound_chat(self):
        with tempfile.TemporaryDirectory() as td,patch.object(kit,'DATA',pathlib.Path(td)),patch.object(kit,'log'):
            with contextlib.closing(kit.delivery_db()) as d,d: d.execute("INSERT INTO settings VALUES ('target',?)",(NEW,))
            kit.michi_build_failure(NEW,'generation',ValueError('SECRET'),{'failed':['test_sandbox_arguments'],'returncode':1})
            status=kit.michi_status(NEW); self.assertIn('generation',status); self.assertIn('test_sandbox_arguments',status); self.assertNotIn('SECRET',status)
            with self.assertRaises(kit.KitError): kit.michi_status(OLD)


class Michi13Diagnostics(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.data=pathlib.Path(self.tmp.name)
        for name,value in [('DATA',self.data),('log',lambda *_:None)]:
            p=patch.object(kit,name,value); p.start(); self.addCleanup(p.stop)
        self.base='a'*40; self.head='b'*40; self.merge='c'*40; self.source='reviewed source'
        self.digest=hashlib.sha256(self.source.encode()).hexdigest()
        self.branch='kit-local/pre2.36.'+str(kit.update_version_number(kit.UPDATE_VERSION)+1)
        self.raw=f'<<<KIT-MERGE 23 {self.head} {self.base} {self.digest}>>>'
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("INSERT INTO settings VALUES ('target',?)",(NEW,))
            kit.michi_tables(d); d.execute('INSERT INTO michi_pr VALUES (?,?,?,?,?,?,?,?)',(23,NEW,self.branch,self.head,self.base,self.digest,'review',''))
    def rows(self,sql,args=()):
        with contextlib.closing(kit.delivery_db()) as d: return d.execute(sql,args).fetchall()
    def report(self):
        return json.loads(self.rows('SELECT report FROM michi_diagnostics ORDER BY rowid DESC LIMIT 1')[0][0])
    def pr(self,merged=False):
        return {'number':23,'state':'closed' if merged else 'open','merged':merged,'draft':False,'mergeable':True,'mergeable_state':'clean','changed_files':1,'merge_commit_sha':self.merge,'head':{'repo':{'full_name':kit.MICHI_REPO},'ref':self.branch,'sha':self.head},'base':{'repo':{'full_name':kit.MICHI_REPO},'ref':'main','sha':self.base}}
    def test_native_diagnostic_queries(self):
        for command in kit.MICHI_QUERIES:
            self.assertIn(command,host.REMOTE_COMMANDS)
            with self.assertRaises(kit.KitError): kit.handle(command,'x',None)
        with self.assertRaises(kit.KitError): kit.michi13_query(OLD,'test')
        kit.handle('<<<KIT-DIAG-TEST>>>','x',None,native_target=NEW)
        r=self.report(); self.assertEqual(r['reason'],'controlled_failure'); self.assertFalse(r['write_started'])
    def test_merge_report_and_no_raw_secrets(self):
        e=kit.MichiGhError(1,b'private token ghp_SECRET HTTP 403')
        kit.michi13_failure(NEW,'merge','merge_api',e,reference=23,write_started=True)
        r=self.report(); self.assertEqual(r['http_status'],403); self.assertEqual(r['returncode'],1); self.assertTrue(r['write_started'])
        self.assertNotIn('SECRET',json.dumps(self.rows('SELECT message FROM jobs')))
        kit.michi13_failure(OLD,'merge','merge_api',e,reference=23)
        self.assertEqual(len(self.rows('SELECT id FROM michi_diagnostics')),1)
    def test_external_merge_view_no_authorization(self):
        def gh(*args):
            endpoint=args[-1]
            if '/git/commits/' in endpoint: return json.dumps({'parents':[{'sha':self.base},{'sha':self.head}]})
            if '/git/ref/heads/main' in endpoint: return json.dumps({'object':{'sha':self.merge}})
            raise AssertionError('unexpected query')
        with patch.object(kit,'michi_pr_view',return_value=self.pr(True)),patch.object(kit,'michi_gh',side_effect=gh): kit.michi13_query(NEW,'merge')
        msg=self.rows('SELECT message FROM jobs')[0][0]
        self.assertIn('external_merged',msg); self.assertIn('query_authorizes_install',msg)
        self.assertEqual(self.rows('SELECT state,merged FROM michi_pr'),[('review','')])
        self.assertFalse(kit.michi_reviewed_update({'target':NEW,'commit':self.merge},self.digest))
    def test_wait_delivery_does_not_clear_claim_or_lease(self):
        with contextlib.closing(kit.delivery_db()) as d,d: d.execute("INSERT INTO jobs (id,target,message,state) VALUES ('other',?,'PRIVATE','claimed')",(OLD,))
        self.assertEqual(kit.michi13_wait_delivery(NEW,seconds=0),'delivery_claimed')
        self.assertEqual(self.rows('SELECT state FROM jobs'),[('claimed',)])
        with contextlib.closing(kit.delivery_db()) as d,d: d.execute("INSERT INTO settings VALUES ('eyes_auto_lease','private-lease')")
        self.assertEqual(kit.michi13_wait_delivery(NEW,seconds=0),'eyes_active')
    def test_second_verification_failure_no_write(self):
        def gh(*args):
            endpoint=args[-1]
            if endpoint.endswith('/git/ref/heads/main'): return json.dumps({'object':{'sha':self.base}})
            if endpoint.endswith('/files?per_page=100'): return json.dumps([{'filename':'tools/kit-local/kit-local.py','status':'modified'}])
            raise AssertionError('unexpected write or query')
        def git(repo,*args,**kwargs):
            if args[0]=='ls-remote': return types.SimpleNamespace(stdout=self.head+'\trefs/heads/'+self.branch+'\n',returncode=0)
            if args[0]=='fetch':
                self.assertIn('--no-write-fetch-head',args); self.assertNotIn('origin',args)
                return types.SimpleNamespace(stdout='',returncode=0)
            raise AssertionError('unexpected git')
        with patch.object(kit,'michi_gh',side_effect=gh),patch.object(kit,'michi_pr_view',side_effect=[self.pr(),kit.MichiGhError(1,b'HTTP 503 hidden')]),patch.object(kit,'flow_gui_free',return_value=True),patch.object(kit,'refresh_agents',return_value=(self.data,self.base)),patch.object(kit,'git',side_effect=git),patch.object(kit,'blob',return_value=self.source),patch.object(kit,'update_inspect'),patch.object(kit,'timed_dialog',return_value=True) as dialog,patch.object(kit,'update_stage') as update:
            kit.michi_merge(self.raw,NEW); dialog.assert_called_once(); update.assert_not_called()
        self.assertEqual(self.rows('SELECT state FROM michi_pr'),[('review',)])
        self.assertEqual(self.report()['stage'],'verify_pr'); self.assertFalse(self.report()['write_started']); self.assertEqual(self.report()['http_status'],503)
    def test_update_failure_reports_stage(self):
        def fail(digest,*,graphical,progress):
            progress('test_run',{'returncode':1,'tests':12,'failures':1,'failed':['test_sandbox_arguments','SECRET']}); raise kit.OperationError('UPDATE_REJECTED','private')
        with patch.object(kit,'_update_install_impl',side_effect=fail):
            with self.assertRaises(kit.OperationError): kit.update_install(self.digest,graphical=True)
        r=self.report(); self.assertEqual(r['stage'],'test_run'); self.assertFalse(r['write_started']); self.assertEqual(r['tests']['failed'],['test_sandbox_arguments'])


    def exercise_merge_write(self, ambiguous=False):
        writes=[]
        def gh(*args):
            if args[:3]==('api','--method','PUT'):
                self.assertEqual(args[3],'repos/'+kit.MICHI_REPO+'/pulls/23/merge')
                self.assertEqual(args[4:],('-f','sha='+self.head,'-f','merge_method=merge'))
                self.assertEqual(self.rows('SELECT state FROM michi_pr'),[('merging',)])
                writes.append(args)
                if ambiguous: raise kit.MichiGhError(1,b'HTTP 503 private-token')
                return json.dumps({'merged':True,'sha':self.merge})
            endpoint=args[-1]
            if endpoint.endswith('/git/ref/heads/main'): return json.dumps({'object':{'sha':self.base}})
            if endpoint.endswith('/files?per_page=100'): return json.dumps([{'filename':'tools/kit-local/kit-local.py','status':'modified'}])
            raise AssertionError('unexpected query')
        def git(repo,*args,**kwargs):
            if args[0]=='ls-remote': return types.SimpleNamespace(stdout=self.head+'\trefs/heads/'+self.branch+'\n',returncode=0)
            if args[0]=='fetch':
                self.assertIn('--no-write-fetch-head',args); self.assertEqual(args[-1],self.head)
                return types.SimpleNamespace(stdout='',returncode=0)
            if args[0]=='merge-base': return types.SimpleNamespace(returncode=0)
            if args[0]=='show': return types.SimpleNamespace(stdout=self.base+' '+self.head+'\n',returncode=0)
            raise AssertionError('unexpected git')
        def refresh(): return self.data,self.merge if writes else self.base
        def view(number): return self.pr(bool(writes))
        with patch.object(kit,'michi_gh',side_effect=gh),patch.object(kit,'michi_pr_view',side_effect=view),patch.object(kit,'flow_gui_free',return_value=True),patch.object(kit,'refresh_agents',side_effect=refresh),patch.object(kit,'git',side_effect=git),patch.object(kit,'blob',return_value=self.source),patch.object(kit,'update_inspect'),patch.object(kit,'timed_dialog',return_value=True) as dialog,patch.object(kit,'update_stage') as update:
            kit.michi_merge(self.raw,NEW)
            dialog.assert_called_once(); self.assertEqual(dialog.call_args.kwargs['seconds'],15)
            self.assertEqual(len(writes),1)
            if ambiguous:
                r=self.report(); self.assertEqual(r['stage'],'merge_api'); self.assertTrue(r['write_started']); self.assertEqual(r['http_status'],503)
                self.assertEqual(self.rows('SELECT state FROM michi_pr'),[('merging',)])
                kit.michi_merge(self.raw,NEW)
                self.assertEqual(len(writes),1); update.assert_not_called()
                self.assertFalse(kit.michi_reviewed_update({'target':NEW,'commit':self.merge},self.digest))
            else:
                self.assertEqual(self.rows('SELECT state,merged FROM michi_pr'),[('merged',self.merge)])
                self.assertTrue(kit.michi_reviewed_update({'target':NEW,'commit':self.merge},self.digest))
                version='0.3.0-pre2.36.'+self.branch.rsplit('.',1)[1]
                update.assert_called_once_with(f'<<<KIT-UPDATE {version} {self.merge} {self.digest}>>>',NEW)
                self.assertEqual(self.rows('SELECT id FROM jobs'),[('michi-merge-'+self.head,)])
    def test_merge_full_success_simulated(self):
        self.exercise_merge_write()
    def test_merge_ambiguous_write_no_retry(self):
        self.exercise_merge_write(ambiguous=True)


class Michi15Recovery(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.home=pathlib.Path(self.tmp.name); self.data=self.home/'data'; self.data.mkdir(); (self.home/'Downloads').mkdir()
        for obj,name,value in [(kit,'HOME',self.home),(kit,'DATA',self.data),(kit,'log',lambda *_:None),(host,'DATA',self.data)]:
            p=patch.object(obj,name,value); p.start(); self.addCleanup(p.stop)
        with contextlib.closing(host.db_open()) as d,d: host.handle(d,{'op':'bind','url':NEW})
        self.ident='op-'+str(uuid.uuid4()); self.name='kit-local-pre2.36.'+str(kit.update_version_number(kit.UPDATE_VERSION)+1)+'-generar.py'
        self.sha=hashlib.sha256(b'test').hexdigest()
    def test_cycle_scoped_bounded_revocation(self):
        with self.assertRaises(kit.KitError): kit.handle('<<<KIT-DOWNLOAD-CYCLE-START>>>','x',None)
        kit.michi15_cycle(NEW,True)
        with contextlib.closing(host.db_open()) as d,d:
            a=json.loads(d.execute("SELECT value FROM settings WHERE key='download_cycle'").fetchone()[0]); self.assertEqual(a['remaining'],3)
            self.assertIsNone(host.cycle_claim(d,OLD,self.name)); self.assertIsNone(host.cycle_claim(d,NEW,'michi-download-test-1234abcd.txt'))
            self.assertIsNotNone(host.cycle_claim(d,NEW,self.name))
            with patch.object(host,'gui_busy',return_value=False),patch.object(host.os.path,'lexists',return_value=False):
                m={'op':'downloadClaim','url':NEW,'id':self.ident,'payload':'<<<KIT-DOWNLOAD '+self.name+' '+self.sha+'>>>'}
                self.assertTrue(host.handle(d,m)['ok']); self.assertFalse(host.handle(d,m)['ok'])
            b=json.loads(d.execute("SELECT value FROM settings WHERE key='download_cycle'").fetchone()[0]); self.assertEqual(b['remaining'],2)
        kit.michi15_cycle(NEW,True)
        with contextlib.closing(host.db_open()) as d,d:
            self.assertEqual(json.loads(d.execute("SELECT value FROM settings WHERE key='download_cycle'").fetchone()[0])['remaining'],2)
        kit.michi15_revoke(NEW)
        with contextlib.closing(host.db_open()) as d: self.assertIsNone(host.cycle_claim(d,NEW,self.name))
    def test_recovery_failed_file_exact_hash(self):
        path=self.home/'Downloads'/self.name; path.write_bytes(b'test')
        with contextlib.closing(host.db_open()) as d,d: d.execute("INSERT INTO download_attempt VALUES (?,?,?,?,?,'failed')",(self.ident,NEW,self.name,'0'*64,0))
        raw='<<<KIT-RECOVER-DOWNLOAD '+self.ident+' '+self.sha+'>>>'
        with self.assertRaises(kit.KitError): kit.handle(raw,'x',None)
        with self.assertRaises(kit.KitError): kit.michi15_recover(raw.replace(self.sha,'f'*64),NEW)
        self.assertTrue(path.exists())
        kit.michi15_recover(raw,NEW)
        self.assertFalse(path.exists()); self.assertEqual((path.parent/(path.name+'.fallido-'+self.ident[3:])).read_bytes(),b'test')
        with contextlib.closing(host.db_open()) as d: self.assertEqual(d.execute('SELECT state FROM download_attempt').fetchone(),('quarantined',))
        with self.assertRaises(kit.KitError): kit.michi15_recover(raw,NEW)
    def test_recovery_refuses_unproven_build(self):
        path=self.home/'Downloads'/self.name; path.write_bytes(b'test')
        with contextlib.closing(host.db_open()) as d,d:
            kit.flow_tables(d); d.execute("INSERT INTO download_attempt VALUES (?,?,?,?,?,'verified')",(self.ident,NEW,self.name,self.sha,0)); d.execute("INSERT INTO flow_launch VALUES (?,?,'build',?,'finished',?)",('build-'+self.ident,NEW,self.ident,0))
        raw='<<<KIT-RECOVER-DOWNLOAD '+self.ident+' '+self.sha+'>>>'
        with self.assertRaises(kit.KitError): kit.michi15_recover(raw,NEW)
        self.assertTrue(path.exists())
    def test_recovery_refuses_symlink_and_existing_destination(self):
        path=self.home/'Downloads'/self.name; other=self.home/'other'; other.write_bytes(b'test'); path.symlink_to(other)
        with self.assertRaises(OSError): kit.michi15_file(self.name)
        path.unlink(); path.write_bytes(b'test'); actual,identity=kit.michi15_file(self.name)
        dest=path.parent/(path.name+'.fallido-'+self.ident[3:]); dest.write_bytes(b'untouched')
        with self.assertRaises(OSError): kit.michi15_archive(self.name,actual,identity,self.ident)
        self.assertEqual(dest.read_bytes(),b'untouched'); self.assertEqual(path.read_bytes(),b'test')
    def test_reload_one_shot_and_exact_version(self):
        nextv=kit.update_version_number(kit.UPDATE_VERSION)+1; version='0.3.0-pre2.36.'+str(nextv); ext='0.3.36.'+str(nextv); old='0.3.36.'+str(nextv-1)
        kit.michi15_cycle(NEW,True); kit.michi15_reload_stage(NEW,version,self.sha)
        with contextlib.closing(host.db_open()) as d,d,patch.object(host,'gui_busy',return_value=False):
            self.assertIsNone(host.cycle_claim(d,NEW,self.name))
            req={'op':'reloadClaim','url':NEW,'version':old}
            self.assertFalse(host.handle(d,req)['ok'])
            d.execute("INSERT INTO jobs (id,target,message,state) VALUES (?,?,?,'submitted')",('update-installed-'+self.sha,NEW,'verified'))
            self.assertEqual(host.handle(d,req)['action'],'reload'); self.assertFalse(host.handle(d,req)['ok'])
            wrong={'op':'reloadConfirm','url':NEW,'version':ext,'contentVersion':old}
            self.assertEqual(host.handle(d,wrong)['action'],'confirm')
            self.assertEqual(host.handle(d,{**wrong,'contentVersion':ext})['action'],'confirmed')
            self.assertEqual(host.handle(d,{**wrong,'contentVersion':ext})['action'],'none')
            self.assertEqual(d.execute('SELECT count(*) FROM jobs WHERE id=?',('reload-confirmed-'+self.sha,)).fetchone(),(1,))


    def test_flow_prepublication_regression_no_remote_write(self):
        ident='build-'+self.ident
        report={'ref':ident,'stage':'generation','returncode':1,'failures':1,'errors':None}
        with contextlib.closing(host.db_open()) as d,d:
            d.execute('CREATE TABLE IF NOT EXISTS michi_diagnostics (id TEXT PRIMARY KEY,target TEXT NOT NULL,report TEXT NOT NULL)')
            d.execute('INSERT INTO michi_diagnostics VALUES (?,?,?)',('build-error-'+uuid.uuid4().hex,NEW,json.dumps(report)))
        kit.michi17_flow_failure(NEW,ident,'build',kit.KitError('synthetic'))
        with contextlib.closing(host.db_open()) as d:
            r=json.loads(d.execute("SELECT report FROM michi_diagnostics WHERE id GLOB 'michi-diagnostic-*' ORDER BY rowid DESC LIMIT 1").fetchone()[0])
        self.assertEqual(r['stage'],'execution'); self.assertTrue(r['execution_started']); self.assertIs(r['write_started'],False); self.assertEqual(r['reason'],'test_failed')
    def test_flow_unknown_write_not_claimed(self):
        ident='build-'+self.ident
        with contextlib.closing(host.db_open()) as d,d:
            d.execute('CREATE TABLE IF NOT EXISTS michi_diagnostics (id TEXT PRIMARY KEY,target TEXT NOT NULL,report TEXT NOT NULL)')
            for target,stage in [(OLD,'generation'),(NEW,'publish')]:
                d.execute('INSERT INTO michi_diagnostics VALUES (?,?,?)',('build-error-'+uuid.uuid4().hex,target,json.dumps({'ref':ident,'stage':stage,'returncode':1,'failures':1})))
        for kind,ref in [('build',ident),('update','update-'+self.sha)]:
            kit.michi17_flow_failure(NEW,ref,kind,kit.KitError('synthetic'))
            with contextlib.closing(host.db_open()) as d:
                r=json.loads(d.execute("SELECT report FROM michi_diagnostics WHERE id GLOB 'michi-diagnostic-*' ORDER BY rowid DESC LIMIT 1").fetchone()[0])
            self.assertTrue(r['execution_started']); self.assertIsNone(r['write_started']); self.assertEqual(r['reason'],'unknown')

    def test_stop_receipt_is_text_and_deliverable(self):
        ident='eyes-stop-'+'1'*32
        kit.queue_delivery(ident,NEW,'Kit Local: autorización autónoma revocada.')
        with contextlib.closing(host.db_open()) as d,d,patch.object(host,'gui_busy',return_value=False):
            r=host.handle(d,{'op':'claim','url':NEW,'id':ident,'imageDraft':True})
            self.assertTrue(r['ok']); self.assertNotIn('image',r)
            self.assertTrue(host.handle(d,{'op':'finish','id':ident,'state':'submitted','note':'ok'})['ok'])
        with contextlib.closing(host.db_open()) as d:
            self.assertEqual(d.execute('SELECT state FROM jobs WHERE id=?',(ident,)).fetchone(),('submitted',))
    def test_missing_real_capture_cannot_be_claimed_as_text(self):
        ident='eyes-'+'2'*32
        kit.queue_delivery(ident,NEW,'Synthetic capture')
        with contextlib.closing(host.db_open()) as d,d,patch.object(host,'gui_busy',return_value=False):
            r=host.handle(d,{'op':'claim','url':NEW,'id':ident,'imageDraft':True}); self.assertFalse(r['ok'])
            self.assertEqual(d.execute('SELECT state FROM jobs WHERE id=?',(ident,)).fetchone(),('pending',))
    def test_image_failure_stage_is_bounded(self):
        for note,stage in [('Sin evidencia tras selector PRIVATE','attachment_not_seen'),('Se pulsó Enviar una vez; PRIVATE','receipt_not_confirmed'),('Adjunto después de Enviar: Error','receipt_exception'),('PRIVATE raw content','unknown')]:
            self.assertEqual(host.image_failure_stage(note),stage)
    def test_image_failure_outside_doctor_is_sanitized(self):
        ident='eyes-'+'3'*32
        kit.queue_delivery(ident,NEW,'Synthetic capture')
        with contextlib.closing(host.db_open()) as d,d:
            d.execute("UPDATE jobs SET state='claimed' WHERE id=?",(ident,))
            self.assertTrue(host.handle(d,{'op':'finish','id':ident,'state':'uncertain','note':'Sin evidencia tras selector PRIVATE'})['ok'])
            msg=d.execute('SELECT message FROM jobs WHERE id=?',('diag-error-test-'+ident,)).fetchone()[0]
            self.assertIn('Etapa: attachment_not_seen',msg); self.assertNotIn('PRIVATE',msg)
    def test_plan_separator_only(self):
        for sep in ('. ',' ',': ',' · '):
            plan='## Trabajo por agente (en orden)\n\n### ia-ag1 · Antigravity\n1. **S15 · Diagnóstico controlado**'+sep+'Crea exactamente X. `contexto: nuevo`\n'
            self.assertEqual(kit.plan_entries(plan),[['ia-ag1','S15 · Diagnóstico controlado','Crea exactamente X. `contexto: nuevo`']])
        self.assertEqual(kit.plan_entries('## Trabajo por agente\n### ia-ag1\n1. **T** ...literal `contexto: nuevo`')[0][2],'...literal `contexto: nuevo`')
    def test_resume_cancelled_review_fresh_scope_no_dispatch(self):
        path='docs/comunicaciones/privado/sesiones/2026-12-02-simulacion.md'; text='approved'
        (self.data/'approved-plan.json').write_text(json.dumps({'path':path,'digest':hashlib.sha256(text.encode()).hexdigest(),'base':COMMIT}))
        kit.queue_delivery('review-K-E014',NEW,'Retained')
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("UPDATE jobs SET state='submitted' WHERE id='review-K-E014'")
            d.execute("INSERT INTO dispatch_review VALUES (?,?,?,?,?,?,'cancelled',?,?,?)",('K-E014','ia-ag1','nuevo',COMMIT,'old',NEW,'eyes-'+'4'*32,1.0,'old'))
        with patch.object(kit,'blob',return_value=text),patch.object(kit,'board',return_value=(False,[])),patch.object(kit,'next_task',return_value=('K-E014','nuevo')),patch.object(kit,'approved_dispatch',return_value=True),patch.object(kit,'refresh_agents',return_value=('repo',COMMIT)),patch.object(kit,'open_tabs',return_value={'ia-ag1'}),patch.object(kit,'dispatch_pending') as send:
            self.assertEqual(kit.michi18_resume_reviews('repo',COMMIT,{'ia-ag1':'nuevo'},path,NEW),['K-E014']); send.assert_not_called()
        with contextlib.closing(kit.delivery_db()) as d:
            row=d.execute("SELECT scope,state,capture,captured,identity FROM dispatch_review WHERE task='K-E014'").fetchone()
            self.assertNotEqual(row[0],'old'); self.assertEqual(row[1:],('pending',None,None,None))
        kit.doctor_session_end()
    def test_plan_approval_exact_digest_and_path(self):
        path='docs/comunicaciones/privado/sesiones/2026-12-02-simulacion.md'; text='approved'
        self.assertFalse(kit.michi18_plan_approved(path,text))
        (self.data/'approved-plan.json').write_text(json.dumps({'path':path,'digest':hashlib.sha256(text.encode()).hexdigest(),'base':COMMIT}))
        self.assertTrue(kit.michi18_plan_approved(path,text)); self.assertFalse(kit.michi18_plan_approved(path,text+'!')); self.assertFalse(kit.michi18_plan_approved(path+'x',text))

    def test_resume_previous_dispatch_marker(self):
        with contextlib.closing(kit.history()) as d,d:
            d.execute("INSERT INTO dispatched VALUES ('ia-ag1','K-E014')")
        self.assertTrue(kit.michi18_prior_dispatch('ia-ag1','K-E014'))
        self.assertFalse(kit.michi18_prior_dispatch('ia-ag1','K-E015'))

    def test_project_recovery_scope(self):
        self.assertTrue(kit.michi19_same_project(OLD,NEW))
        self.assertTrue(kit.michi19_same_project(NEW,NEW))
        self.assertFalse(kit.michi19_same_project(OLD.replace('project-test','other-project'),NEW))
        self.assertFalse(kit.michi19_same_project('https://chatgpt.com/c/old-chat-1234','https://chatgpt.com/c/new-chat-1234'))
        self.assertFalse(kit.michi19_same_project(OLD+'?x=1',NEW))

    def test_project_failed_generator_recovery(self):
        path=self.home/'Downloads'/self.name; path.write_bytes(b'test')
        with contextlib.closing(host.db_open()) as d,d:
            d.execute("INSERT INTO download_attempt VALUES (?,?,?,?,?,'failed')",(self.ident,OLD,self.name,'0'*64,0))
            d.execute("INSERT INTO jobs (id,target,message,state) VALUES ('historic',?,'private','submitted')",(OLD,))
        evidence=kit.michi15_download_evidence(NEW)['integrity']
        self.assertEqual(evidence[0]['actual'],self.sha); self.assertEqual(evidence[0]['id'],self.ident)
        kit.michi15_recover('<<<KIT-RECOVER-DOWNLOAD '+self.ident+' '+self.sha+'>>>',NEW)
        self.assertFalse(path.exists())
        with contextlib.closing(host.db_open()) as d:
            self.assertEqual(d.execute('SELECT target,state FROM download_attempt').fetchone(),(OLD,'quarantined'))
            self.assertEqual(d.execute("SELECT target,state FROM jobs WHERE id='historic'").fetchone(),(OLD,'submitted'))
            self.assertEqual(d.execute("SELECT target FROM jobs WHERE id=?",('download-recovered-'+self.ident,)).fetchone(),(NEW,))

    def test_project_recovery_other_project_rejected(self):
        path=self.home/'Downloads'/self.name; path.write_bytes(b'test')
        other=OLD.replace('project-test','other-project')
        with contextlib.closing(host.db_open()) as d,d: d.execute("INSERT INTO download_attempt VALUES (?,?,?,?,?,'failed')",(self.ident,other,self.name,'0'*64,0))
        self.assertEqual(kit.michi15_download_evidence(NEW)['integrity'],[])
        with self.assertRaises(kit.KitError): kit.michi15_recover('<<<KIT-RECOVER-DOWNLOAD '+self.ident+' '+self.sha+'>>>',NEW)
        self.assertEqual(path.read_bytes(),b'test')

    def test_project_recovery_newer_attempt_blocks(self):
        path=self.home/'Downloads'/self.name; path.write_bytes(b'test')
        with contextlib.closing(host.db_open()) as d,d:
            d.execute("INSERT INTO download_attempt VALUES (?,?,?,?,?,'failed')",(self.ident,OLD,self.name,'0'*64,0))
            d.execute("INSERT INTO download_attempt VALUES (?,?,?,?,?,'pending')",('op-'+str(uuid.uuid4()),NEW,self.name,self.sha,0))
        with self.assertRaises(kit.KitError): kit.michi15_recover('<<<KIT-RECOVER-DOWNLOAD '+self.ident+' '+self.sha+'>>>',NEW)
        self.assertTrue(path.exists())

    def test_project_resume_cancelled_review(self):
        path='docs/comunicaciones/privado/sesiones/2026-12-02-simulacion.md'; text='approved'
        (self.data/'approved-plan.json').write_text(json.dumps({'path':path,'digest':hashlib.sha256(text.encode()).hexdigest(),'base':COMMIT}))
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("INSERT INTO jobs (id,target,message,state) VALUES ('review-K-E014',?,'Retained','submitted')",(OLD,))
            d.execute("INSERT INTO dispatch_review VALUES (?,?,?,?,?,?,'cancelled',?,?,?)",('K-E014','ia-ag1','nuevo',COMMIT,'old',OLD,'eyes-'+'4'*32,1.0,'old'))
        with patch.object(kit,'blob',return_value=text),patch.object(kit,'board',return_value=(False,[])),patch.object(kit,'next_task',return_value=('K-E014','nuevo')),patch.object(kit,'approved_dispatch',return_value=True),patch.object(kit,'refresh_agents',return_value=('repo',COMMIT)),patch.object(kit,'open_tabs',return_value={'ia-ag1'}),patch.object(kit,'dispatch_pending') as send:
            self.assertEqual(kit.michi18_resume_reviews('repo',COMMIT,{'ia-ag1':'nuevo'},path,NEW),['K-E014']); send.assert_not_called()
        with contextlib.closing(kit.delivery_db()) as d:
            self.assertEqual(d.execute('SELECT target,state,capture,captured,identity FROM dispatch_review').fetchone(),(NEW,'pending',None,None,None))
            self.assertEqual(d.execute('SELECT target,state FROM jobs WHERE id=?',('review-K-E014',)).fetchone(),(OLD,'submitted'))
            self.assertEqual(d.execute('SELECT target,scope FROM project_review_history').fetchone(),(OLD,'old'))
            fresh=d.execute('SELECT receipt FROM project_review_receipt').fetchone()[0]
            self.assertEqual(d.execute('SELECT target,state FROM jobs WHERE id=?',(fresh,)).fetchone(),(NEW,'pending'))
            self.assertIsNone(host.capture_review(d,NEW))
            d.execute("UPDATE jobs SET state='submitted' WHERE id=?",(fresh,))
            # A confirmed notice alone cannot authorize a new capture.
            self.assertIsNone(host.capture_review(d,NEW))
            scope=d.execute("SELECT value FROM settings WHERE key='doctor_session'").fetchone()[0]
            pid=host.os.getpid()
            lease=uuid.uuid4().hex
            meta={'scope':scope,'lease':lease,'boot':host.boot_id(),'expires':host.time.time()+60,'pid':pid,'start':pathlib.Path('/proc/'+str(pid)+'/stat').read_text().rsplit(')',1)[1].split()[19]}
            d.execute("INSERT OR REPLACE INTO settings VALUES ('eyes_auto_lease',?)",(lease,))
            d.execute("INSERT OR REPLACE INTO settings VALUES ('eyes_auto_meta',?)",(json.dumps(meta),))
            self.assertEqual(host.capture_review(d,NEW),'K-E014')
        kit.doctor_session_end()


    def test_michi20_portal_distinguishes_outcomes(self):
        self.assertEqual(kit.michi20_portal_result(None),'CAPTURE_TIMEOUT')
        self.assertEqual(kit.michi20_portal_result(1),'CAPTURE_CANCELLED')
        self.assertEqual(kit.michi20_portal_result(2),'CAPTURE_DENIED')
        self.assertIsNone(kit.michi20_portal_result(0))

    def test_michi20_attachment_diagnostics_bounded(self):
        for note,stage in [('Sin evidencia tras selector JPEG compatible; estado=retained; PRIVATE','attachment_input_retained'),('Sin evidencia tras selector JPEG compatible; estado=cleared; PRIVATE','attachment_input_cleared'),('Sin evidencia tras selector JPEG compatible; estado=detached; PRIVATE','attachment_input_detached'),('Sin evidencia tras pegado simulado (PRIVATE)','attachment_paste_not_seen'),('Sin evidencia tras selector PRIVATE','attachment_not_seen')]:
            self.assertEqual(host.image_failure_stage(note),stage)

    def test_michi20_scoped_browser_helpers(self):
        import shutil
        if not shutil.which('node'): self.skipTest('node no disponible')
        js=kit.FIREFOX_FILES['content.js']
        start=js.index('function imageScopes(p) {'); end=js.index('\n}',start)+2
        helper=js[start:end]
        start=js.index('function draftPreviews(p) {'); end=js.index('\n}',start)+2
        helper+='\n'+js[start:end]
        mock=r"""
const assert=require('assert');
const scopeSelector='scope',editorSelector='editor';
const p={contains:()=>false};
const img={parentElement:null,getAttribute:k=>k==='src'?'https://example.test/preview':'',getBoundingClientRect:()=>({width:50,height:50})};
const rm={getAttribute:k=>k==='aria-label'?'Remove image':''};
const card={parentElement:null,contains:()=>false,querySelectorAll:s=>s==='img'?[img]:[rm]}; img.parentElement=card;
function scope(parent,editors,history=false,images=[]){return {parentElement:parent,matches:()=>true,id:'',querySelector:()=>history?{}:null,querySelectorAll:s=>s==='editor'?editors:s==='img'?images:[],contains:x=>x===p};}
const history=scope(null,[p],true), outer=scope(history,[p],false,[img]), field=scope(outer,[p]); p.parentElement=field; card.parentElement=outer;
const fieldRoot=()=>field,distinctEditors=x=>x,visible=()=>true,label=x=>x.getAttribute('aria-label');
"""
        checks=r"""
assert.deepStrictEqual(imageScopes(p),[field,outer]);
assert.deepStrictEqual(draftPreviews(p),[img]);
card.querySelectorAll=s=>s==='img'?[img]:[];
assert.deepStrictEqual(draftPreviews(p),[]);
outer.id='thread-bottom'; assert.deepStrictEqual(imageScopes(p),[field]);
"""
        subprocess.run(['node','-e',mock+helper+checks],check=True,timeout=15)



class Michi21(unittest.TestCase):
    def test_michi21_intent_exact_and_undeclared_change(self):
        path='docs/comunicaciones/privado/notas/kit.md'; old='first\nsecond\nthird\n'; new='first\nchanged\nthird\n'; sha='a'*40
        raw=f'<<<COMMIT kit: test\n<<<BASE {sha}\n<<<ARCHIVO {path}\n{new}>>>FIN'
        with patch.object(kit,'blob',return_value=old):
            with self.assertRaises(kit.Michi21ValidationError) as e: kit.michi21_validate_documents(None,sha,kit.michi21_parse(raw))
            self.assertEqual(e.exception.validator_code,'CONTENT_LOSS')
            h=kit.michi21_hunks(old,new)[0]
            edit=f'<<<EDIT {path} {h[0]} {h[1]} {h[2]} {h[3]}>>>'
            valid=kit.michi21_parse(raw.replace('<<<ARCHIVO',edit+'\n<<<ARCHIVO',1))
            self.assertEqual(kit.michi21_validate_documents(None,sha,valid),{'explicit':True,'history':False})
            self.assertNotIn('<<<EDIT',valid[4]); self.assertIn('changed',valid[2][path])
            with self.assertRaises(kit.Michi21ValidationError): kit.michi21_validate_documents(None,'b'*40,valid)

    def test_michi21_history_regression_six_changes(self):
        p='docs/comunicaciones/privado/canales/cat-kit.md'; sha='a'*40
        original='## Abiertos\n\n### K-010 · original\n\nS5 11:14:45\n\nSHA f4ee8f8\n\ncuota y, mientras tanto,\n'
        broken=original.replace('11:14:45','15:14:45').replace('f4ee8f8','14d44f3').replace('cuota y, mientras','cuota, y mientras')
        def block(path,text): return kit.michi21_parse(f'<<<COMMIT kit: test\n<<<BASE {sha}\n<<<ARCHIVO {path}\n{text}>>>FIN')
        with patch.object(kit,'blob',return_value=original):
            with self.assertRaises(kit.Michi21ValidationError): kit.michi21_validate_documents(None,sha,block(p,broken))
            new=original.replace('### K-010','### K-011 · nuevo\n\nInforme.\n\n### K-010',1)
            self.assertFalse(kit.michi21_validate_documents(None,sha,block(p,new))['history'])
        p='docs/04-bitacora-y-traspaso.md'; original='## Bitácora\n\n### 2026-11-30 · Cat\n\n- Decidido: nada.\n\n- Pendiente: JP responde C-002; crear el repo con licencia y sin secretos.\n\nmano izquierda en ChatGPT\n'
        broken=original.replace('nada.','nada nuevo.').replace('licencia y sin secretos','otro trabajo').replace('izquierda en','izquierda de')
        with patch.object(kit,'blob',return_value=original):
            with self.assertRaises(kit.Michi21ValidationError): kit.michi21_validate_documents(None,sha,block(p,broken))

    def test_michi21_historical_intent_detected(self):
        p='docs/04-bitacora-y-traspaso.md'; sha='a'*40; old='original\n'; new='correction\n'
        a,b,oh,nh,*_=kit.michi21_hunks(old,new)[0]
        parsed=kit.michi21_parse(f'<<<COMMIT kit: correction\n<<<BASE {sha}\n<<<EDIT {p} {a} {b} {oh} {nh}>>>\n<<<ARCHIVO {p}\n{new}>>>FIN')
        with patch.object(kit,'blob',return_value=old): self.assertTrue(kit.michi21_validate_documents(None,sha,parsed)['history'])

    def test_michi21_bad_base_and_incomplete(self):
        for raw in ('<<<COMMIT kit: test','<<<COMMIT kit: test\n<<<BASE '+'a'*40+'\n<<<ARCHIVO docs/a.md\ntext'):
            with self.assertRaises(kit.Michi21ValidationError): kit.michi21_parse(raw)

    def test_michi21_browser_classifier(self):
        import shutil
        if not shutil.which('node'): self.skipTest('node no disponible')
        js=kit.FIREFOX_FILES['content.js']; a=js.index('function michi21Assessment'); b=js.index('function michi21Alert',a)
        body=js[a:b]
        script=r"const assert=require('assert'); const isAutoBlock=x=>x==='<<<KIT-OP-STATUS>>>';"+body+r"""
assert.equal(michi21Assessment(['<<<KIT-OP-STATUS>>>']),null);
assert.equal(michi21Assessment(['normal example'],'ordinary prose'),null);
assert.equal(michi21Assessment(['<<<KIT-OP-STATUS>>>','<<<KIT-BAD>>>']),'AMBIGUOUS_BLOCK');
assert.equal(michi21Assessment(['<<<COMMIT kit: test\n<<<BASE '+'a'.repeat(40)+'\n<<<ARCHIVO docs/a.md']),'MISSING_FIN');
assert.equal(michi21Assessment(['<<<KIT-READ>>>\nfoo']),'INVALID_PARAMETERS');
assert.equal(michi21Assessment([],'<<<KIT-UNKNOWN>>>'),'INVALID_COMMAND');
"""
        subprocess.run(['node','-e',script],check=True,timeout=15)

    def test_michi21_host_alert_once(self):
        with tempfile.TemporaryDirectory() as td,patch.object(host,'DATA',pathlib.Path(td)):
            with contextlib.closing(host.db_open()) as d,d:
                host.handle(d,{'op':'bind','url':NEW})
                msg={'op':'validatorError','url':NEW,'id':'op-'+str(uuid.uuid4()),'responseId':'response-1234','code':'MISSING_FIN'}
                self.assertTrue(host.handle(d,msg)['ok']); self.assertTrue(host.handle(d,msg)['ok'])
                self.assertEqual(d.execute('SELECT count(*) FROM validator_alerts').fetchone(),(1,))
                self.assertEqual(d.execute("SELECT count(*) FROM jobs WHERE id LIKE 'validator-error-%'").fetchone(),(1,))
                with self.assertRaises(ValueError): host.handle(d,dict(msg,url=OLD))
                with self.assertRaises(ValueError): host.handle(d,dict(msg,code='private content'))

    def test_michi21_recovery_requires_record(self):
        with tempfile.TemporaryDirectory() as td,patch.object(kit,'DATA',pathlib.Path(td)),patch.object(kit,'delivery_target',return_value=NEW),patch.object(kit,'refresh_agents') as refresh:
            with contextlib.closing(kit.delivery_db()) as d,d: kit.michi21_tables(d)
            with self.assertRaises(kit.KitError): kit.michi21_exec_snapshot(NEW,'a'*40)
            refresh.assert_not_called()

    def test_michi21_preflight_scope_and_uncertain(self):
        import hashlib
        head='a'*40; base='b'*40; source='candidate'; digest=hashlib.sha256(source.encode()).hexdigest(); branch='kit-local/pre2.36.'+str(kit.update_version_number(kit.UPDATE_VERSION)+1)
        with tempfile.TemporaryDirectory() as td,patch.object(kit,'DATA',pathlib.Path(td)),patch.object(kit,'delivery_target',return_value=NEW):
            kit.michi21_register_build(NEW,branch,head,base,digest)
            def git(repo,*args,**kw):
                values={'ls-remote':head+'\trefs/heads/'+branch,'fetch':'','show':base,'diff':'M\ttools/kit-local/kit-local.py'}
                return types.SimpleNamespace(stdout=values[args[0]],returncode=0)
            with contextlib.ExitStack() as stack:
                mocks={n:stack.enter_context(patch.object(kit,n,**kw)) for n,kw in {
                    'refresh_agents':{'return_value':(pathlib.Path(td),base)},'phase0':{'return_value':{'ia-ag1'}},'board':{'return_value':(False,[])},'michi21_process_snapshot':{'return_value':{'ia-ag1':True}},'git':{'side_effect':git},'blob':{'return_value':source},'update_inspect':{},'michi_gh':{'return_value':'[]'},'michi_pr_view':{},'michi_pr_validate':{}
                }.items()}
                r=kit.michi21_exec_snapshot(NEW,head); self.assertEqual(r['action'],'create'); self.assertEqual(r['paths'],['tools/kit-local/kit-local.py'])
                mocks['board'].return_value=(True,[])
                with self.assertRaises(kit.KitError): kit.michi21_exec_snapshot(NEW,head)
                mocks['board'].return_value=(False,[])
                with contextlib.closing(kit.delivery_db()) as d,d: d.execute("UPDATE michi21_build SET state='creating' WHERE head=?",(head,))
                with self.assertRaises(kit.KitError): kit.michi21_exec_snapshot(NEW,head)
                mocks['michi_gh'].return_value='[{"number":22}]'
                self.assertEqual(kit.michi21_exec_snapshot(NEW,head)['action'],'register')
                mocks['refresh_agents'].return_value=(pathlib.Path(td),'c'*40)
                with self.assertRaises(kit.KitError): kit.michi21_exec_snapshot(NEW,head)

    def test_michi21_exec_plan_consumed_once(self):
        head='a'*40; report={'head':head,'base':'b'*40,'branch':'kit-local/pre2.36.22','digest':'c'*64,'paths':['tools/kit-local/kit-local.py'],'state':'published','pr':None,'action':'create'}
        with tempfile.TemporaryDirectory() as td,patch.object(kit,'DATA',pathlib.Path(td)),patch.object(kit,'delivery_target',return_value=NEW),patch.object(kit,'michi21_exec_snapshot',return_value=report) as snap,patch.object(kit,'queue_delivery'),patch.object(kit,'timed_dialog',return_value=True),patch.object(kit,'michi13_wait_delivery',return_value=None),patch.object(kit,'michi_pr_create',return_value=22) as create:
            with contextlib.closing(kit.delivery_db()) as d,d: d.execute("INSERT OR REPLACE INTO settings VALUES ('target',?)",(NEW,))
            kit.michi21_exec_plan(NEW,head)
            with contextlib.closing(kit.delivery_db()) as d: token=d.execute('SELECT token FROM michi21_exec').fetchone()[0]
            snap.return_value=dict(report,base='d'*40)
            with self.assertRaises(kit.KitError): kit.michi21_exec_apply(NEW,token)
            create.assert_not_called()
            snap.return_value=report; kit.michi21_exec_apply(NEW,token)
            create.assert_called_once_with(NEW,report['branch'],head,report['base'],report['digest'],approved_report=report)
            with self.assertRaises(kit.KitError): kit.michi21_exec_apply(NEW,token)
            self.assertEqual(create.call_count,1)

    def test_michi21_receipt_truthful(self):
        with tempfile.TemporaryDirectory() as td,patch.object(kit,'DATA',pathlib.Path(td)):
            with contextlib.closing(kit.history()) as d,d:
                kit.remember_publication_receipt(d,'a'*40,NEW,30,'test',{'mode':'manual_fallback','paused':True,'resumed':False})
                msg=d.execute('SELECT message FROM publication_receipt').fetchone()[0]
                self.assertIn('manual_fallback',msg); self.assertIn('30 s',msg); self.assertIn('pausa: sí',msg)


class Michi22(unittest.TestCase):
    def test_michi22_session_dialog_policy(self):
        with patch.object(kit,'timed_dialog',return_value=True) as d:
            ok,_=kit.michi22_session_dialog('--textbox','plan','850','600',seconds=30)
            self.assertTrue(ok); self.assertEqual(d.call_args.kwargs['seconds'],30)
            self.assertTrue(d.call_args.kwargs['focus_required']); self.assertFalse(d.call_args.kwargs['manual'])
            kit.michi22_session_dialog('--yesno','open',seconds=3)
            self.assertEqual(d.call_args.kwargs['seconds'],3)
            kit.michi22_session_dialog('--yesno','open',seconds=3,manual=True)
            self.assertTrue(d.call_args.kwargs['manual'])

    def test_michi22_opening_and_conflict(self):
        sha='a'*40; team={'ia-ag1':'nuevo'}; plan='plan'; path=pathlib.Path('/fake')
        with tempfile.TemporaryDirectory() as td,contextlib.ExitStack() as st:
            mocks={n:st.enter_context(patch.object(kit,n,**kw)) for n,kw in {
                'DATA':{'new':pathlib.Path(td)},'delivery_target':{'return_value':NEW},'michi22_session_guard':{},
                'refresh_agents':{'return_value':(path,sha)},'plan_today':{'return_value':(plan,team)},
                'open_tabs':{'return_value':set()},'michi18_plan_approved':{'return_value':False},'board':{'return_value':(False,[])},
                'michi22_session_recheck':{'return_value':path},'michi22_session_dialog':{'return_value':(True,{'mode':'timer'})},
                'checked_script':{'return_value':path},'run':{},'speak':{},'doctor_session_begin':{},'michi23_select_session_tab':{'return_value':True},'queue_delivery':{},'log':{}
            }.items()}
            kit.start_session(True,target=NEW)
            self.assertEqual([c.kwargs['seconds'] for c in mocks['michi22_session_dialog'].call_args_list],[30,3])
            self.assertEqual(mocks['michi22_session_recheck'].call_count,2); mocks['run'].assert_called_once()
            self.assertIn('aprobación timer',mocks['queue_delivery'].call_args.args[2]); self.assertTrue((pathlib.Path(td)/'approved-plan.json').is_file())
            mocks['run'].reset_mock(); mocks['open_tabs'].return_value={'ia-ag1'}
            with self.assertRaises(kit.OperationError) as e: kit.start_session(True,target=NEW)
            self.assertEqual(e.exception.code,'SESSION_CONFLICT'); mocks['run'].assert_not_called()
            mocks['open_tabs'].return_value=set(); mocks['michi22_session_dialog'].return_value=(False,{'mode':'cancelled'})
            kit.start_session(True,target=NEW); mocks['run'].assert_not_called()
            self.assertIn('cancelada',mocks['queue_delivery'].call_args.args[2])

    def test_michi22_recheck_rejects_changed_main(self):
        with patch.object(kit,'michi22_session_guard'),patch.object(kit,'refresh_agents',return_value=(None,'b'*40)),patch.object(kit,'open_tabs') as tabs:
            with self.assertRaises(kit.OperationError) as e: kit.michi22_session_recheck('a'*40,{'ia-ag1':'nuevo'},'plan','text',False,set(),NEW)
            self.assertEqual(e.exception.code,'SESSION_CHANGED'); tabs.assert_not_called()

    def test_michi22_portal_read_only_report(self):
        with patch.object(kit,'delivery_target',return_value=NEW),patch.object(kit,'michi22_portal_capability',return_value={'version':4,'window':True,'restore_protocol':True,'identity_guaranteed':False}),patch.object(kit,'queue_delivery') as q:
            kit.michi22_portal_report(NEW)
            msg=q.call_args.args[2]; self.assertIn('"identity_guaranteed": false',msg); self.assertIn('No se solicitó una captura',msg)
        with patch.object(kit,'delivery_target',return_value=OLD),patch.object(kit,'michi22_portal_capability') as probe:
            with self.assertRaises(kit.KitError): kit.michi22_portal_report(NEW)
            probe.assert_not_called()

    def test_michi22_session_diagnostic_is_bounded(self):
        self.assertIn('SESSION_CONFLICT',kit.michi22_session_failure(kit.OperationError('SESSION_CONFLICT','PRIVATE TEXT')))
        self.assertNotIn('PRIVATE TEXT',kit.michi22_session_failure(kit.KitError('PRIVATE TEXT')))
        self.assertIn('SESSION_NO_PLAN',kit.michi22_session_failure(kit.KitError('No hay plan para hoy. Pide a Cat que lo prepare.')))

    def test_michi22_native_session_failure_outside_doctor(self):
        with tempfile.TemporaryDirectory() as td,patch.object(kit,'DATA',pathlib.Path(td)),patch.object(host,'DATA',pathlib.Path(td)),patch.object(kit,'log'),patch.object(kit,'_notice_event') as notice:
            op='op-'+str(uuid.uuid4())
            with contextlib.closing(host.db_open()) as d,d:
                host.handle(d,{'op':'bind','url':NEW})
                host.handle(d,{'op':'submitBlock','url':NEW,'id':op,'payload':kit.START_SIM})
            with contextlib.closing(kit.history()) as d,patch.object(kit,'handle',side_effect=kit.OperationError('SESSION_CONFLICT','PRIVATE TEXT')) as handle:
                kit.process_outgoing(d); kit.process_outgoing(d); handle.assert_called_once()
            with contextlib.closing(kit.delivery_db()) as d:
                self.assertFalse(kit.doctor_active(d))
                self.assertEqual(d.execute('SELECT state,payload FROM outgoing WHERE id=?',(op,)).fetchone(),('failed',''))
                target,message,state=d.execute('SELECT target,message,state FROM jobs WHERE id=?',('session-error-'+op,)).fetchone()
                self.assertEqual((target,state),(NEW,'pending')); self.assertIn('SESSION_CONFLICT',message); self.assertNotIn('PRIVATE TEXT',message)
            notice.assert_called_once()



class Michi23(unittest.TestCase):
    def test_michi23_exec_result_atomic_and_private(self):
        token='c'*64; head='a'*40; report={'head':head,'action':'register'}
        with tempfile.TemporaryDirectory() as td,patch.object(kit,'DATA',pathlib.Path(td)):
            with contextlib.closing(kit.delivery_db()) as d,d:
                kit.michi21_tables(d)
                d.execute("INSERT INTO michi21_exec VALUES (?,?,?,?,?,'consumed')",(token,NEW,head,json.dumps(report),0))
            kit.michi23_exec_result(NEW,token,'completed',head,'register',22)
            with contextlib.closing(kit.delivery_db()) as d:
                self.assertEqual(d.execute('SELECT state FROM michi21_exec').fetchone(),('completed',))
                target,msg,state=d.execute('SELECT target,message,state FROM jobs WHERE id=?',('exec-result-'+token,)).fetchone()
                self.assertEqual((target,state),(NEW,'pending')); self.assertIn('PR existente',msg); self.assertIn('#22',msg)
            with self.assertRaises(kit.KitError): kit.michi23_exec_result(NEW,token,'completed',head,'register',22)
            with contextlib.closing(kit.delivery_db()) as d: self.assertEqual(d.execute('SELECT count(*) FROM jobs').fetchone(),(1,))

    def test_michi23_exec_uncertain(self):
        head='a'*40; report={'head':head,'base':'b'*40,'branch':'kit-local/pre2.36.24','digest':'c'*64,'paths':['tools/kit-local/kit-local.py'],'state':'published','pr':None,'action':'create'}
        with tempfile.TemporaryDirectory() as td,patch.object(kit,'DATA',pathlib.Path(td)),patch.object(kit,'delivery_target',return_value=NEW),patch.object(kit,'michi21_exec_snapshot',return_value=report),patch.object(kit,'queue_delivery'),patch.object(kit,'timed_dialog',return_value=True),patch.object(kit,'michi13_wait_delivery',return_value=None),patch.object(kit,'michi_pr_create',side_effect=kit.KitError('PRIVATE')) as create:
            with contextlib.closing(kit.delivery_db()) as d,d: d.execute("INSERT OR REPLACE INTO settings VALUES ('target',?)",(NEW,))
            kit.michi21_exec_plan(NEW,head)
            with contextlib.closing(kit.delivery_db()) as d: token=d.execute('SELECT token FROM michi21_exec').fetchone()[0]
            with self.assertRaises(kit.KitError): kit.michi21_exec_apply(NEW,token)
            with contextlib.closing(kit.delivery_db()) as d:
                self.assertEqual(d.execute('SELECT state FROM michi21_exec').fetchone(),('uncertain',))
                msg=d.execute('SELECT message FROM jobs WHERE id=?',('exec-result-'+token,)).fetchone()[0]
                self.assertIn('incierto',msg); self.assertNotIn('PRIVATE',msg)
            with self.assertRaises(kit.KitError): kit.michi21_exec_apply(NEW,token)
            create.assert_called_once()

    def test_michi23_operation_kind(self):
        self.assertEqual(kit.michi23_operation_kind('<<<KIT-EXEC-APPLY '+'a'*64+'>>>'),'exec-apply')
        self.assertEqual(kit.michi23_operation_kind(kit.START_SIM),'session-start')
        self.assertEqual(kit.michi23_operation_kind('PRIVATE SECRET'),'other')

    def test_michi23_selection_activates_then_verifies(self):
        identity=('org.kde.konsole',':1.2','/Sessions/1','/Windows/1'); calls=[]; current=iter(['4','4','1','1'])
        def invoke(args,**kw):
            calls.append(args[-2:])
            return types.SimpleNamespace(returncode=0,stdout=next(current) if args[-1].endswith('currentSession') else '')
        def activate(*args,**kw):
            calls.append(['activate' if kw.get('activate_only') else 'tile']); return True
        with patch.object(kit,'eyes_identity',return_value=identity),patch.object(kit,'eyes_verify_tab',return_value=True),patch.object(kit.shutil,'which',return_value='/qdbus'),patch.object(kit,'tile_konsole',side_effect=activate),patch.object(kit,'run',side_effect=invoke),patch.object(kit.time,'sleep'),patch.object(kit,'log'):
            self.assertTrue(kit.select_agent_tab('ia-ag1',tile=True))
        self.assertLess(calls.index(['activate']),calls.index(['org.kde.konsole.Window.setCurrentSession','1']))
        self.assertEqual(calls[-1],['tile'])

    def test_michi23_selection_no_setter_after_identity_change(self):
        identity=('org.kde.konsole',':1.2','/Sessions/1','/Windows/1')
        with patch.object(kit,'eyes_identity',side_effect=[identity,identity,('org.kde.konsole',':1.3','/Sessions/1','/Windows/1')]),patch.object(kit.shutil,'which',return_value='/qdbus'),patch.object(kit,'tile_konsole',return_value=True),patch.object(kit,'run',return_value=types.SimpleNamespace(returncode=0,stdout='4')) as run,patch.object(kit,'log'):
            self.assertFalse(kit.select_agent_tab('ia-ag1',tile=True)); run.assert_called_once()



    def test_michi24_pr_wait_budget(self):
        with patch.object(kit,'michi13_wait_delivery',return_value=None) as wait:
            kit.michi24_pr_idle(NEW)
            wait.assert_called_once_with(NEW,seconds=60)

    def test_michi24_pr_guard_fails_closed(self):
        for reason in ('delivery_claimed','binding_changed','doctor_active','eyes_active','dispatch_active','PRIVATE'):
            with patch.object(kit,'michi13_wait_delivery',return_value=reason):
                with self.assertRaises(kit.KitError) as error:
                    kit.michi24_pr_idle(NEW)
                self.assertIn(reason if reason!='PRIVATE' else 'unknown',str(error.exception))
                self.assertNotIn('PRIVATE',str(error.exception))

    def test_michi24_pr_waits_for_claim_release(self):
        with patch.object(kit,'delivery_target',return_value=NEW),patch.object(kit,'delivery_db'),patch.object(kit,'michi13_guard',side_effect=['delivery_claimed','delivery_claimed',None]),patch.object(kit.time,'sleep') as sleep,patch.object(kit.time,'monotonic',side_effect=[0,9,12]):
            kit.michi24_pr_idle(NEW)
            self.assertEqual(sleep.call_count,2)

    def test_michi24_pr_wait_never_overrides_other_guard(self):
        with patch.object(kit,'delivery_target',return_value=NEW),patch.object(kit,'delivery_db'),patch.object(kit,'michi13_guard',side_effect=['delivery_claimed','doctor_active']),patch.object(kit.time,'sleep') as sleep,patch.object(kit.time,'monotonic',side_effect=[0,9]):
            with self.assertRaisesRegex(kit.KitError,'doctor_active'):
                kit.michi24_pr_idle(NEW)
            sleep.assert_called_once()



    def test_michi25_portal_evidence_initial_and_reused(self):
        bus=object(); portal={'bus':bus,'session':'/org/freedesktop/portal/desktop/session/test/kit','node':17}
        self.assertEqual(kit.michi25_portal_evidence(portal),'initial')
        previous=kit.michi25_portal_identity(portal)
        self.assertEqual(kit.michi25_portal_evidence(dict(portal),previous),'reused')

    def test_michi25_portal_evidence_missing_or_changed(self):
        portal={'bus':object(),'session':'/org/freedesktop/portal/desktop/session/test/kit','node':17}
        previous=kit.michi25_portal_identity(portal)
        for bad in ({},dict(portal,bus=None),dict(portal,session='private'),dict(portal,node=True),dict(portal,node=0),dict(portal,bus=object()),dict(portal,node=18),dict(portal,session=portal['session']+'2')):
            with self.assertRaises(kit.KitError): kit.michi25_portal_evidence(bad,previous)

    def test_michi25_capture_note_scope(self):
        self.assertEqual(kit.michi25_capture_note(None,None,False),'')
        self.assertIn('selección inicial',kit.michi25_capture_note('initial','private',False))
        self.assertIn('reutilizados',kit.michi25_capture_note('reused','private',False))
        self.assertNotIn('private',kit.michi25_capture_note('reused','private',False))
        for args in (('reused',None,False),('initial','lease',True),('PRIVATE','lease',False)):
            with self.assertRaises(kit.KitError): kit.michi25_capture_note(*args)


class Michi26Watchdog(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        p=patch.object(host,'DATA',pathlib.Path(self.tmp.name));p.start();self.addCleanup(p.stop)
        p=patch.object(host,'gui_busy',return_value=False);p.start();self.addCleanup(p.stop)
        self.clock=1700000000.0
        p=patch.object(host.time,'time',side_effect=lambda:self.clock);p.start();self.addCleanup(p.stop)
        self.lease=str(uuid.uuid4()); self.turn='turn-abcdefgh1234';self.call('bind',url=NEW)
    def call(self,op,**kw):
        with contextlib.closing(host.db_open()) as d,d:return host.handle(d,dict(op=op,**kw))
    def write(self,q,args=()):
        with contextlib.closing(host.db_open()) as d,d:d.execute(q,args)
    def rows(self,q,args=()):
        with contextlib.closing(host.db_open()) as d:return d.execute(q,args).fetchall()
    def start(self,seconds=30):
        self.assertTrue(self.call('watchdogStart',url=NEW,lease=self.lease,seconds=seconds)['ok'])
        self.board()
    def board(self,idle=True):
        self.write("INSERT OR REPLACE INTO settings VALUES ('watchdog_board',?)",(json.dumps({'target':NEW,'boot':host.boot_id(),'at':self.clock,'idle':idle}),))
    def obs(self,op='watchdogObserve',**kw):
        m=dict(url=NEW,lease=self.lease,turn=self.turn,reason='no_activity');m.update(kw);return self.call(op,**m)
    def due(self):
        self.assertEqual(self.obs()['action'],'wait');self.clock+=31;self.board();self.assertEqual(self.obs()['action'],'emit')
    def test_no_session_or_wrong_target(self):
        self.assertFalse(self.obs()['ok']);self.start();self.assertFalse(self.obs(url=OLD)['ok']);self.assertFalse(self.obs(lease='wrong')['ok'])
    def test_idle_one_alert_per_turn(self):
        self.start();self.due();self.assertTrue(self.obs('watchdogEmit')['emitted']);self.assertEqual(self.obs()['action'],'already_reported');self.assertEqual(len(self.rows('SELECT id FROM jobs')),1)
    def test_busy_resets_and_unknown_defers(self):
        self.start();self.obs();self.clock+=31;self.board(False);self.assertEqual(self.obs()['action'],'busy');self.board();self.assertEqual(self.obs()['action'],'wait');self.clock+=31;self.assertEqual(self.obs()['action'],'wait');self.board();self.assertEqual(self.obs()['action'],'emit')
    def test_claimed_no_alert(self):
        self.start();self.write("INSERT INTO jobs (id,target,message,state) VALUES ('claimed-x',?,'x','claimed')",(NEW,));self.assertEqual(self.obs()['action'],'busy')
    def test_paused_lane_only_and_no_ordinary_change(self):
        self.start();self.write("INSERT INTO jobs (id,target,message,state) VALUES ('download-cycle-test',?,'receipt','uncertain')",(NEW,));self.due();self.assertTrue(self.obs('watchdogEmit')['emitted']);p=self.call('peek');self.assertTrue(p['paused']);self.assertTrue(p['queueLane']);self.assertTrue(p['id'].startswith('watchdog-'));self.assertEqual(self.rows("SELECT state FROM jobs WHERE id='download-cycle-test'"),[('uncertain',)])
    def test_image_and_stop_preserves_evidence(self):
        import base64
        self.start();self.due();self.assertTrue(self.obs('watchdogEmit',image=base64.b64encode(b'\xff\xd8abc\xff\xd9').decode())['emitted']);self.assertEqual(len(self.rows('SELECT id FROM images')),1);self.call('watchdogStop',url=NEW);self.assertEqual(self.rows('SELECT state FROM jobs'),[('cancelled',)]);self.assertEqual(len(self.rows('SELECT id FROM images')),1)
    def test_rebind_revokes_and_no_renewal(self):
        self.start();self.assertFalse(self.call('watchdogStart',url=NEW,lease=str(uuid.uuid4()),seconds=60)['ok']);self.call('bind',url=OLD);self.assertFalse(self.obs()['ok']);self.assertFalse(self.obs(url=OLD)['ok'])
    def test_expired_not_emitted(self):
        self.start();self.due();self.clock+=3601;self.board();self.assertFalse(self.obs('watchdogEmit')['ok'])


class Michi27Recovery(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        for obj,name,value in ((kit,'DATA',pathlib.Path(self.tmp.name)),(host,'DATA',pathlib.Path(self.tmp.name)),(host,'gui_busy',lambda:False),(kit,'log',lambda *a:None),(kit,'timed_dialog',lambda *a,**kw:True)):
            p=patch.object(obj,name,value);p.start();self.addCleanup(p.stop)
        self.call('bind',url=NEW)
    def call(self,op,**kw):
        with contextlib.closing(host.db_open()) as d,d:return host.handle(d,dict(op=op,**kw))
    def write(self,q,args=()):
        with contextlib.closing(host.db_open()) as d,d:d.execute(q,args)
    def rows(self,q,args=()):
        with contextlib.closing(host.db_open()) as d:return d.execute(q,args).fetchall()
    def process(self,cmd):
        ident='op-'+str(uuid.uuid4());self.assertTrue(self.call('submitBlock',url=NEW,id=ident,payload=cmd)['ok'])
        with contextlib.closing(kit.history()) as d:kit.process_outgoing(d)
        self.assertEqual(self.rows('SELECT state FROM outgoing WHERE id=?',(ident,)),[('processed',)])
    def test_recovery_paused_native_menu_route(self):
        for ident,target,state in [('download-cycle-fixture',NEW,'uncertain'),('ordinary-fixture',NEW,'pending'),('other-fixture',OLD,'uncertain')]:
            self.write('INSERT INTO jobs (id,target,message,state) VALUES (?,?,?,?)',(ident,target,'fixture',state))
        self.process('<<<KIT-DELIVERY-STATUS>>>');p=self.call('peek');self.assertTrue(p['paused']);self.assertTrue(p['queueLane']);self.assertTrue(p['id'].startswith('queue-report-'))
        self.assertTrue(self.call('claim',url=NEW,id=p['id'])['ok']);self.call('finish',id=p['id'],state='submitted',note='fixture')
        self.assertTrue(self.call('peek')['paused']);self.assertEqual(self.rows("SELECT id,state FROM jobs WHERE id IN ('download-cycle-fixture','ordinary-fixture','other-fixture') ORDER BY id"),[('download-cycle-fixture','uncertain'),('ordinary-fixture','pending'),('other-fixture','uncertain')])
    def test_status_only_and_paused_lane(self):
        self.write("INSERT INTO jobs (id,target,message,state) VALUES ('ordinary-fixture',?,'fixture','blocked')",(NEW,))
        self.process('<<<KIT-DIAG-WATCHDOG>>>');p=self.call('peek');self.assertTrue(p['paused']);self.assertTrue(p['id'].startswith('watchdog-status-'));self.assertIn('"active": false',self.rows('SELECT message FROM jobs WHERE id=?',(p['id'],))[0][0]);self.assertEqual(self.rows("SELECT state FROM jobs WHERE id='ordinary-fixture'"),[('blocked',)])
    def test_session_end_revokes_before_peek(self):
        lease=str(uuid.uuid4());self.assertTrue(self.call('watchdogStart',url=NEW,lease=lease,seconds=30)['ok']);self.assertEqual(self.call('peek')['watchdogLease'],lease)
        for ident,state in [('eyes-'+'a'*32,'pending'),('eyes-'+'b'*32,'uncertain'),('eyes-'+'c'*32,'claimed')]:
            self.write('INSERT INTO jobs (id,target,message,state) VALUES (?,?,?,?)',(ident,NEW,'fixture',state));self.write('INSERT INTO michi26_watchdog_events VALUES (?,?,?,?,?)',(NEW,ident,lease,ident,1));self.write('INSERT INTO images VALUES (?,?)',(ident,b'fixture'));self.write('INSERT INTO image_approvals VALUES (?,?)',(ident,9999999999))
        kit.doctor_session_end();s=kit.michi27_watchdog_status(NEW);self.assertFalse(s['active']);self.assertFalse(s['session_present']);self.assertEqual(s['pending'],0);self.assertEqual(s['claimed'],1);self.assertEqual(s['uncertain_or_blocked'],1);self.assertEqual(s['retained_images'],3)
        self.assertEqual(self.rows('SELECT state FROM jobs ORDER BY id'),[('cancelled',),('uncertain',),('claimed',)]);self.assertEqual(self.rows('SELECT id FROM image_approvals ORDER BY id'),[]);self.assertEqual(s['image_approvals'],0);self.assertIsNone(self.call('peek')['watchdogLease'])
    def test_wrong_chat_status_denied(self):
        with self.assertRaises(kit.KitError):kit.michi27_watchdog_status(OLD)
    def test_browser_helpers(self):
        import shutil
        if not shutil.which('node'):self.skipTest('Node no disponible')
        js=kit.FIREFOX_FILES['background.js'];js=js[js.index('// .27: show authoritative'):js.index('async function badge(')]
        script="""const assert=require('node:assert/strict');let michi26Session={url:'chat',lease:'lease'};const calls=[];const native=async m=>{calls.push(m);return {ok:true};};\n"""+js+"""\n(async()=>{assert.equal(michi27Badge('...','espera').text,'WD…');assert.equal(michi27Badge('!','error').text,'WD!');michi27Sync({ok:true,target:'chat',watchdogLease:'lease'});assert.equal(michi27Badge('RDY','listo').text,'WD');michi27Sync({ok:true,target:'chat',watchdogLease:null});assert.equal(michi27Badge('RDY','listo').text,'RDY');assert.equal((await michi27QueueRequest({ok:true,target:'chat',queueReviewAllowed:false},'chat')).ok,false);assert.equal((await michi27QueueRequest({ok:true,target:'other',queueReviewAllowed:true},'chat')).ok,false);assert.equal((await michi27QueueRequest({ok:true,target:'chat',paused:true,queueReviewAllowed:true,guiBusy:false},'chat')).ok,true);assert.equal(calls.length,1);assert.equal(calls[0].payload,'<<<KIT-DELIVERY-STATUS>>>');assert.equal(calls[0].op,'submitBlock');})().catch(e=>{console.error(e);process.exitCode=1;});"""
        subprocess.run(['node','-e',script],check=True,timeout=15)


class Michi28PR(unittest.TestCase):
    def test_michi28_read_retry_once(self):
        report={'action':'create'};err=kit.GitTimeout();err.michi28_stage='refresh_main'
        with patch.object(kit,'michi24_pr_idle'),patch.object(kit,'delivery_target',return_value=NEW),patch.object(kit.time,'sleep'),patch.object(kit,'michi21_exec_snapshot',side_effect=[err,report]) as snap:
            self.assertEqual(kit.michi28_snapshot(NEW,'a'*40),report);self.assertEqual(snap.call_count,2)
        with patch.object(kit,'michi24_pr_idle'),patch.object(kit,'delivery_target',return_value=NEW),patch.object(kit.time,'sleep'),patch.object(kit,'michi21_exec_snapshot',side_effect=err) as snap:
            with self.assertRaises(kit.GitTimeout):kit.michi28_snapshot(NEW,'a'*40)
            self.assertEqual(snap.call_count,2)
    def test_michi28_no_retry_changed_identity(self):
        with patch.object(kit,'michi24_pr_idle'),patch.object(kit,'michi21_exec_snapshot',side_effect=kit.KitError('main cambió; no recuperar sin revisión nueva.')) as snap:
            with self.assertRaises(kit.KitError):kit.michi28_snapshot(NEW,'a'*40)
            snap.assert_called_once()
    def test_michi28_guard_wait_and_no_other_guard_retry(self):
        with patch.object(kit,'michi24_pr_idle',side_effect=[kit.KitError('Michi PR bloqueado: delivery_claimed'),None]),patch.object(kit,'delivery_target',return_value=NEW),patch.object(kit.time,'sleep'),patch.object(kit,'michi21_exec_snapshot',return_value={'action':'create'}) as snap:
            self.assertEqual(kit.michi28_snapshot(NEW,'a'*40),{'action':'create'});snap.assert_called_once()
        with patch.object(kit,'michi24_pr_idle',side_effect=kit.KitError('Michi PR bloqueado: doctor_active')),patch.object(kit,'michi21_exec_snapshot') as snap:
            with self.assertRaises(kit.KitError):kit.michi28_snapshot(NEW,'a'*40)
            snap.assert_not_called()
    def test_michi28_diagnostic_private(self):
        error=kit.KitError('PRIVATE https://secret.invalid/path');error.michi28_stage='pr_lookup'
        self.assertEqual(kit.michi28_diagnostic(error),{'stage':'pr_lookup','reason':'unknown','kind':'KitError'})
        error=kit.MichiGhError(1,b'HTTP 503 secret');error.michi28_stage='pr_post'
        self.assertEqual(kit.michi28_diagnostic(error),{'stage':'pr_post','reason':'github_transient','kind':'MichiGhError','returncode':1,'http_status':503})
    def test_michi28_post_once_uncertain_and_success(self):
        head='a'*40;base='b'*40;digest='c'*64;branch='kit-local/pre2.36.'+str(kit.update_version_number(kit.UPDATE_VERSION)+1)
        report={'head':head,'base':base,'branch':branch,'digest':digest,'state':'published','pr':None,'action':'create'}
        for fail in (True,False):
            with tempfile.TemporaryDirectory() as td,patch.object(kit,'DATA',pathlib.Path(td)),patch.object(kit,'delivery_target',return_value=NEW),patch.object(kit,'michi28_snapshot',return_value=report),patch.object(kit,'michi24_pr_idle'),patch.object(kit,'queue_delivery'),patch.object(kit,'michi_pr_view'),patch.object(kit,'michi_pr_validate'),patch.object(kit,'michi_gh') as gh:
                with contextlib.closing(kit.delivery_db()) as d,d:d.execute("INSERT OR REPLACE INTO settings VALUES ('target',?)",(NEW,))
                if fail:
                    gh.side_effect=kit.MichiGhError(1,b'HTTP 503 private')
                    with self.assertRaises(kit.MichiGhError) as e:kit.michi_pr_create(NEW,branch,head,base,digest,approved_report=report)
                    self.assertEqual(kit.michi28_diagnostic(e.exception)['stage'],'pr_post')
                else:
                    gh.return_value='{"number":28}'
                    self.assertEqual(kit.michi_pr_create(NEW,branch,head,base,digest,approved_report=report),28)
                gh.assert_called_once();self.assertIn('POST',gh.call_args.args)
                with contextlib.closing(kit.delivery_db()) as d:self.assertEqual(d.execute('SELECT state FROM michi21_build WHERE head=?',(head,)).fetchone(),('creating' if fail else 'registered',))


MICHI29_ISOLATED_ENGINE = r"""#!/usr/bin/env python3
import argparse, os, re, subprocess, sys
from pathlib import Path
PERMITIDO = re.compile(r'^docs/[A-Za-z0-9_\-./]+\.md$')
AUTOR = 'Kit (ChatGPT) <kit@classproject.invalid>'
ENCARGOS = 'docs/comunicaciones/privado/encargos/'
def parsear(texto):
    mensaje = None; archivos, movidas = [], []; actual, lineas = None, []
    for linea in texto.splitlines():
        if actual is None:
            if linea.startswith('<<<COMMIT '): mensaje = linea[len('<<<COMMIT '):].strip()
            elif linea.startswith('<<<MOVER '):
                partes = linea[len('<<<MOVER '):].split()
                if len(partes) != 2: sys.exit('Error mover')
                movidas.append(tuple(partes))
            elif linea.startswith('<<<ARCHIVO '): actual, lineas = linea[len('<<<ARCHIVO '):].strip(), []
        elif linea.rstrip() == '>>>FIN':
            archivos.append((actual, '\n'.join(lineas).rstrip('\n') + '\n')); actual = None
        else: lineas.append(linea)
    if actual is not None: sys.exit('Falta >>>FIN')
    return mensaje, archivos, movidas
def validar(ruta):
    if '..' in Path(ruta).parts or not PERMITIDO.match(ruta): sys.exit('Ruta no permitida')
def validar_movida(origen, destino):
    validar(origen); validar(destino)
    if not (origen.startswith(ENCARGOS + 'activos/') and destino.startswith(ENCARGOS + 'terminados/')): sys.exit('Movida no permitida')
def git(*args): subprocess.run(['git', *args], check=True)
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--prueba', action='store_true')
    ap.add_argument('--sin-push', action='store_true')
    ap.add_argument('--forzar', action='store_true')
    args = ap.parse_args()
    mensaje, archivos, movidas = parsear(sys.stdin.read())
    if not archivos and not movidas: sys.exit('Sin bloques')
    for ruta, _ in archivos: validar(ruta)
    for o, d in movidas: validar_movida(o, d)
    mensaje = mensaje or 'kit: actualiza'
    raiz = Path(subprocess.run(['git', 'rev-parse', '--show-toplevel'], capture_output=True, text=True, check=True).stdout.strip())
    for o, _ in movidas:
        if not (raiz / o).exists(): sys.exit('No existe origen')
    origen_de = {d: o for o, d in movidas}; perdidas_total = 0
    for ruta, contenido in archivos:
        actual = origen_de.get(ruta, ruta)
        previo = subprocess.run(['git', '-C', str(raiz), 'show', f'HEAD:{actual}'], capture_output=True, text=True)
        if previo.returncode != 0: continue
        nuevas = set(contenido.splitlines())
        perdidas_total += sum(1 for l in previo.stdout.splitlines() if l.strip() and l not in nuevas)
    if perdidas_total and not args.forzar: sys.exit(2)
    if args.prueba: return
    os.chdir(raiz)
    for o, d in movidas:
        (raiz / d).parent.mkdir(parents=True, exist_ok=True); git('mv', o, d)
    for ruta, contenido in archivos:
        destino = raiz / ruta; destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(contenido, encoding='utf-8'); git('add', ruta)
    git('commit', '--quiet', f'--author={AUTOR}', '-m', mensaje)
    if not args.sin_push: git('push', '--quiet')
if __name__ == '__main__': main()
"""


class Michi29Inserts(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root=pathlib.Path(self.tmp.name)
        repo_engine=HERE.parent/'kit-aplicar.py'
        if repo_engine.is_file():
            self.engine=repo_engine
            self.isolated_engine=False
        else:
            # Isolated 3-file update package: materialize an exact contract engine locally without skipping tests.
            self.engine=self.root/'kit-aplicar-isolated.py'
            self.engine.write_text(MICHI29_ISOLATED_ENGINE,encoding='utf-8')
            self.isolated_engine=True
        self.decision_doc=(
            '# Registro de decisiones\n\n'
            '| Fecha | Tema | Decisión | Estado |\n'
            '|---|---|---|---|\n'
            '| 2026-12-03 | Publicación de encargos en Kit Local | automática con cuenta regresiva | Decidida |\n'
        )
    def make_repo(self, files, symlinks=()):
        origin=self.root/('origin-'+uuid.uuid4().hex[:8])
        origin.mkdir()
        subprocess.run(['git','init','--initial-branch=main',str(origin)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        for k,v in [('user.name','Test'),('user.email','test@classproject.invalid')]:
            subprocess.run(['git','config',k,v],cwd=origin,check=True)
        eng=origin/'tools/kit-aplicar.py'; eng.parent.mkdir(parents=True,exist_ok=True); eng.write_bytes(self.engine.read_bytes())
        for rel,content in files.items():
            p=origin/rel; p.parent.mkdir(parents=True,exist_ok=True)
            if isinstance(content,bytes): p.write_bytes(content)
            else: p.write_text(content,encoding='utf-8',newline='')
        for rel,target in symlinks:
            p=origin/rel; p.parent.mkdir(parents=True,exist_ok=True); p.symlink_to(target)
        subprocess.run(['git','add','-A'],cwd=origin,check=True)
        subprocess.run(['git','commit','-m','base'],cwd=origin,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        sha=subprocess.run(['git','rev-parse','HEAD'],cwd=origin,check=True,text=True,stdout=subprocess.PIPE).stdout.strip()
        return origin,sha
    def insert_block(self, sha, path, orig_bytes, position, anchor, content, msg='insercion verificable', extra=''):
        digest=hashlib.sha256(orig_bytes if isinstance(orig_bytes,bytes) else orig_bytes.encode('utf-8')).hexdigest()
        return (
            f'<<<COMMIT kit: {msg}\n'
            f'<<<BASE {sha}\n'
            f'<<<INSERTAR {path} {digest} {position}\n'
            f'<<<ANCLA\n{anchor}\n>>>FIN-ANCLA\n'
            f'<<<CONTENIDO\n{content}\n>>>FIN\n'
            + extra
        )
    def test_michi29_large_document_before_and_after_preserves_all_lines(self):
        large=''.join(['# Guía extensa\n\n']+[f'## Sección {i:04d}\n\nContenido estable de la sección {i:04d}.\n\n' for i in range(1,625)]+['## Cierre\nFin del documento.\n'])
        orig_lines=large.splitlines(keepends=True)
        self.assertGreater(len(orig_lines),2400)
        origin,sha=self.make_repo({'docs/guia-extensa.md':large,'docs/03-registro-de-decisiones.md':self.decision_doc})
        snap=kit.read_snapshot(origin,['docs/guia-extensa.md#L1-L10'],fetch=str(origin))
        self.assertIn('Base: '+sha,snap)
        self.assertIn('SHA256: '+hashlib.sha256(large.encode('utf-8')).hexdigest(),snap)
        raw_before=self.insert_block(sha,'docs/guia-extensa.md',large,'ANTES','## Sección 0300\n\nContenido estable de la sección 0300.','## Sección 0299B\n\nTexto nuevo verificado.\n')
        parsed=kit.michi21_parse(raw_before)
        with tempfile.TemporaryDirectory() as td:
            work,base_sha,new_sha,diff,forced=kit.prepare(pathlib.Path(td),str(origin),('Test','test@classproject.invalid'),self.engine,parsed,lambda *_:False)
            self.assertEqual(base_sha,sha); self.assertNotEqual(new_sha,sha); self.assertFalse(forced)
            self.assertEqual(parsed.validated,{'explicit':True,'history':False})
            reconstructed=(work/'docs/guia-extensa.md').read_text(encoding='utf-8')
            new_lines=reconstructed.splitlines(keepends=True)
            self.assertEqual(len(new_lines),len(orig_lines)+4)
            idx=orig_lines.index('## Sección 0300\n')
            self.assertEqual(new_lines[:idx]+new_lines[idx+4:],orig_lines)
            self.assertIn('+Texto nuevo verificado.',diff)
            self.assertFalse(any(l.startswith('-') and not l.startswith('---') for l in diff.splitlines()))
        raw_after=self.insert_block(sha,'docs/guia-extensa.md',large,'DESPUES','## Cierre\nFin del documento.','\n## Anexo final\nAgregado al cierre.')
        parsed_after=kit.michi21_parse(raw_after)
        with tempfile.TemporaryDirectory() as td:
            work,_,new_sha,diff,forced=kit.prepare(pathlib.Path(td),str(origin),('Test','test@classproject.invalid'),self.engine,parsed_after,lambda *_:False)
            self.assertFalse(forced)
            reconstructed=(work/'docs/guia-extensa.md').read_text(encoding='utf-8')
            self.assertTrue(reconstructed.startswith(large))
            self.assertTrue(reconstructed.endswith('\n## Anexo final\nAgregado al cierre.\n'))
    def test_michi29_protected_history_implicit_vs_middle(self):
        canal='# Canal Cat-Kit\n\n## Abiertos\n\n### K-011 · Kit → Cat · aviso · abierto\n2026-12-03\nResumen previo.\n'
        bitacora='# Bitácora\n\n> Actualizado: 2026-12-03\n\n## Entradas\n\n### 2026-12-03 · Kit\n\n- Decidido: cierre .28.\n\n### 2026-12-02 · Cat\n\n- Decidido: base previa.\n'
        origin,sha=self.make_repo({
            'docs/comunicaciones/privado/canales/cat-kit.md':canal,
            'docs/04-bitacora-y-traspaso.md':bitacora,
            'docs/03-registro-de-decisiones.md':self.decision_doc,
        })
        # Top boundary insertion in protected channel is implicit (not history rewrite)
        raw_top=self.insert_block(sha,'docs/comunicaciones/privado/canales/cat-kit.md',canal,'ANTES','### K-011 · Kit → Cat · aviso · abierto','### K-012 · Kit → Cat · aviso · abierto\n2026-12-03\nNueva entrada.\n')
        p_top=kit.michi21_parse(raw_top)
        with tempfile.TemporaryDirectory() as td:
            work,_,_,_,forced=kit.prepare(pathlib.Path(td),str(origin),('Test','test@classproject.invalid'),self.engine,p_top,lambda *_:False)
            self.assertFalse(forced)
            self.assertEqual(p_top.validated,{'explicit':False,'history':False})
            manual,seconds,_=kit.publication_policy(work,sha,p_top.effective,False)
            self.assertFalse(manual); self.assertEqual(seconds,15)
        # Middle insertion in protected log triggers HISTORIAL PROTEGIDO (history=True -> 30 s)
        raw_mid=self.insert_block(sha,'docs/04-bitacora-y-traspaso.md',bitacora,'DESPUES','- Decidido: base previa.','- Nota histórica intercalada.')
        p_mid=kit.michi21_parse(raw_mid)
        with tempfile.TemporaryDirectory() as td:
            work,_,_,_,forced=kit.prepare(pathlib.Path(td),str(origin),('Test','test@classproject.invalid'),self.engine,p_mid,lambda *_:False)
            self.assertFalse(forced)
            self.assertEqual(p_mid.validated,{'explicit':True,'history':True})
        # New row at top of decision table is implicit
        raw_dec=self.insert_block(sha,'docs/03-registro-de-decisiones.md',self.decision_doc,'ANTES','| 2026-12-03 | Publicación de encargos en Kit Local | automática con cuenta regresiva | Decidida |','| 2026-12-04 | Inserciones verificables | Aprobado en pruebas | Pendiente |')
        p_dec=kit.michi21_parse(raw_dec)
        with tempfile.TemporaryDirectory() as td:
            kit.prepare(pathlib.Path(td),str(origin),('Test','test@classproject.invalid'),self.engine,p_dec,lambda *_:False)
            self.assertEqual(p_dec.validated,{'explicit':False,'history':False})
    def test_michi29_rejects_old_base_hash_mismatch_and_missing_file(self):
        doc='# Doc\n\n## Sección A\nContenido.\n'
        origin,sha=self.make_repo({'docs/doc.md':doc,'docs/03-registro-de-decisiones.md':self.decision_doc})
        # Stale base
        raw_old=self.insert_block('0'*40,'docs/doc.md',doc,'DESPUES','## Sección A','Nuevo párrafo.')
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(kit.OperationError) as e:
                kit.prepare(pathlib.Path(td),str(origin),('Test','test@classproject.invalid'),self.engine,kit.michi21_parse(raw_old),lambda *_:False)
            self.assertEqual(e.exception.code,'BASE_MISMATCH')
        # Wrong original SHA-256
        raw_hash=self.insert_block(sha,'docs/doc.md','otro contenido distinto','DESPUES','## Sección A','Nuevo párrafo.')
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(kit.Michi21ValidationError) as e:
                kit.prepare(pathlib.Path(td),str(origin),('Test','test@classproject.invalid'),self.engine,kit.michi21_parse(raw_hash),lambda *_:False)
            self.assertEqual(e.exception.validator_code,'INSERT_HASH_MISMATCH')
            self.assertNotIn('Contenido.',kit.michi21_validation_report(e.exception))
        # Missing file in base
        raw_missing=self.insert_block(sha,'docs/no-existe.md',doc,'DESPUES','## Sección A','Nuevo párrafo.')
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(kit.Michi21ValidationError) as e:
                kit.prepare(pathlib.Path(td),str(origin),('Test','test@classproject.invalid'),self.engine,kit.michi21_parse(raw_missing),lambda *_:False)
            self.assertEqual(e.exception.validator_code,'INSERT_MISSING_FILE')
    def test_michi29_rejects_ambiguous_missing_and_invalid_anchors(self):
        doc='# Doc\n\n## Parte 1\n---\nTexto 1.\n\n## Parte 2\n---\nTexto 2.\n'
        origin,sha=self.make_repo({'docs/doc.md':doc,'docs/03-registro-de-decisiones.md':self.decision_doc})
        # Ambiguous single-line anchor ('---' appears twice)
        raw_amb=self.insert_block(sha,'docs/doc.md',doc,'DESPUES','---','Nuevo bloque.')
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(kit.Michi21ValidationError) as e:
                kit.prepare(pathlib.Path(td),str(origin),('Test','test@classproject.invalid'),self.engine,kit.michi21_parse(raw_amb),lambda *_:False)
            self.assertEqual(e.exception.validator_code,'AMBIGUOUS_ANCHOR')
            self.assertEqual(e.exception.details[0]['matches'],2)
        # Missing anchor
        raw_miss=self.insert_block(sha,'docs/doc.md',doc,'DESPUES','## Parte inexistente','Nuevo bloque.')
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(kit.Michi21ValidationError) as e:
                kit.prepare(pathlib.Path(td),str(origin),('Test','test@classproject.invalid'),self.engine,kit.michi21_parse(raw_miss),lambda *_:False)
            self.assertEqual(e.exception.validator_code,'ANCHOR_NOT_FOUND')
        # Multi-line anchor disambiguates cleanly
        raw_unique=self.insert_block(sha,'docs/doc.md',doc,'DESPUES','## Parte 2\n---','Nuevo bloque en parte 2.')
        with tempfile.TemporaryDirectory() as td:
            work,_,_,_,forced=kit.prepare(pathlib.Path(td),str(origin),('Test','test@classproject.invalid'),self.engine,kit.michi21_parse(raw_unique),lambda *_:False)
            self.assertFalse(forced)
            self.assertIn('## Parte 2\n---\nNuevo bloque en parte 2.\nTexto 2.\n',(work/'docs/doc.md').read_text(encoding='utf-8'))
        # Empty / whitespace-only / oversized anchor rejected at parse
        for bad_anchor in ('','   ','\n'.join(f'linea {i}' for i in range(51))):
            raw_bad=self.insert_block(sha,'docs/doc.md',doc,'DESPUES',bad_anchor,'Texto.')
            with self.assertRaises(kit.Michi21ValidationError): kit.michi21_parse(raw_bad)
    def test_michi29_rejects_duplicates_and_conflicting_targets(self):
        doc='# Doc\n\n## Sección 1\nElemento existente.\n\n## Sección 2\nOtro.\n'
        origin,sha=self.make_repo({'docs/doc.md':doc,'docs/03-registro-de-decisiones.md':self.decision_doc})
        digest=hashlib.sha256(doc.encode('utf-8')).hexdigest()
        # Duplicate content already present in document
        raw_dup_content=self.insert_block(sha,'docs/doc.md',doc,'DESPUES','## Sección 2','Elemento existente.')
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(kit.Michi21ValidationError) as e:
                kit.prepare(pathlib.Path(td),str(origin),('Test','test@classproject.invalid'),self.engine,kit.michi21_parse(raw_dup_content),lambda *_:False)
            self.assertEqual(e.exception.validator_code,'DUPLICATE_INSERTION')
        # Duplicate target path across two <<<INSERTAR blocks
        raw_dup_target=self.insert_block(sha,'docs/doc.md',doc,'DESPUES','## Sección 1','Uno.',extra=f'<<<INSERTAR docs/doc.md {digest} DESPUES\n<<<ANCLA\n## Sección 2\n>>>FIN-ANCLA\n<<<CONTENIDO\nDos.\n>>>FIN\n')
        with self.assertRaises(kit.Michi21ValidationError) as e: kit.michi21_parse(raw_dup_target)
        self.assertEqual(e.exception.validator_code,'DUPLICATE_TARGET')
        # Conflicting <<<INSERTAR + <<<ARCHIVO on same path
        raw_conflict=self.insert_block(sha,'docs/doc.md',doc,'DESPUES','## Sección 1','Uno.',extra='<<<ARCHIVO docs/doc.md\n# Otro\n>>>FIN\n')
        with self.assertRaises(kit.Michi21ValidationError) as e: kit.michi21_parse(raw_conflict)
        self.assertEqual(e.exception.validator_code,'DUPLICATE_TARGET')
        # Conflicting <<<EDIT on <<<INSERTAR target
        raw_edit_conflict=f'<<<COMMIT kit: bad\n<<<BASE {sha}\n<<<EDIT docs/doc.md 0 0 {"a"*64} {"b"*64}>>>\n<<<INSERTAR docs/doc.md {digest} DESPUES\n<<<ANCLA\n## Sección 1\n>>>FIN-ANCLA\n<<<CONTENIDO\nUno.\n>>>FIN\n'
        with self.assertRaises(kit.Michi21ValidationError) as e: kit.michi21_parse(raw_edit_conflict)
        self.assertEqual(e.exception.validator_code,'INVALID_INTENT')
        # Conflicting <<<MOVER + <<<INSERTAR on same path
        act='docs/comunicaciones/privado/encargos/activos/K-E099-test.md'
        done='docs/comunicaciones/privado/encargos/terminados/2026-12/K-E099-test.md'
        raw_move_conflict=f'<<<COMMIT kit: bad\n<<<BASE {sha}\n<<<MOVER {act} {done}\n<<<INSERTAR {done} {digest} DESPUES\n<<<ANCLA\n## Sección 1\n>>>FIN-ANCLA\n<<<CONTENIDO\nUno.\n>>>FIN\n'
        with self.assertRaises(kit.Michi21ValidationError) as e: kit.michi21_parse(raw_move_conflict)
        self.assertEqual(e.exception.validator_code,'DUPLICATE_TARGET')
    def test_michi29_rejects_forbidden_routes_and_symlinks(self):
        sha='a'*40; h='b'*64
        for bad_path in ('tools/kit-local/kit-local.py','.github/workflows/ci.yml','docs/../AGENTS.md','docs/.git/config','docs/a/./b.md','docs/script.py','/etc/passwd'):
            raw=f'<<<COMMIT kit: bad route\n<<<BASE {sha}\n<<<INSERTAR {bad_path} {h} DESPUES\n<<<ANCLA\nlinea\n>>>FIN-ANCLA\n<<<CONTENIDO\nnueva\n>>>FIN\n'
            with self.assertRaises(kit.Michi21ValidationError) as e: kit.michi21_parse(raw)
            self.assertEqual(e.exception.validator_code,'INVALID_ROUTE')
            self.assertNotIn(bad_path,kit.michi21_validation_report(e.exception))
        # Symlink stored in Git is rejected
        origin,sha_sym=self.make_repo({'docs/real.md':'# Real\n','docs/03-registro-de-decisiones.md':self.decision_doc},symlinks=[('docs/link.md','real.md')])
        raw_sym=self.insert_block(sha_sym,'docs/link.md','# Real\n','DESPUES','# Real','Nuevo.')
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(kit.Michi21ValidationError) as e:
                kit.prepare(pathlib.Path(td),str(origin),('Test','test@classproject.invalid'),self.engine,kit.michi21_parse(raw_sym),lambda *_:False)
            self.assertEqual(e.exception.validator_code,'INSERT_FORMAT_UNSUPPORTED')
    def test_michi29_rejects_unsupported_formats_and_size_limits(self):
        for name,raw_bytes in [
            ('crlf',b'# Doc\r\nLinea.\r\n'),
            ('no_eof_nl',b'# Doc\nLinea.'),
            ('trailing_blank',b'# Doc\nLinea.\n\n'),
            ('contains_fin',b'# Doc\n>>>FIN\nLinea.\n'),
        ]:
            origin,sha=self.make_repo({'docs/doc.md':raw_bytes,'docs/03-registro-de-decisiones.md':self.decision_doc})
            raw=self.insert_block(sha,'docs/doc.md',raw_bytes,'DESPUES','# Doc','Nuevo.')
            with tempfile.TemporaryDirectory() as td:
                with self.assertRaises(kit.Michi21ValidationError,msg=name) as e:
                    kit.prepare(pathlib.Path(td),str(origin),('Test','test@classproject.invalid'),self.engine,kit.michi21_parse(raw),lambda *_:False)
                self.assertEqual(e.exception.validator_code,'INSERT_FORMAT_UNSUPPORTED')
        # Trailing blank line when inserting at EOF is rejected to prevent silent stripping by kit-aplicar.py
        doc='# Doc\nFin.\n'
        origin,sha=self.make_repo({'docs/doc.md':doc,'docs/03-registro-de-decisiones.md':self.decision_doc})
        raw_eof_blank=self.insert_block(sha,'docs/doc.md',doc,'DESPUES','Fin.','Nuevo.\n')
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(kit.Michi21ValidationError) as e:
                kit.prepare(pathlib.Path(td),str(origin),('Test','test@classproject.invalid'),self.engine,kit.michi21_parse(raw_eof_blank),lambda *_:False)
            self.assertEqual(e.exception.validator_code,'INSERT_FORMAT_UNSUPPORTED')
        # Document exceeding 6000 lines is rejected with CONTENT_LIMIT
        huge=''.join(f'Linea {i}\n' for i in range(6005))
        origin_h,sha_h=self.make_repo({'docs/huge.md':huge,'docs/03-registro-de-decisiones.md':self.decision_doc})
        raw_huge=self.insert_block(sha_h,'docs/huge.md',huge,'DESPUES','Linea 1','Extra.')
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(kit.Michi21ValidationError) as e:
                kit.prepare(pathlib.Path(td),str(origin_h),('Test','test@classproject.invalid'),self.engine,kit.michi21_parse(raw_huge),lambda *_:False)
            self.assertEqual(e.exception.validator_code,'CONTENT_LIMIT')
    def test_michi29_combined_insert_and_new_file_preserves_diff_and_timers(self):
        doc='# Informe\n\n## Sección 1\nTexto original.\n'
        origin,sha=self.make_repo({'docs/informe.md':doc,'docs/03-registro-de-decisiones.md':self.decision_doc})
        raw=self.insert_block(sha,'docs/informe.md',doc,'DESPUES','Texto original.','\n## Sección 2\nInsertado.',extra='<<<ARCHIVO docs/nuevo.md\n# Nuevo\nContenido.\n>>>FIN\n')
        seen={}
        def fake_confirm(preview,manual,seconds,reason,approval):
            seen['text']=preview.read_text(encoding='utf-8'); seen['manual']=manual; seen['seconds']=seconds; seen['reason']=reason
            return False  # Cancel before push to verify preview & timer without touching remotes
        with tempfile.TemporaryDirectory() as td,patch.object(kit,'DATA',pathlib.Path(td)),patch.object(kit,'log'),patch.object(kit,'notify'),patch.object(kit,'speak'),patch.object(kit,'repo_info',return_value=(str(origin),str(origin),('Test','test@classproject.invalid'),self.engine)),patch.object(kit,'sync_checkout',return_value='ok'),patch.object(kit,'delivery_target',return_value=NEW),patch.object(kit,'queue_delivery'),patch.object(kit,'confirm_publication',side_effect=fake_confirm):
            with contextlib.closing(kit.history()) as db:
                kit.handle(raw,hashlib.sha256(raw.encode()).hexdigest(),db,native_target=NEW)
        self.assertFalse(seen['manual']); self.assertEqual(seen['seconds'],30)
        self.assertIn('diff --git a/docs/informe.md b/docs/informe.md',seen['text'])
        self.assertIn('+Insertado.',seen['text'])
        self.assertIn('diff --git a/docs/nuevo.md b/docs/nuevo.md',seen['text'])
    def test_michi29_browser_validator_and_permissions_unchanged(self):
        import shutil
        manifest=json.loads(kit.FIREFOX_FILES['manifest.json'])
        self.assertEqual(manifest['permissions'],['nativeMessaging','https://chatgpt.com/*','clipboardWrite','idle','activeTab','menus'])
        self.assertEqual(manifest['version'],'0.3.36.'+str(kit.update_version_number(kit.UPDATE_VERSION)))
        disk_present=[name for name in kit.FIREFOX_FILES if (HERE/name).is_file()]
        if disk_present:
            # In the full repository all four standalone Firefox files must exist and match FIREFOX_FILES byte-for-byte.
            self.assertEqual(set(disk_present),set(kit.FIREFOX_FILES))
            for name,content in kit.FIREFOX_FILES.items():
                self.assertEqual((HERE/name).read_text(encoding='utf-8'),content)
        else:
            # In the isolated 3-file updater package verify embedded integrity, syntax and JS parse directly.
            inspected=kit.update_inspect((HERE/'kit-local.py').read_bytes(),kit.UPDATE_VERSION)
            self.assertEqual(inspected,kit.FIREFOX_FILES)
            compile(kit.FIREFOX_FILES['kit-firefox-host.py'],'kit-firefox-host.py','exec')
            if shutil.which('node'):
                for js_name in ('content.js','background.js'):
                    js_tmp=self.root/js_name; js_tmp.write_text(kit.FIREFOX_FILES[js_name],encoding='utf-8')
                    subprocess.run(['node','--check',str(js_tmp)],check=True,timeout=15)
        if not shutil.which('node'): self.skipTest('node no disponible')
        js=kit.FIREFOX_FILES['content.js']
        a=js.index('const autoTests ='); b=js.index('function lastUser()',a)
        snippet=js[a:b]
        script=(
            "const assert=require('node:assert/strict');\n"
            +snippet+
            "\nconst sha='a'.repeat(40), h='b'.repeat(64);\n"
            "const ok=`<<<COMMIT kit: ins\\n<<<BASE ${sha}\\n<<<INSERTAR docs/a.md ${h} ANTES\\n<<<ANCLA\\n# Titulo\\n>>>FIN-ANCLA\\n<<<CONTENIDO\\nNuevo.\\n>>>FIN`;\n"
            "assert.equal(isAutoBlock(ok),true);\n"
            "assert.equal(michi21Assessment([ok]),null);\n"
            "const badRoute=ok.replace('docs/a.md','tools/kit-local/kit-local.py');\n"
            "assert.equal(isAutoBlock(badRoute),false);\n"
            "assert.equal(michi21Assessment([badRoute]),'BLOCK_FRAGMENTED');\n"
            "const badTraversal=ok.replace('docs/a.md','docs/../AGENTS.md');\n"
            "assert.equal(isAutoBlock(badTraversal),false);\n"
            "const badPos=ok.replace(' ANTES',' MEDIO');\n"
            "assert.equal(isAutoBlock(badPos),false);\n"
            "const missingFin=ok.replace(/\\n>>>FIN$/,'');\n"
            "assert.equal(isAutoBlock(missingFin),false);\n"
            "assert.equal(michi21Assessment([missingFin]),'MISSING_FIN');\n"
            "const emptyAnchor=ok.replace('# Titulo','   ');\n"
            "assert.equal(isAutoBlock(emptyAnchor),false);\n"
            "const missingAnchorEnd=ok.replace('>>>FIN-ANCLA\\n','');\n"
            "assert.equal(isAutoBlock(missingAnchorEnd),false);\n"
            "assert.equal(isAutoBlock(`<<<KIT-AGENT-PR-REVIEW 30 ${sha} ${sha}>>>`),true);\n"
            "assert.equal(isAutoBlock(`<<<KIT-AGENT-PR-MERGE 30 ${sha} ${sha} ${h}>>>`),true);\n"
            "assert.equal(isAutoBlock(`<<<KIT-RECOVER-FLOW update-${h} ${'c'.repeat(32)}>>>`),true);\n"
            "assert.equal(isAutoBlock(`<<<KIT-RECOVER-FLOW update-${h} bad>>>`),false);\n"
        )
        subprocess.run(['node','-e',script],check=True,timeout=15)


class Michi30Autonomy(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.data=pathlib.Path(self.tmp.name)/'data'; self.data.mkdir()
        self.root=pathlib.Path(self.tmp.name)/'work'; self.root.mkdir()
        for obj,name,value in ((kit,'DATA',self.data),(host,'DATA',self.data),(kit,'log',lambda *a:None),(kit,'_notice_output',lambda *a:None),(host,'gui_busy',lambda:False)):
            p=patch.object(obj,name,value); p.start(); self.addCleanup(p.stop)
        self.addCleanup(kit.AUTO_EYES.clear)
        with contextlib.closing(host.db_open()) as d,d:
            host.handle(d,{'op':'bind','url':NEW})

    def rows(self,q,args=()):
        with contextlib.closing(kit.delivery_db()) as d: return d.execute(q,args).fetchall()

    def test_michi30_version_and_direct_upgrade_from_28(self):
        self.assertEqual(kit.UPDATE_VERSION,'0.3.0-pre2.36.78')
        manifest=json.loads(kit.FIREFOX_FILES['manifest.json'])
        self.assertEqual(manifest['version'],'0.3.36.78')
        self.assertGreater(kit.update_version_number(kit.UPDATE_VERSION),kit.update_version_number('0.3.0-pre2.36.28'))
        kit.update_inspect((HERE/'kit-local.py').read_bytes(),kit.UPDATE_VERSION)
        self.assertIsNotNone(host.DOWNLOAD_RE.fullmatch('<<<KIT-DOWNLOAD kit-local-pre2.36.79-generar.py '+'a'*64+'>>>'))
        self.assertIsNone(host.DOWNLOAD_RE.fullmatch('<<<KIT-DOWNLOAD kit-local-pre2.36.78-generar.py '+'a'*64+'>>>'))
        # Host reload_handshake in .30 supports direct jump .28 -> .30, rejects same or downgrade.
        sha='d'*64
        kit.michi15_reload_stage(NEW,'0.3.0-pre2.36.78',sha)
        with contextlib.closing(host.db_open()) as d,d:
            d.execute("INSERT INTO jobs (id,target,message,state) VALUES (?,?,?,'submitted')",('update-installed-'+sha,NEW,'ok'))
            self.assertEqual(host.handle(d,{'op':'reloadPoll','url':NEW,'version':'0.3.36.28'})['action'],'claim')
            self.assertFalse(host.handle(d,{'op':'reloadPoll','url':NEW,'version':'0.3.36.79'})['ok'])
            self.assertEqual(host.handle(d,{'op':'reloadClaim','url':NEW,'version':'0.3.36.28'})['action'],'reload')
            self.assertEqual(host.handle(d,{'op':'reloadConfirm','url':NEW,'version':'0.3.36.78','contentVersion':'0.3.36.78'})['action'],'confirmed')

    def test_michi30_reuse_idle_agent_new_plan_and_revoke_prior_auth(self):
        sha='a'*40; team={'ia-ag1':'nuevo'}; plan='plan nuevo'; identity=('org.kde.konsole',':1.42','/Sessions/1','/Windows/1')
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("INSERT OR REPLACE INTO settings VALUES ('watchdog_session',?)",(json.dumps({'target':NEW,'lease':str(uuid.uuid4()),'seconds':30,'boot':'b','expires':9999999999,'mode':'development','scope':None}),))
            d.execute("INSERT OR REPLACE INTO settings VALUES ('download_cycle',?)",(json.dumps({'target':NEW,'version':50,'expires':9999999999,'remaining':2,'boot':'b'}),))
            d.execute("INSERT OR REPLACE INTO dispatch_review VALUES ('K-E018','ia-ag1','nuevo','0','old',?,'pending',NULL,NULL,NULL)",(NEW,))
        kit.AUTO_EYES.update({'portal':{'restore_token':'secret-token'},'lease':'old-lease'})
        with contextlib.ExitStack() as st:
            mocks={n:st.enter_context(patch.object(kit,n,**kw)) for n,kw in {
                'delivery_target':{'return_value':NEW},'michi22_session_guard':{},
                'refresh_agents':{'return_value':(self.root,sha)},'plan_today':{'return_value':(plan,team)},
                'open_tabs':{'return_value':{'ia-ag1'}},'michi18_plan_approved':{'return_value':False},
                'board':{'return_value':(False,[])},'michi22_session_recheck':{'return_value':self.root},
                'michi30_verify_reusable_agent':{'return_value':identity},
                'michi22_session_dialog':{'return_value':(True,{'mode':'timer'})},
                'run':{},'doctor_session_begin':{},'michi23_select_session_tab':{'return_value':True},
            }.items()}
            kit.start_session(False,target=NEW)
            self.assertEqual([c.kwargs['seconds'] for c in mocks['michi22_session_dialog'].call_args_list],[30,3])
            mocks['run'].assert_not_called()  # Never invokes abrir-equipo.sh or duplicates Konsole
            mocks['doctor_session_begin'].assert_called_once()
        self.assertEqual(kit.AUTO_EYES,{})
        self.assertEqual(self.rows("SELECT key FROM settings WHERE key IN ('watchdog_session','download_cycle','eyes_auto_lease')"),[])
        self.assertEqual(self.rows("SELECT state FROM dispatch_review WHERE task='K-E018'"),[('cancelled',)])
        approval=json.loads((self.data/'approved-plan.json').read_text(encoding='utf-8'))
        self.assertEqual(approval['digest'],hashlib.sha256(plan.encode()).hexdigest())
        jobs=self.rows("SELECT id,message FROM jobs WHERE id LIKE 'session-reuse-%'")
        self.assertEqual(len(jobs),1); self.assertIn('Autorizaciones del plan anterior: revocadas',jobs[0][1])

    def test_michi30_reuse_rejects_conflict_busy_wrong_identity_and_concurrent_change(self):
        sha='a'*40; team={'ia-ag1':'nuevo'}; plan='plan nuevo'; identity=('org.kde.konsole',':1.42','/Sessions/1','/Windows/1')
        # 1. Wrong open tabs -> SESSION_CONFLICT
        with patch.object(kit,'delivery_target',return_value=NEW),patch.object(kit,'michi22_session_guard'),patch.object(kit,'refresh_agents',return_value=(self.root,sha)),patch.object(kit,'plan_today',return_value=(plan,team)),patch.object(kit,'open_tabs',return_value={'ia-ag1','app-cx1'}),patch.object(kit,'michi18_plan_approved',return_value=False):
            with self.assertRaises(kit.OperationError) as e: kit.start_session(False,target=NEW)
            self.assertEqual(e.exception.code,'SESSION_CONFLICT')
        # 2. Busy agent board -> SESSION_BUSY
        with patch.object(kit,'delivery_target',return_value=NEW),patch.object(kit,'michi22_session_guard'),patch.object(kit,'refresh_agents',return_value=(self.root,sha)),patch.object(kit,'plan_today',return_value=(plan,team)),patch.object(kit,'open_tabs',return_value={'ia-ag1'}),patch.object(kit,'michi18_plan_approved',return_value=False),patch.object(kit,'board',return_value=(True,[])):
            with self.assertRaises(kit.OperationError) as e: kit.start_session(False,target=NEW)
            self.assertEqual(e.exception.code,'SESSION_BUSY')
        # 3. Unverifiable / wrong Konsole process identity -> SESSION_CONFLICT
        with patch.object(kit,'phase0',return_value={'ia-ag1'}),patch.object(kit,'board',return_value=(False,[])),patch.object(kit,'eyes_identity',side_effect=kit.KitError('no registry')):
            with self.assertRaises(kit.OperationError) as e: kit.michi30_verify_reusable_agent(self.root,sha,team)
            self.assertEqual(e.exception.code,'SESSION_CONFLICT')
        # 4. Concurrent identity change between plan review and reuse confirmation -> SESSION_CHANGED
        other_identity=('org.kde.konsole',':1.99','/Sessions/2','/Windows/1')
        with patch.object(kit,'delivery_target',return_value=NEW),patch.object(kit,'michi22_session_guard'),patch.object(kit,'refresh_agents',return_value=(self.root,sha)),patch.object(kit,'plan_today',return_value=(plan,team)),patch.object(kit,'open_tabs',return_value={'ia-ag1'}),patch.object(kit,'michi18_plan_approved',return_value=False),patch.object(kit,'board',return_value=(False,[])),patch.object(kit,'michi22_session_recheck',return_value=self.root),patch.object(kit,'michi22_session_dialog',return_value=(True,{'mode':'timer'})),patch.object(kit,'michi30_verify_reusable_agent',side_effect=[identity,other_identity]),patch.object(kit,'doctor_session_begin') as begin:
            with self.assertRaises(kit.OperationError) as e: kit.start_session(False,target=NEW)
            self.assertEqual(e.exception.code,'SESSION_CHANGED'); begin.assert_not_called()

    def test_michi30_eyes_restore_verifiable_and_revocation(self):
        # Verify stream parser does NOT treat ScreenCast id/mapping_id as guaranteed persistent identity across sessions.
        node,meta=kit.michi30_window_stream([(42,{'source_type':2,'mapping_id':'win-ia-ag1'})],2)
        self.assertEqual((node,meta['stream_id'],meta['identity_guaranteed']),(42,'win-ia-ag1',False))
        # Even matching stream_id/mapping_id is rejected when identity_guaranteed is False.
        with self.assertRaises(kit.OperationError) as e: kit.michi30_verify_restored_stream(meta,'win-ia-ag1')
        self.assertEqual(e.exception.code,'RESTORE_UNVERIFIABLE')
        # Only an explicitly guaranteed identity passes verification.
        kit.michi30_verify_restored_stream({'stream_id':'win-ia-ag1','source_type':2,'identity_guaranteed':True},'win-ia-ag1')
        for bad_meta,expected in [
            ({'stream_id':'','source_type':2,'identity_guaranteed':True},'win-ia-ag1'),
            ({'stream_id':'other-win','source_type':2,'identity_guaranteed':True},'win-ia-ag1'),
            ({'stream_id':'win-ia-ag1','source_type':1,'identity_guaranteed':True},'win-ia-ag1'),
            ({'stream_id':'win-ia-ag1','source_type':2,'identity_guaranteed':False},'win-ia-ag1'),
        ]:
            with self.assertRaises(kit.OperationError) as e: kit.michi30_verify_restored_stream(bad_meta,expected)
            self.assertEqual(e.exception.code,'RESTORE_UNVERIFIABLE')
        self.assertIn('restauración oficial verificada',kit.michi25_capture_note('restored','lease',False))
        # Simulated autonomous capture with explicit guarantee: retained pipe fails -> official restore succeeds.
        identity=('org.kde.konsole',':1.7','/Sessions/1','/Windows/1')
        bus_old=object(); bus_new=object()
        lease='lease-123'
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("INSERT OR REPLACE INTO settings VALUES ('eyes_auto_lease',?)",(lease,))
        kit.AUTO_EYES.update(portal={'bus':bus_old,'session':'/org/freedesktop/portal/desktop/session/t/1','node':10,'stream_id':'win-ia-ag1','restore_token':'tok-secret-1','identity_guaranteed':True,'source_type':2},identity=identity,scope='scope-1',test=False,target=NEW,lease=lease,deadline=kit.time.monotonic()+600)
        calls=[]
        def fake_capture(source_type=2,retained=None,restore_token=None,expected_stream_id=None):
            calls.append((source_type,restore_token,expected_stream_id))
            if restore_token is None: raise kit.OperationError('CAPTURE_PORTAL','stream closed')
            retained.update(bus=bus_new,session='/org/freedesktop/portal/desktop/session/t/2',node=11,stream_id='win-ia-ag1',restore_token='tok-secret-2',identity_guaranteed=True,source_type=2,restored=True)
            return b'\x89PNG\r\n\x1a\nfake'
        with patch.object(kit,'delivery_target',return_value=NEW),patch.object(kit,'eyes_scope',return_value='scope-1'),patch.object(kit,'eyes_auto_valid',return_value=True),patch.object(kit,'eyes_identity',return_value=identity),patch.object(kit,'eyes_ensure_tab',return_value=True),patch.object(kit,'eyes_verify_tab',return_value=True),patch.object(kit,'eyes_portal_capture',side_effect=fake_capture),patch.object(kit,'eyes_image',return_value=b'\xff\xd8ok\xff\xd9'),patch.object(kit,'speak'),patch.object(kit,'return_firefox_focus'):
            kit.eyes_autonomous(test=False)
        self.assertEqual(calls,[(2,None,None),(2,'tok-secret-1','win-ia-ag1')])
        self.assertEqual(kit.AUTO_EYES['portal']['restore_token'],'tok-secret-2')
        msg=self.rows("SELECT message FROM jobs WHERE id LIKE 'eyes-%'")[0][0]
        self.assertIn('restauración oficial verificada',msg); self.assertNotIn('tok-secret',msg)
        # Revocation clears memory token and SQLite leases completely
        kit.eyes_auto_close()
        self.assertEqual(kit.AUTO_EYES,{})
        self.assertEqual(self.rows("SELECT key FROM settings WHERE key IN ('eyes_auto_lease','eyes_auto_meta')"),[])

    def test_michi30_eyes_restore_unverifiable_falls_back_to_selector(self):
        identity=('org.kde.konsole',':1.7','/Sessions/1','/Windows/1')
        lease='lease-456'
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("INSERT OR REPLACE INTO settings VALUES ('eyes_auto_lease',?)",(lease,))
        kit.AUTO_EYES.update(portal={'bus':object(),'session':'/org/freedesktop/portal/desktop/session/t/1','node':10,'stream_id':'win-ia-ag1','restore_token':'tok-bad','identity_guaranteed':True,'source_type':2},identity=identity,scope='scope-1',test=False,target=NEW,lease=lease,deadline=kit.time.monotonic()+600)
        calls=[]
        def fake_capture(source_type=2,retained=None,restore_token=None,expected_stream_id=None):
            calls.append((source_type,restore_token))
            if len(calls)==1: raise kit.OperationError('CAPTURE_PORTAL','closed')
            if restore_token is not None: raise kit.OperationError('RESTORE_UNVERIFIABLE','no stream id')
            retained.update(bus=object(),session='/org/freedesktop/portal/desktop/session/t/3',node=12,stream_id='win-ia-ag1-new',identity_guaranteed=False,source_type=2)
            return b'\x89PNG\r\n\x1a\nfake'
        with patch.object(kit,'delivery_target',return_value=NEW),patch.object(kit,'eyes_scope',return_value='scope-1'),patch.object(kit,'eyes_identity',return_value=identity),patch.object(kit,'eyes_ensure_tab',return_value=True),patch.object(kit,'eyes_verify_tab',return_value=True),patch.object(kit,'eyes_portal_capture',side_effect=fake_capture),patch.object(kit,'eyes_image',return_value=b'\xff\xd8ok\xff\xd9'),patch.object(kit,'timed_dialog',return_value=True) as dialog,patch.object(kit,'eyes_preview',return_value='auto') as preview,patch.object(kit,'speak'),patch.object(kit,'return_firefox_focus'):
            kit.eyes_autonomous(test=False)
        # First retained failed -> tried restore -> unverifiable -> manual selector prompt + eyes_preview required!
        self.assertEqual(calls,[(2,None),(2,'tok-bad'),(2,None)])
        dialog.assert_called_once(); self.assertTrue(dialog.call_args.kwargs['manual'])
        preview.assert_called_once()
        # Expired consent or changed identity refuses restore
        kit.AUTO_EYES['deadline']=kit.time.monotonic()-1
        self.assertFalse(kit.michi30_can_restore_eyes(kit.AUTO_EYES,identity))

    def _make_agent_repo(self, branch, changes):
        repo=self.root/('agent-repo-'+uuid.uuid4().hex[:8]); repo.mkdir()
        subprocess.run(['git','init','--initial-branch=main',str(repo)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        for k,v in [('user.name','Test'),('user.email','ia-ag1@classproject.invalid')]:
            subprocess.run(['git','config',k,v],cwd=repo,check=True)
        for rel,content in {'docs/comunicaciones/publico/avisos.md':'## Vigentes\n### 2026-12-03 · JP · Fase 0\n## Archivados\n','tools/agentes/instancias.conf':'ia-ag1|agy|IA\n','tools/demo.txt':'base\n'}.items():
            p=repo/rel; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(content,encoding='utf-8')
        subprocess.run(['git','add','-A'],cwd=repo,check=True)
        subprocess.run(['git','commit','-m','base'],cwd=repo,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        base=subprocess.run(['git','rev-parse','HEAD'],cwd=repo,check=True,text=True,stdout=subprocess.PIPE).stdout.strip()
        subprocess.run(['git','checkout','-b',branch],cwd=repo,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        for rel,content in changes.items():
            p=repo/rel; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(content,encoding='utf-8')
        subprocess.run(['git','add','-A'],cwd=repo,check=True)
        subprocess.run(['git','commit','-m','agent change'],cwd=repo,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        head=subprocess.run(['git','rev-parse','HEAD'],cwd=repo,check=True,text=True,stdout=subprocess.PIPE).stdout.strip()
        subprocess.run(['git','checkout','main'],cwd=repo,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        return repo,base,head

    def test_michi30_agent_pr_review_and_controlled_merge(self):
        branch='ia-ag1/k-e019-demo'
        repo,base,head=self._make_agent_repo(branch,{'tools/demo.txt':'base\nupdated\n'})
        merged_sha='f'*40
        pr_open={'number':41,'state':'open','merged':False,'draft':False,'mergeable':True,'mergeable_state':'clean','changed_files':1,'head':{'repo':{'full_name':kit.MICHI_REPO},'ref':branch,'sha':head},'base':{'repo':{'full_name':kit.MICHI_REPO},'ref':'main','sha':base}}
        pr_merged=dict(pr_open,state='closed',merged=True,merge_commit_sha=merged_sha)
        writes=[]
        def gh(*args):
            if args[:3]==('api','--method','PUT'):
                writes.append(args); return json.dumps({'merged':True,'sha':merged_sha})
            ep=args[-1]
            if ep.endswith('/git/ref/heads/main'): return json.dumps({'object':{'sha':base}})
            if ep.endswith('/files?per_page=100'): return json.dumps([{'filename':'tools/demo.txt','status':'modified'}])
            if ep.endswith('/check-runs'): return json.dumps({'check_runs':[{'status':'completed','conclusion':'success'}]})
            if ep.endswith('/status'): return json.dumps({'statuses':[]})
            raise AssertionError('unexpected gh: '+str(args))
        real_git=kit.git
        expected_tree=real_git(repo,'merge-tree','--write-tree',base,head).stdout.splitlines()[0].strip()
        def fake_git(cwd,*args,**kw):
            if args[0]=='ls-remote': return types.SimpleNamespace(stdout=head+'\trefs/heads/'+branch+'\n',returncode=0)
            if args[0]=='fetch': return types.SimpleNamespace(stdout='',returncode=0)
            if args[0]=='merge-base' and len(args)>2 and args[2]==merged_sha: return types.SimpleNamespace(returncode=0)
            if args[0]=='show' and len(args)>3 and args[3]==merged_sha: return types.SimpleNamespace(stdout=base+' '+head+'\n',returncode=0)
            if args[0]=='rev-parse' and len(args)>1 and args[1]==merged_sha+'^{tree}': return types.SimpleNamespace(stdout=expected_tree+'\n',returncode=0)
            return real_git(cwd,*args,**kw)
        review_cmd=f'<<<KIT-AGENT-PR-REVIEW 41 {head} {base}>>>'
        self.assertFalse(kit.allowed_request(review_cmd))
        self.assertIsNotNone(host.AGENT_PR_REVIEW_RE.fullmatch(review_cmd))
        with patch.object(kit,'michi_gh',side_effect=gh),patch.object(kit,'michi_pr_view',return_value=pr_open),patch.object(kit,'refresh_agents',return_value=(repo,base)),patch.object(kit,'git',side_effect=fake_git):
            kit.michi30_agent_pr_review(review_cmd,NEW)
        self.assertEqual(writes,[])
        row=self.rows('SELECT agent,branch,head,base,tree_digest,checks_state,state FROM michi30_agent_pr WHERE number=41')[0]
        self.assertEqual(row[:4],('ia-ag1',branch,head,base)); self.assertEqual(row[5:],('passed','reviewed'))
        tree_digest=row[4]
        merge_cmd=f'<<<KIT-AGENT-PR-MERGE 41 {head} {base} {tree_digest}>>>'
        self.assertFalse(kit.allowed_request(merge_cmd))
        with patch.object(kit,'michi_gh',side_effect=gh),patch.object(kit,'michi_pr_view',side_effect=lambda n: pr_merged if writes else pr_open),patch.object(kit,'refresh_agents',side_effect=lambda: (repo,merged_sha if writes else base)),patch.object(kit,'git',side_effect=fake_git),patch.object(kit,'flow_gui_free',return_value=True),patch.object(kit,'timed_dialog',return_value=True) as dialog:
            kit.michi30_agent_pr_merge(merge_cmd,NEW)
            dialog.assert_called_once(); self.assertEqual(dialog.call_args.kwargs['seconds'],15)
        self.assertEqual(len(writes),1)
        self.assertEqual(self.rows('SELECT state,merged FROM michi30_agent_pr WHERE number=41'),[('merged',merged_sha)])

    def test_michi30_agent_pr_rejects_unreviewed_scope_checks_identity_and_uncertain(self):
        branch='ia-ag1/k-e019-neg'
        repo,base,head=self._make_agent_repo(branch,{'docs/01-documento-maestro.md':'forbidden\n'})
        # 1. Unreviewed PR merge is blocked without calling GitHub PUT
        with patch.object(kit,'michi_gh') as gh:
            kit.michi30_agent_pr_merge(f'<<<KIT-AGENT-PR-MERGE 99 {head} {base} {"c"*64}>>>',NEW)
            gh.assert_not_called()
        diag=json.loads(self.rows('SELECT report FROM michi_diagnostics ORDER BY rowid DESC LIMIT 1')[0][0])
        self.assertEqual(diag['reason'],'pr_not_reviewed'); self.assertFalse(diag['write_started'])
        # 2. Docs/out-of-role scope is rejected on review
        pr_doc={'number':99,'state':'open','merged':False,'draft':False,'mergeable':True,'mergeable_state':'clean','changed_files':1,'head':{'repo':{'full_name':kit.MICHI_REPO},'ref':branch,'sha':head},'base':{'repo':{'full_name':kit.MICHI_REPO},'ref':'main','sha':base}}
        def gh_doc(*args):
            ep=args[-1]
            if ep.endswith('/git/ref/heads/main'): return json.dumps({'object':{'sha':base}})
            if ep.endswith('/files?per_page=100'): return json.dumps([{'filename':'docs/01-documento-maestro.md','status':'added'}])
            if ep.endswith('/check-runs'): return json.dumps({'check_runs':[{'status':'completed','conclusion':'success'}]})
            if ep.endswith('/status'): return json.dumps({'statuses':[]})
            raise AssertionError('unexpected')
        real_git=kit.git
        def fake_git(cwd,*args,**kw):
            if args[0]=='ls-remote': return types.SimpleNamespace(stdout=head+'\trefs/heads/'+branch+'\n',returncode=0)
            if args[0]=='fetch': return types.SimpleNamespace(stdout='',returncode=0)
            return real_git(cwd,*args,**kw)
        with patch.object(kit,'michi_gh',side_effect=gh_doc),patch.object(kit,'michi_pr_view',return_value=pr_doc),patch.object(kit,'refresh_agents',return_value=(repo,base)),patch.object(kit,'git',side_effect=fake_git):
            kit.michi30_agent_pr_review(f'<<<KIT-AGENT-PR-REVIEW 99 {head} {base}>>>',NEW)
        diag=json.loads(self.rows('SELECT report FROM michi_diagnostics ORDER BY rowid DESC LIMIT 1')[0][0])
        self.assertEqual(diag['reason'],'role_scope_denied')
        # 3. Failed GitHub checks rejected
        def gh_fail_checks(*args):
            ep=args[-1]
            if ep.endswith('/git/ref/heads/main'): return json.dumps({'object':{'sha':base}})
            if ep.endswith('/check-runs'): return json.dumps({'check_runs':[{'status':'completed','conclusion':'failure'}]})
            if ep.endswith('/status'): return json.dumps({'statuses':[]})
            raise AssertionError('unexpected')
        with patch.object(kit,'michi_gh',side_effect=gh_fail_checks),patch.object(kit,'michi_pr_view',return_value=pr_doc):
            kit.michi30_agent_pr_review(f'<<<KIT-AGENT-PR-REVIEW 99 {head} {base}>>>',NEW)
        diag=json.loads(self.rows('SELECT report FROM michi_diagnostics ORDER BY rowid DESC LIMIT 1')[0][0])
        self.assertEqual(diag['reason'],'checks_failed')
        # 4. Uncertain PUT leaves state='merging' and blocks replay & re-review
        repo2,base2,head2=self._make_agent_repo('ia-ag1/k-e019-unc',{'tools/demo.txt':'v2\n'})
        pr2={'number':42,'state':'open','merged':False,'draft':False,'mergeable':True,'mergeable_state':'clean','changed_files':1,'head':{'repo':{'full_name':kit.MICHI_REPO},'ref':'ia-ag1/k-e019-unc','sha':head2},'base':{'repo':{'full_name':kit.MICHI_REPO},'ref':'main','sha':base2}}
        put_calls=[]
        def gh_unc(*args):
            if args[:3]==('api','--method','PUT'):
                put_calls.append(args); raise kit.MichiGhError(1,b'HTTP 503 transient')
            ep=args[-1]
            if ep.endswith('/git/ref/heads/main'): return json.dumps({'object':{'sha':base2}})
            if ep.endswith('/files?per_page=100'): return json.dumps([{'filename':'tools/demo.txt','status':'modified'}])
            if ep.endswith('/check-runs'): return json.dumps({'check_runs':[]})
            if ep.endswith('/status'): return json.dumps({'statuses':[]})
            raise AssertionError('unexpected')
        def fake_git2(cwd,*args,**kw):
            if args[0]=='ls-remote': return types.SimpleNamespace(stdout=head2+'\trefs/heads/ia-ag1/k-e019-unc\n',returncode=0)
            if args[0]=='fetch': return types.SimpleNamespace(stdout='',returncode=0)
            return real_git(cwd,*args,**kw)
        with patch.object(kit,'michi_gh',side_effect=gh_unc),patch.object(kit,'michi_pr_view',return_value=pr2),patch.object(kit,'refresh_agents',return_value=(repo2,base2)),patch.object(kit,'git',side_effect=fake_git2),patch.object(kit,'flow_gui_free',return_value=True),patch.object(kit,'timed_dialog',return_value=True):
            kit.michi30_agent_pr_review(f'<<<KIT-AGENT-PR-REVIEW 42 {head2} {base2}>>>',NEW)
            tdig=self.rows('SELECT tree_digest FROM michi30_agent_pr WHERE number=42')[0][0]
            # Tampered tree_digest blocked
            kit.michi30_agent_pr_merge(f'<<<KIT-AGENT-PR-MERGE 42 {head2} {base2} {"0"*64}>>>',NEW)
            self.assertEqual(put_calls,[])
            # Real merge triggers one uncertain PUT -> state='merging'
            kit.michi30_agent_pr_merge(f'<<<KIT-AGENT-PR-MERGE 42 {head2} {base2} {tdig}>>>',NEW)
            self.assertEqual(len(put_calls),1)
            self.assertEqual(self.rows('SELECT state FROM michi30_agent_pr WHERE number=42'),[('merging',)])
            # Replay blocked without a second PUT
            kit.michi30_agent_pr_merge(f'<<<KIT-AGENT-PR-MERGE 42 {head2} {base2} {tdig}>>>',NEW)
            self.assertEqual(len(put_calls),1)
            diag=json.loads(self.rows('SELECT report FROM michi_diagnostics ORDER BY rowid DESC LIMIT 1')[0][0])
            self.assertEqual(diag['reason'],'prior_uncertain')

    def test_michi30_supervision_outside_doctor_and_eyes(self):
        sha='e'*64; clock=[1700000000.0]
        with patch.object(kit.time,'time',side_effect=lambda: clock[0]):
            kit.flow_schedule_update(sha,NEW)
            with contextlib.closing(kit.delivery_db()) as d,d:
                d.execute("INSERT INTO jobs (id,target,message,state) VALUES (?,?,?,'submitted')",('update-ready-'+sha,NEW,'ready'))
                self.assertFalse(kit.doctor_active(d))
                self.assertIsNone(d.execute("SELECT value FROM settings WHERE key='eyes_auto_lease'").fetchone())
            # 1. Sustained gui_busy barrier outside Doctor/Eyes -> reported once after threshold, no capture permissions
            with patch.object(kit,'flow_gui_free',return_value=False),patch.object(kit.subprocess,'run') as run:
                kit.flow_tick()
                self.assertEqual(self.rows("SELECT id FROM jobs WHERE id LIKE 'flow-blocked-%'"),[])
                clock[0]+=kit.MICHI30_BLOCK_NOTICE_SECONDS+1
                kit.flow_tick(); kit.flow_tick()
                run.assert_not_called()
            blocked_msgs=self.rows("SELECT message FROM jobs WHERE id LIKE 'flow-blocked-%'")
            self.assertEqual(len(blocked_msgs),1)
            self.assertIn('"reason": "gui_busy"',blocked_msgs[0][0])
            self.assertIn('Sin permisos implícitos de captura',blocked_msgs[0][0])
            # 2. Expiration > 900 s -> reported automatically with recovery_id
            clock[0]+=950
            with patch.object(kit,'flow_gui_free',return_value=True),patch.object(kit.subprocess,'run') as run:
                kit.flow_tick(); run.assert_not_called()
            exp_msgs=self.rows("SELECT message FROM jobs WHERE id LIKE 'flow-expired-%'")
            self.assertEqual(len(exp_msgs),1); self.assertIn('"reason": "flow_expired"',exp_msgs[0][0]); self.assertIn('"recoverable": true',exp_msgs[0][0])
            # 3. Stalled launched flow (> 45 s) -> marked launch_stalled, write_started=None, recoverable=False
            sha2='f'*64
            kit.flow_schedule_update(sha2,NEW)
            with contextlib.closing(kit.delivery_db()) as d,d:
                d.execute("UPDATE flow_launch SET state='launched',created=? WHERE id=?",(clock[0]-kit.MICHI30_STALL_SECONDS-5,'update-'+sha2))
            with patch.object(kit,'flow_gui_free',return_value=True),patch.object(kit.subprocess,'run') as run:
                kit.flow_tick(); run.assert_not_called()
            stalled_msgs=self.rows("SELECT message FROM jobs WHERE id LIKE 'flow-stalled-%'")
            self.assertEqual(len(stalled_msgs),1); self.assertIn('"reason": "launch_stalled"',stalled_msgs[0][0]); self.assertIn('"recoverable": false',stalled_msgs[0][0]); self.assertIn('"write_started": null',stalled_msgs[0][0])

    def test_michi30_concrete_reasons_not_unknown(self):
        # update_idle identifies exact barrier rather than generic unknown
        with contextlib.closing(kit.history()) as d,d:
            d.execute("INSERT INTO publication_intent VALUES ('dig',?,?, 'uncertain')",('a'*40,'b'*40))
        with self.assertRaises(kit.OperationError) as e: kit.update_idle()
        self.assertEqual(kit.michi30_error_reason(e.exception,'package'),'publication_uncertain')
        with contextlib.closing(kit.history()) as d,d:
            d.execute('DELETE FROM publication_intent')
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("INSERT INTO jobs (id,target,message,state) VALUES ('diag-1',?,'msg','claimed')",(NEW,))
        with self.assertRaises(kit.OperationError) as e: kit.update_idle()
        self.assertEqual(kit.michi30_error_reason(e.exception,'package'),'delivery_claimed')
        # update_install graphical failure reports concrete reason (package_missing), not unknown
        with self.assertRaises(kit.OperationError):
            kit.update_install('1'*64,graphical=True)
        diag=json.loads(self.rows('SELECT report FROM michi_diagnostics ORDER BY rowid DESC LIMIT 1')[0][0])
        self.assertEqual(diag['reason'],'package_missing'); self.assertFalse(diag['write_started']); self.assertFalse(diag['tests_started']); self.assertTrue(diag['recoverable'])

    def test_michi30_bounded_wait_diagnostic_receipt_and_updater_interaction(self):
        sha='2'*64
        kit.flow_schedule_update(sha,NEW)
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("INSERT INTO jobs (id,target,message,state) VALUES (?,?,?,'submitted')",('update-ready-'+sha,NEW,'ready'))
            # Diagnostic receipt is currently claimed in Firefox
            d.execute("INSERT INTO jobs (id,target,message,state) VALUES ('michi-diagnostic-abc',?,'diag','claimed')",(NEW,))
        # flow_tick does NOT launch updater while diagnostic receipt is claimed
        with patch.object(kit.subprocess,'run') as run:
            kit.flow_tick(); run.assert_not_called()
        # Once receipt completes, flow_tick launches updater once
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("UPDATE jobs SET state='submitted' WHERE id='michi-diagnostic-abc'")
        with patch.object(kit.subprocess,'run') as run:
            kit.flow_tick(); run.assert_called_once()
        # Now a new diagnostic receipt becomes claimed right as flow_execute starts
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("INSERT INTO jobs (id,target,message,state) VALUES ('michi-diagnostic-def',?,'diag2','claimed')",(NEW,))
        def fake_wait(target,seconds=12,check_fn=None):
            # Simulate delivery completing within bounded wait window
            with contextlib.closing(kit.delivery_db()) as d,d:
                d.execute("UPDATE jobs SET state='submitted' WHERE id='michi-diagnostic-def'")
            return check_fn() if check_fn else None
        with patch.object(kit,'michi30_wait_read_delivery',side_effect=fake_wait) as wait,patch.object(kit,'update_install') as install:
            kit.flow_execute('update-'+sha)
            wait.assert_called_once(); install.assert_called_once_with(sha,graphical=True)

    def test_michi30_explicit_one_shot_recovery_and_no_uncertain_replay(self):
        # Stage a real temporary update package so recovery integrity check passes
        version='0.3.0-pre2.36.'+str(kit.update_version_number(kit.UPDATE_VERSION)+1)
        files={'manifest.json':json.dumps({'version':'0.3.36.'+version.rsplit('.',1)[1]}),'kit-firefox-host.py':'pass\n','content.js':'','background.js':''}
        src=('"""Kit Local '+version+': test"""\nFIREFOX_FILES = '+repr(files)+'\n').encode()
        sha=hashlib.sha256(src).hexdigest()
        contents={'kit-local.py':src,'test_stability.py':b'pass\n','test_update.py':b'pass\n'}
        with patch.object(kit,'update_fetch_package',return_value=contents):
            kit.update_stage(f'<<<KIT-UPDATE {version} {COMMIT} {sha}>>>',NEW)
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("UPDATE jobs SET state='submitted' WHERE id=?",('update-ready-'+sha,))
            d.execute("UPDATE flow_launch SET state='launched' WHERE id=?",('update-'+sha,))
            d.execute("INSERT INTO jobs (id,target,message,state) VALUES ('diag-stuck',?,'msg','claimed')",(NEW,))
        # flow_execute times out waiting on delivery_claimed -> stops before tests/writes and issues one-shot recovery_id
        with patch.object(kit,'michi30_wait_read_delivery',return_value='delivery_claimed'),patch.object(kit,'update_install') as install:
            kit.flow_execute('update-'+sha); install.assert_not_called()
        diag=json.loads(self.rows('SELECT report FROM michi_diagnostics ORDER BY rowid DESC LIMIT 1')[0][0])
        self.assertEqual(diag['reason'],'delivery_claimed'); self.assertFalse(diag['write_started']); self.assertTrue(diag['recoverable'])
        rec_id=diag['recovery_id']
        # Clear stuck delivery and execute explicit one-shot recovery
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("UPDATE jobs SET state='submitted' WHERE id='diag-stuck'")
        cmd=f'<<<KIT-RECOVER-FLOW update-{sha} {rec_id}>>>'
        self.assertFalse(kit.allowed_request(cmd))
        kit.michi30_recover_flow(cmd,NEW)
        self.assertEqual(self.rows('SELECT state FROM flow_launch WHERE id=?',('update-'+sha,)),[('pending',)])
        self.assertEqual(self.rows('SELECT recovered FROM michi30_flow_attempt WHERE id=?',('update-'+sha,)),[(1,)])
        # Second attempt with same recovery_id is rejected (one-shot, no duplicate)
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("UPDATE flow_launch SET state='expired' WHERE id=?",('update-'+sha,))
        with self.assertRaises(kit.KitError) as e: kit.michi30_recover_flow(cmd,NEW)
        self.assertEqual(getattr(e.exception,'michi30_reason',None),'recovery_already_used')
        # Uncertain or post-test attempt is NEVER recoverable
        with contextlib.closing(kit.delivery_db()) as d,d:
            kit.michi30_record_flow_attempt(d,'update-'+'9'*64,NEW,'update','9'*64,'test_run','test_failed',True,False)
            kit.michi30_record_flow_attempt(d,'update-'+'8'*64,NEW,'update','8'*64,'launch','launch_stalled',False,None)
            self.assertEqual(d.execute("SELECT recoverable,recovery_id FROM michi30_flow_attempt WHERE id=?",('update-'+'9'*64,)).fetchone(),(0,None))
            self.assertEqual(d.execute("SELECT recoverable,recovery_id FROM michi30_flow_attempt WHERE id=?",('update-'+'8'*64,)).fetchone(),(0,None))
        with self.assertRaises(kit.KitError) as e:
            kit.michi30_recover_flow(f'<<<KIT-RECOVER-FLOW update-{"9"*64} {"a"*32}>>>',NEW)
        self.assertEqual(getattr(e.exception,'michi30_reason',None),'attempt_not_recoverable')

    def _fake_portal_modules(self, *, fail_open=False, sample_none=False, start_result=None, observed_select=None):
        import os as _os
        class FakeDBusException(Exception): pass
        class FakeRemoteFd:
            def take(self): return _os.dup(0)
        class FakeSessionObj:
            def __init__(self, closed_list, path): self._closed=closed_list; self._path=path
            def Close(self, timeout=3): self._closed.append(self._path)
        class FakeCast:
            def __init__(self, bus): self.bus=bus
            def CreateSession(self, opts, timeout=20):
                p='/org/freedesktop/portal/desktop/request/1_99/'+str(opts['handle_token'])
                self.bus._emit(p, 0, {'session_handle': '/org/freedesktop/portal/desktop/session/1_99/s'+str(len(self.bus.created)+1)})
                self.bus.created.append(p)
                return p
            def SelectSources(self, session, opts, timeout=20):
                if observed_select is not None: observed_select.append(dict(opts))
                p='/org/freedesktop/portal/desktop/request/1_99/'+str(opts['handle_token'])
                self.bus._emit(p, 0, {})
                return p
            def Start(self, session, parent, opts, timeout=20):
                p='/org/freedesktop/portal/desktop/request/1_99/'+str(opts['handle_token'])
                res = start_result() if callable(start_result) else (start_result or {'streams': [(77, {'source_type': 2, 'mapping_id': 'win-ia-ag1'})], 'restore_token': 'tok-live-2'})
                self.bus._emit(p, 0, res)
                return p
            def OpenPipeWireRemote(self, session, opts, timeout=10):
                if fail_open(): raise FakeDBusException('retained pipe closed')
                return FakeRemoteFd()
        class FakeProps:
            def Get(self, iface, prop, timeout=5):
                return 7 if prop=='AvailableSourceTypes' else 6
        class FakeBus:
            def __init__(self, private=True):
                self.handlers={}; self.closed=False; self.closed_sessions=[]; self.created=[]
            def get_unique_name(self): return ':1.99'
            def get_object(self, name, path): return (name, path)
            def add_signal_receiver(self, cb, signal_name=None, dbus_interface=None, bus_name=None, path=None):
                self.handlers[path]=cb
                return types.SimpleNamespace(remove=lambda: self.handlers.pop(path, None))
            def _emit(self, path, code, res):
                cb=self.handlers.get(path)
                if cb: cb(code, res)
            def close(self): self.closed=True
        last_bus=[]
        def make_bus(private=True):
            b=FakeBus(private); last_bus.append(b); return b
        fake_dbus=types.ModuleType('dbus')
        fake_dbus.DBusException=FakeDBusException
        fake_dbus.SessionBus=make_bus
        fake_dbus.String=str; fake_dbus.UInt32=int; fake_dbus.Boolean=bool; fake_dbus.ObjectPath=str
        fake_dbus.Dictionary=lambda d, signature=None: dict(d)
        def fake_iface(obj, iface):
            bus=last_bus[-1]
            if iface=='org.freedesktop.DBus.Properties': return FakeProps()
            if iface=='org.freedesktop.portal.ScreenCast': return FakeCast(bus)
            if iface=='org.freedesktop.portal.Session': return FakeSessionObj(bus.closed_sessions, obj[1])
            return types.SimpleNamespace(Close=lambda timeout=3: None)
        fake_dbus.Interface=fake_iface
        fake_ml=types.ModuleType('dbus.mainloop')
        fake_glib_ml=types.ModuleType('dbus.mainloop.glib'); fake_glib_ml.DBusGMainLoop=lambda set_as_default=True: None
        class FakeLoop:
            def run(self): pass
            def quit(self): pass
        fake_glib=types.SimpleNamespace(
            Error=RuntimeError, MainLoop=FakeLoop,
            timeout_add_seconds=lambda s, fn: 1,
            MainContext=types.SimpleNamespace(default=lambda: types.SimpleNamespace(find_source_by_id=lambda i: None)),
            source_remove=lambda i: None,
        )
        png_bytes=b'\x89PNG\r\n\x1a\nFAKEPNG'
        class FakeSink:
            def emit(self, name, timeout):
                if sample_none(): return None
                return types.SimpleNamespace(get_buffer=lambda: types.SimpleNamespace(get_size=lambda: len(png_bytes), extract_dup=lambda a,b: png_bytes))
        class FakePipeline:
            def get_by_name(self, name):
                return FakeSink() if name=='sink' else types.SimpleNamespace(set_property=lambda k,v: None)
            def set_state(self, st): return 1
        fake_gst=types.SimpleNamespace(
            SECOND=1, State=types.SimpleNamespace(PLAYING=1, NULL=0),
            StateChangeReturn=types.SimpleNamespace(FAILURE=0),
            init=lambda *a: None, parse_launch=lambda *a: FakePipeline(),
        )
        fake_gi=types.ModuleType('gi'); fake_gi.require_version=lambda *a: None
        fake_repo=types.ModuleType('gi.repository'); fake_repo.GLib=fake_glib; fake_repo.Gst=fake_gst
        mods={'dbus':fake_dbus,'dbus.mainloop':fake_ml,'dbus.mainloop.glib':fake_glib_ml,'gi':fake_gi,'gi.repository':fake_repo}
        return mods, make_bus

    def test_michi30_eyes_portal_capture_preserves_restore_token_on_retained_failure(self):
        # Exercises the real eyes_portal_capture() finally block on retained failure -> restore -> fallback.
        fail_flag=[True]; none_flag=[False]; select_opts=[]; start_payload=[{'streams':[(77,{'source_type':2,'mapping_id':'win-ia-ag1'})],'restore_token':'tok-live-2'}]
        mods, make_bus = self._fake_portal_modules(
            fail_open=lambda: fail_flag[0], sample_none=lambda: none_flag[0],
            start_result=lambda: start_payload[0], observed_select=select_opts,
        )
        old_bus=make_bus()
        retained={'bus':old_bus,'session':'/org/freedesktop/portal/desktop/session/1_99/old','node':10,'stream_id':'win-ia-ag1','restore_token':'tok-live-1','portal_version':6,'source_type':2}
        with patch.dict(sys.modules, mods):
            # 1. Retained OpenPipeWireRemote failure clears dead handle but preserves restore_token & stream_id.
            with self.assertRaises(kit.OperationError) as err:
                kit.eyes_portal_capture(source_type=2, retained=retained)
            self.assertEqual(err.exception.code, 'CAPTURE_PORTAL')
            self.assertTrue(old_bus.closed)
            self.assertNotIn('bus', retained); self.assertNotIn('session', retained); self.assertNotIn('node', retained)
            self.assertEqual(retained.get('restore_token'), 'tok-live-1')
            self.assertEqual(retained.get('stream_id'), 'win-ia-ag1')
            # 2. Retained PipeWire sample=None also raises CAPTURE_PORTAL and preserves restore evidence.
            fail_flag[0]=False; none_flag[0]=True
            retained2={'bus':make_bus(),'session':'/org/freedesktop/portal/desktop/session/1_99/old2','node':11,'stream_id':'win-ia-ag1','restore_token':'tok-live-1','portal_version':6,'source_type':2}
            with self.assertRaises(kit.OperationError) as err2:
                kit.eyes_portal_capture(source_type=2, retained=retained2)
            self.assertEqual(err2.exception.code, 'CAPTURE_PORTAL')
            self.assertEqual(retained2.get('restore_token'), 'tok-live-1')
            self.assertEqual(retained2.get('stream_id'), 'win-ia-ag1')
            # 3. Standard ScreenCast portal only exposes mapping_id (identity_guaranteed=False):
            # direct restore call MUST reject RESTORE_UNVERIFIABLE and clear retained completely.
            none_flag[0]=False; fail_flag[0]=False
            bad_retained={}
            with self.assertRaises(kit.OperationError) as err3:
                kit.eyes_portal_capture(source_type=2, retained=bad_retained, restore_token='tok-live-1', expected_stream_id='win-ia-ag1')
            self.assertEqual(err3.exception.code, 'RESTORE_UNVERIFIABLE')
            self.assertEqual(bad_retained, {})
            # 4. End-to-end eyes_autonomous() with standard portal (identity_guaranteed=False) revokes token,
            # does NOT auto-deliver image, requires manual selector + eyes_preview, and never leaks token.
            identity=('org.kde.konsole',':1.7','/Sessions/1','/Windows/1')
            lease='lease-real-restore'
            with contextlib.closing(kit.delivery_db()) as d,d:
                d.execute("INSERT OR REPLACE INTO settings VALUES ('eyes_auto_lease',?)",(lease,))
            calls=[0]
            def fail_only_first():
                calls[0]+=1
                return calls[0]==1
            mods2, make_bus2 = self._fake_portal_modules(fail_open=fail_only_first, sample_none=lambda: False, start_result=lambda: start_payload[0], observed_select=select_opts)
            kit.AUTO_EYES.update(
                portal={'bus':make_bus2(),'session':'/org/freedesktop/portal/desktop/session/1_99/live','node':12,'stream_id':'win-ia-ag1','restore_token':'tok-live-1','portal_version':6,'source_type':2,'identity_guaranteed':False},
                identity=identity, scope='scope-1', test=False, target=NEW, lease=lease, deadline=kit.time.monotonic()+600,
            )
            with patch.dict(sys.modules, mods2), patch.object(kit,'delivery_target',return_value=NEW), patch.object(kit,'eyes_scope',return_value='scope-1'), patch.object(kit,'eyes_identity',return_value=identity), patch.object(kit,'eyes_ensure_tab',return_value=True), patch.object(kit,'eyes_verify_tab',return_value=True), patch.object(kit,'eyes_image',return_value=b'\xff\xd8ok\xff\xd9'), patch.object(kit,'timed_dialog',return_value=True) as dlg, patch.object(kit,'eyes_preview',return_value='auto') as prev, patch.object(kit,'speak'), patch.object(kit,'return_firefox_focus'):
                kit.eyes_autonomous(test=False)
                dlg.assert_called_once(); self.assertTrue(dlg.call_args.kwargs['manual']); prev.assert_called_once()
            # Manual reselection uses persist_mode=1 without restore_token; token never persisted to SQLite or chat.
            self.assertEqual(select_opts[-1].get('persist_mode'), 1)
            self.assertNotIn('restore_token', select_opts[-1])
            settings_dump=str(self.rows('SELECT key,value FROM settings'))
            msg_dump=str(self.rows("SELECT message FROM jobs WHERE id LIKE 'eyes-%'"))
            self.assertNotIn('tok-live-', settings_dump); self.assertNotIn('tok-live-', msg_dump)
            # 5. Changed Konsole identity revokes authorization and refuses restore without opening selector.
            with patch.object(kit,'eyes_identity',return_value=('org.kde.konsole',':1.99','/Sessions/2','/Windows/2')):
                self.assertFalse(kit.michi30_can_restore_eyes(kit.AUTO_EYES, identity))

    def test_michi30_agent_pr_with_post_creation_admin_commits_k_e019_case(self):
        # Reproduces the exact K-E019 / PR #30 case: main advances with administrative commits after PR creation.
        branch='ia-ag1/k-e019-cierre-autonomia-30'
        repo,c0,head=self._make_agent_repo(branch,{'tools/demo.txt':'base\nautonomia-30\n'})
        # Add post-creation administrative commits on main (closing K-E019, session plan, bitácora).
        def commit_main(files_map, deletes, msg):
            for rel in deletes:
                p=repo/rel
                if p.exists(): p.unlink()
            for rel,content in files_map.items():
                p=repo/rel; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(content,encoding='utf-8')
            subprocess.run(['git','add','-A'],cwd=repo,check=True)
            subprocess.run(['git','commit','-m',msg],cwd=repo,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            return subprocess.run(['git','rev-parse','HEAD'],cwd=repo,check=True,text=True,stdout=subprocess.PIPE).stdout.strip()
        commit_main({
            'docs/comunicaciones/privado/encargos/terminados/2026-12/K-E019-cierre-autonomia-30.md':'# K-E019 terminado\n',
            'docs/comunicaciones/privado/tableros/ia-ag1.md':'# Tablero ia-ag1\n',
            'docs/comunicaciones/privado/notas/ia-ag1.md':'# Notas ia-ag1\n',
        }, [], 'encargo: K-E019 terminado')
        main_tip=commit_main({
            'docs/comunicaciones/privado/sesiones/2026-12-04.md':'# Plan 2026-12-04\n',
            'docs/04-bitacora-y-traspaso.md':'# Bitácora\n',
        }, [], 'kit: plan 2026-12-04')
        # Verify main_tip is NOT an ancestor of head (the exact failure mode fixed by K-E020).
        self.assertNotEqual(subprocess.run(['git','merge-base','--is-ancestor',main_tip,head],cwd=repo).returncode, 0)
        self.assertEqual(subprocess.run(['git','merge-base',main_tip,head],cwd=repo,check=True,text=True,stdout=subprocess.PIPE).stdout.strip(), c0)
        current_tip=[main_tip]; merged_sha='e'*40; writes=[]
        def pr_obj():
            if writes:
                return {'number':30,'state':'closed','merged':True,'draft':False,'merge_commit_sha':merged_sha,'mergeable':True,'mergeable_state':'clean','changed_files':1,'head':{'repo':{'full_name':kit.MICHI_REPO},'ref':branch,'sha':head},'base':{'repo':{'full_name':kit.MICHI_REPO},'ref':'main','sha':current_tip[0]}}
            return {'number':30,'state':'open','merged':False,'draft':False,'mergeable':True,'mergeable_state':'clean','changed_files':1,'head':{'repo':{'full_name':kit.MICHI_REPO},'ref':branch,'sha':head},'base':{'repo':{'full_name':kit.MICHI_REPO},'ref':'main','sha':current_tip[0]}}
        def gh(*args):
            if args[:3]==('api','--method','PUT'):
                writes.append(args); return json.dumps({'merged':True,'sha':merged_sha})
            ep=args[-1]
            if ep.endswith('/git/ref/heads/main'): return json.dumps({'object':{'sha':current_tip[0]}})
            if ep.endswith('/files?per_page=100'): return json.dumps([{'filename':'tools/demo.txt','status':'modified'}])
            if ep.endswith('/check-runs'): return json.dumps({'check_runs':[{'status':'completed','conclusion':'success'}]})
            if ep.endswith('/status'): return json.dumps({'statuses':[]})
            raise AssertionError('unexpected gh: '+str(args))
        real_git=kit.git
        def fake_git(cwd,*args,**kw):
            if args[0]=='ls-remote': return types.SimpleNamespace(stdout=head+'\trefs/heads/'+branch+'\n',returncode=0)
            if args[0]=='fetch': return types.SimpleNamespace(stdout='',returncode=0)
            if args[0]=='merge-base' and len(args)>2 and args[2]==merged_sha: return types.SimpleNamespace(returncode=0)
            if args[0]=='show' and len(args)>3 and args[3]==merged_sha: return types.SimpleNamespace(stdout=current_tip[0]+' '+head+'\n',returncode=0)
            if args[0]=='rev-parse' and len(args)>1 and args[1]==merged_sha+'^{tree}':
                et=real_git(repo,'merge-tree','--write-tree',current_tip[0],head).stdout.splitlines()[0].strip()
                return types.SimpleNamespace(stdout=et+'\n',returncode=0)
            return real_git(cwd,*args,**kw)
        with patch.object(kit,'michi_gh',side_effect=gh), patch.object(kit,'michi_pr_view',side_effect=lambda n: pr_obj()), patch.object(kit,'refresh_agents',side_effect=lambda: (repo, merged_sha if writes else current_tip[0])), patch.object(kit,'git',side_effect=fake_git), patch.object(kit,'flow_gui_free',return_value=True), patch.object(kit,'timed_dialog',return_value=True):
            kit.michi30_agent_pr_review(f'<<<KIT-AGENT-PR-REVIEW 30 {head} {main_tip}>>>', NEW)
            row=self.rows('SELECT head,base,merge_base,tree_digest,state FROM michi30_agent_pr WHERE number=30')[0]
            self.assertEqual(row[:3], (head, main_tip, c0)); self.assertEqual(row[4], 'reviewed')
            old_digest=row[3]
            review_msg=self.rows("SELECT message FROM jobs WHERE id LIKE 'agent-pr-review-30-%'")[0][0]
            self.assertIn('Ancestro común (merge-base): '+c0, review_msg)
            self.assertIn('Main actual verificado (base): '+main_tip, review_msg)
            # Another admin commit arrives on main -> old merge signature MUST be rejected, demanding fresh review.
            main_tip2=commit_main({'docs/comunicaciones/privado/encargos/activos/K-E020.md':'# K-E020\n'}, [], 'kit: asignar K-E020')
            current_tip[0]=main_tip2
            kit.michi30_agent_pr_merge(f'<<<KIT-AGENT-PR-MERGE 30 {head} {main_tip} {old_digest}>>>', NEW)
            self.assertEqual(writes, [])
            # Fresh review with main_tip2 updates digest and permits controlled merge.
            kit.michi30_agent_pr_review(f'<<<KIT-AGENT-PR-REVIEW 30 {head} {main_tip2}>>>', NEW)
            new_digest=self.rows('SELECT tree_digest FROM michi30_agent_pr WHERE number=30')[0][0]
            self.assertNotEqual(new_digest, old_digest)
            kit.michi30_agent_pr_merge(f'<<<KIT-AGENT-PR-MERGE 30 {head} {main_tip2} {new_digest}>>>', NEW)
            self.assertEqual(len(writes), 1)
            self.assertEqual(self.rows('SELECT state,merged FROM michi30_agent_pr WHERE number=30'), [('merged', merged_sha)])
        # Neither local main nor agent branch was mutated by Kit Local.
        self.assertEqual(subprocess.run(['git','rev-parse','main'],cwd=repo,check=True,text=True,stdout=subprocess.PIPE).stdout.strip(), main_tip2)
        self.assertEqual(subprocess.run(['git','rev-parse',branch],cwd=repo,check=True,text=True,stdout=subprocess.PIPE).stdout.strip(), head)

    def test_michi30_agent_pr_rejects_relevant_main_changes_and_conflicts(self):
        # 1. Non-admin change in main (code or governance doc) is rejected as main_non_admin_changes.
        for rel,content in (('tools/other.py','print(1)\n'), ('docs/01-documento-maestro.md','# Cambio rector\n'), ('docs/comunicaciones/publico/avisos.md','## Vigentes\nFase 1\n')):
            branch='ia-ag1/k-e020-rel-'+uuid.uuid4().hex[:6]
            repo,c0,head=self._make_agent_repo(branch,{'tools/demo.txt':'updated\n'})
            p=repo/rel; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(content,encoding='utf-8')
            subprocess.run(['git','add','-A'],cwd=repo,check=True)
            subprocess.run(['git','commit','-m','relevant change'],cwd=repo,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            main_tip=subprocess.run(['git','rev-parse','HEAD'],cwd=repo,check=True,text=True,stdout=subprocess.PIPE).stdout.strip()
            pr_o={'number':55,'state':'open','merged':False,'draft':False,'mergeable':True,'mergeable_state':'clean','changed_files':1,'head':{'repo':{'full_name':kit.MICHI_REPO},'ref':branch,'sha':head},'base':{'repo':{'full_name':kit.MICHI_REPO},'ref':'main','sha':main_tip}}
            def gh(*args):
                ep=args[-1]
                if ep.endswith('/git/ref/heads/main'): return json.dumps({'object':{'sha':main_tip}})
                if ep.endswith('/files?per_page=100'): return json.dumps([{'filename':'tools/demo.txt','status':'modified'}])
                if ep.endswith('/check-runs'): return json.dumps({'check_runs':[]})
                if ep.endswith('/status'): return json.dumps({'statuses':[]})
                raise AssertionError('unexpected')
            real_git=kit.git
            def fake_git(cwd,*args,**kw):
                if args[0]=='ls-remote': return types.SimpleNamespace(stdout=head+'\trefs/heads/'+branch+'\n',returncode=0)
                if args[0]=='fetch': return types.SimpleNamespace(stdout='',returncode=0)
                return real_git(cwd,*args,**kw)
            with patch.object(kit,'michi_gh',side_effect=gh), patch.object(kit,'michi_pr_view',return_value=pr_o), patch.object(kit,'refresh_agents',return_value=(repo,main_tip)), patch.object(kit,'git',side_effect=fake_git):
                kit.michi30_agent_pr_review(f'<<<KIT-AGENT-PR-REVIEW 55 {head} {main_tip}>>>', NEW)
            diag=json.loads(self.rows('SELECT report FROM michi_diagnostics ORDER BY rowid DESC LIMIT 1')[0][0])
            expected_reason = 'agent_not_allowed' if rel.endswith('avisos.md') else 'main_non_admin_changes'
            self.assertEqual(diag['reason'], expected_reason)
            with contextlib.closing(kit.delivery_db()) as d,d: kit.michi30_tables(d)
            self.assertEqual(self.rows('SELECT state FROM michi30_agent_pr WHERE number=55'), [])
        # 2. GitHub conflict (mergeable=False) rejected without writing.
        branch='ia-ag1/k-e020-conf'
        repo,c0,head=self._make_agent_repo(branch,{'tools/demo.txt':'agent\n'})
        pr_conf={'number':56,'state':'open','merged':False,'draft':False,'mergeable':False,'mergeable_state':'dirty','changed_files':1,'head':{'repo':{'full_name':kit.MICHI_REPO},'ref':branch,'sha':head},'base':{'repo':{'full_name':kit.MICHI_REPO},'ref':'main','sha':c0}}
        with patch.object(kit,'michi_gh',return_value=json.dumps({'object':{'sha':c0}})), patch.object(kit,'michi_pr_view',return_value=pr_conf):
            kit.michi30_agent_pr_review(f'<<<KIT-AGENT-PR-REVIEW 56 {head} {c0}>>>', NEW)
        diag=json.loads(self.rows('SELECT report FROM michi_diagnostics ORDER BY rowid DESC LIMIT 1')[0][0])
        self.assertEqual(diag['reason'], 'not_mergeable')

    def test_michi30_watchdog_autonomous_modes_no_capture_and_lifecycle(self):
        import base64, shutil
        clock=[1700000000.0]
        def call_host(op,**kw):
            with contextlib.closing(host.db_open()) as d,d: return host.handle(d,dict(op=op,**kw))
        def run_native(cmd):
            ident='op-'+str(uuid.uuid4())
            self.assertTrue(call_host('submitBlock',url=NEW,id=ident,payload=cmd)['ok'])
            with contextlib.closing(kit.history()) as db: kit.process_outgoing(db)
            self.assertEqual(self.rows('SELECT state FROM outgoing WHERE id=?',(ident,)),[('processed',)])
        # 1. Clipboard rejected; native grammar strictly validated.
        for cmd in ('<<<KIT-WATCHDOG-START desarrollo 30>>>','<<<KIT-WATCHDOG-START trabajo 60>>>','<<<KIT-WATCHDOG-STOP>>>'):
            self.assertFalse(kit.allowed_request(cmd))
        with self.assertRaises(ValueError): call_host('submitBlock',url=NEW,id='op-'+str(uuid.uuid4()),payload='<<<KIT-WATCHDOG-START desarrollo 15>>>')
        with patch.object(kit.time,'time',side_effect=lambda: clock[0]), patch.object(host.time,'time',side_effect=lambda: clock[0]), patch.object(kit,'flow_gui_free',return_value=True):
            # 2. Work mode rejected without active Doctor session.
            run_native('<<<KIT-WATCHDOG-START trabajo 30>>>')
            self.assertFalse(kit.michi27_watchdog_status(NEW)['active'])
            self.assertIn('"reason": "doctor_required"', self.rows("SELECT message FROM jobs WHERE id LIKE 'watchdog-status-%' ORDER BY rowid DESC LIMIT 1")[0][0])
            # 3. Development mode activated by Kit without Doctor or Eyes active, metadata-only (capture_allowed=False).
            run_native('<<<KIT-WATCHDOG-START desarrollo 30>>>')
            st=kit.michi27_watchdog_status(NEW)
            self.assertTrue(st['active']); self.assertEqual(st['mode'],'development'); self.assertEqual(st['source'],'kit'); self.assertFalse(st['capture_allowed']); self.assertEqual(st['seconds'],30)
            peek=call_host('peek')
            self.assertEqual(peek['watchdogSource'],'kit'); self.assertFalse(peek['watchdogCaptureAllowed']); self.assertEqual(peek['watchdogMode'],'development')
            # Even if browser attempts to submit a JPEG under Kit Watchdog, host strips image (no capture permission).
            with contextlib.closing(kit.delivery_db()) as d,d:
                d.execute("INSERT OR REPLACE INTO settings VALUES ('watchdog_board',?)",(json.dumps({'target':NEW,'boot':host.boot_id(),'at':clock[0],'idle':True}),))
                d.execute("UPDATE jobs SET state='submitted' WHERE state='pending'")
            lease=peek['watchdogLease']
            self.assertEqual(call_host('watchdogObserve',url=NEW,lease=lease,turn='turn-wd-kit-123456',reason='no_activity')['action'],'wait')
            clock[0]+=31
            with contextlib.closing(kit.delivery_db()) as d,d:
                d.execute("INSERT OR REPLACE INTO settings VALUES ('watchdog_board',?)",(json.dumps({'target':NEW,'boot':host.boot_id(),'at':clock[0],'idle':True}),))
            self.assertTrue(call_host('watchdogEmit',url=NEW,lease=lease,turn='turn-wd-kit-123456',reason='no_activity',image=base64.b64encode(b'\xff\xd8img\xff\xd9').decode())['emitted'])
            self.assertEqual(self.rows('SELECT id FROM images'),[])
            wd_job=self.rows("SELECT id,message FROM jobs WHERE id LIKE 'watchdog-%' AND id NOT LIKE 'watchdog-status-%'")[0]
            self.assertIn('sin permiso de captura visual', wd_job[1])
            # Renewal while active is rejected.
            run_native('<<<KIT-WATCHDOG-START desarrollo 60>>>')
            self.assertIn('"reason": "already_active"', self.rows("SELECT message FROM jobs WHERE id LIKE 'watchdog-status-%' ORDER BY rowid DESC LIMIT 1")[0][0])
            # 4. Explicit KIT-WATCHDOG-STOP deactivates and reports reason=kit_stop.
            run_native('<<<KIT-WATCHDOG-STOP>>>')
            self.assertFalse(kit.michi27_watchdog_status(NEW)['active'])
            self.assertIn('"reason": "kit_stop"', self.rows("SELECT message FROM jobs WHERE id LIKE 'watchdog-status-%' ORDER BY rowid DESC LIMIT 1")[0][0])
            # 5. Local cancel via Firefox menu reports reason=local_cancel once via watchdog_tick.
            run_native('<<<KIT-WATCHDOG-START desarrollo 30>>>')
            self.assertTrue(call_host('watchdogStop',url=NEW)['ok'])
            self.assertTrue(kit.michi30_watchdog_tick()); self.assertFalse(kit.michi30_watchdog_tick())
            self.assertIn('"reason": "local_cancel"', self.rows("SELECT message FROM jobs WHERE id LIKE 'watchdog-status-%' ORDER BY rowid DESC LIMIT 1")[0][0])
            # 6. Expiry (> 3600 s) revokes and reports reason=expired once.
            run_native('<<<KIT-WATCHDOG-START desarrollo 30>>>')
            clock[0]+=3605
            self.assertTrue(kit.michi30_watchdog_tick()); self.assertFalse(kit.michi30_watchdog_tick())
            self.assertIn('"reason": "expired"', self.rows("SELECT message FROM jobs WHERE id LIKE 'watchdog-status-%' ORDER BY rowid DESC LIMIT 1")[0][0])
            # 7. Work mode requires Doctor, rejects development during Doctor, revokes on doctor_session_end -> session_ended.
            kit.doctor_session_begin('docs/comunicaciones/privado/sesiones/2026-12-04.md')
            run_native('<<<KIT-WATCHDOG-START desarrollo 30>>>')
            self.assertIn('"reason": "doctor_active"', self.rows("SELECT message FROM jobs WHERE id LIKE 'watchdog-status-%' ORDER BY rowid DESC LIMIT 1")[0][0])
            run_native('<<<KIT-WATCHDOG-START trabajo 60>>>')
            st_w=kit.michi27_watchdog_status(NEW)
            self.assertTrue(st_w['active']); self.assertEqual(st_w['mode'],'work'); self.assertFalse(st_w['capture_allowed'])
            kit.doctor_session_end()
            self.assertFalse(kit.michi27_watchdog_status(NEW)['active'])
            self.assertTrue(kit.michi30_watchdog_tick()); self.assertFalse(kit.michi30_watchdog_tick())
            self.assertIn('"reason": "session_ended"', self.rows("SELECT message FROM jobs WHERE id LIKE 'watchdog-status-%' ORDER BY rowid DESC LIMIT 1")[0][0])
        # 8. Browser helpers in content.js & background.js: syntax + Kit metadata-only adoption without restoring local_menu capture.
        if shutil.which('node'):
            js_bg=kit.FIREFOX_FILES['background.js']
            part=js_bg[js_bg.index('// .27: show authoritative'):js_bg.index('async function badge(')]
            script=(
                "const assert=require('node:assert/strict');\nlet michi26Session=null;\nconst native=async()=>({ok:true});\n"
                + part +
                "\n// Local menu session lost after reload is NEVER restored.\n"
                "michi27Sync({ok:true,target:'chat',watchdogLease:'l1',watchdogSource:'local_menu',watchdogCaptureAllowed:true});\n"
                "assert.equal(michi26Session,null);\n"
                "// Kit metadata-only session IS adopted with captureAllowed=false.\n"
                "michi27Sync({ok:true,target:'chat',watchdogLease:'l2',watchdogSource:'kit',watchdogCaptureAllowed:false,watchdogMode:'development'});\n"
                "assert.equal(michi26Session.source,'kit'); assert.equal(michi26Session.captureAllowed,false);\n"
                "assert.equal(michi27Badge('RDY','ok').text,'WD');\n"
                "// Revocation clears adopted session.\n"
                "assert.equal(michi27Sync({ok:true,target:'chat',watchdogLease:null}),true);\n"
                "assert.equal(michi26Session,null); assert.equal(michi27Badge('RDY','ok').text,'RDY');\n"
            )
            subprocess.run(['node','-e',script],check=True,timeout=15)
            js_ct=kit.FIREFOX_FILES['content.js']
            snip=js_ct[js_ct.index('const autoTests ='):js_ct.index('function lastUser()')]
            subprocess.run(['node','-e',"const assert=require('node:assert/strict');\n"+snip+
                "\nassert.equal(isAutoBlock('<<<KIT-WATCHDOG-START desarrollo 30>>>'),true);"
                "assert.equal(isAutoBlock('<<<KIT-WATCHDOG-START trabajo 60>>>'),true);"
                "assert.equal(isAutoBlock('<<<KIT-WATCHDOG-STOP>>>'),true);"
                "assert.equal(isAutoBlock('<<<KIT-WATCHDOG-START trabajo 45>>>'),false);"],check=True,timeout=15)

    def test_michi30_queue_supervise_dispatch_blocked_and_uncertain_recovery(self):
        clock=[1700000000.0]
        def call_host(op,**kw):
            with contextlib.closing(host.db_open()) as d,d: return host.handle(d,dict(op=op,**kw))
        with patch.object(kit.time,'time',side_effect=lambda: clock[0]), patch.object(host.time,'time',side_effect=lambda: clock[0]):
            # Case 1: Blocked dispatch delivery halts start/finish notices while Doctor & Eyes are inactive.
            with contextlib.closing(kit.delivery_db()) as d,d:
                self.assertFalse(kit.doctor_active(d))
                d.execute("INSERT INTO jobs (id,target,message,state,note) VALUES ('dispatch-K-E019',?,'aviso dispatch','blocked','Sin foco')",(NEW,))
                d.execute("INSERT INTO jobs (id,target,message,state) VALUES ('started-1111',?,'inicio K-E019','pending')",(NEW,))
                d.execute("INSERT INTO jobs (id,target,message,state) VALUES ('2222222222222222222222222222222222222222',?,'fin K-E019','pending')",(NEW,))
                d.execute("INSERT INTO jobs (id,target,message,state) VALUES ('other-chat-job',?,'ajeno','uncertain')",(OLD,))
            # Ordinary queue is paused; start/finish notices cannot be delivered.
            p0=call_host('peek')
            self.assertTrue(p0['paused']); self.assertIsNone(p0['id'])
            # Independent supervision detects block after delay without visual permissions or resending to agents.
            with patch.object(kit,'dispatch_pending') as dp:
                self.assertIsNone(kit.michi30_queue_supervise())
                clock[0]+=kit.MICHI30_QUEUE_BLOCK_DELAY+1
                rid=kit.michi30_queue_supervise()
                self.assertIsNotNone(rid); self.assertTrue(rid.startswith('queue-report-'))
                # Repeated ticks do NOT duplicate reports while pending or active.
                self.assertIsNone(kit.michi30_queue_supervise())
                dp.assert_not_called()
            # Report is delivered via independent queueLane while paused; dispatch-K-E019 stays blocked (not auto-submitted!).
            p1=call_host('peek')
            self.assertTrue(p1['paused']); self.assertTrue(p1['queueLane']); self.assertEqual(p1['id'],rid)
            claim=call_host('claim',url=NEW,id=rid)
            self.assertIn('dispatch-K-E019 | blocked | texto', claim['message'])
            self.assertIn('Otros chats: 1 entregas abiertas', claim['message'])
            self.assertNotIn(OLD, claim['message']); self.assertNotIn('ajeno', claim['message'])
            self.assertTrue(call_host('finish',id=rid,state='submitted',note='ok')['ok'])
            self.assertEqual(self.rows("SELECT state FROM jobs WHERE id='dispatch-K-E019'"),[('blocked',)])
            # Kit sends valid resolution while queue is paused -> unblocks queue and preserves pending start/finish!
            res_cmd=f'<<<KIT-DELIVERY-RESOLVE {rid} dispatch-K-E019 cancelled>>>'
            op_id='op-'+str(uuid.uuid4())
            self.assertTrue(call_host('submitBlock',url=NEW,id=op_id,payload=res_cmd)['ok'])
            with contextlib.closing(kit.history()) as hdb: kit.process_outgoing(hdb)
            p2=call_host('peek')
            self.assertFalse(p2['paused'])
            # Pending start and finish notices are preserved and deliverable; other chat untouched.
            pending_ids=[r[0] for r in self.rows("SELECT id FROM jobs WHERE target=? AND state='pending' ORDER BY rowid",(NEW,))]
            self.assertIn('started-1111', pending_ids)
            self.assertIn('2222222222222222222222222222222222222222', pending_ids)
            self.assertEqual(self.rows("SELECT state FROM jobs WHERE id='other-chat-job'"),[('uncertain',)])
            # Case 2: Text delivery received in ChatGPT that remained uncertain -> auto-report + submitted resolution.
            with contextlib.closing(kit.delivery_db()) as d,d:
                d.execute("UPDATE jobs SET state='submitted' WHERE target=?",(NEW,))
                d.execute("INSERT INTO jobs (id,target,message,state,note) VALUES ('read-abc123',?,'texto recibido','uncertain','Se pulsó Enviar')",(NEW,))
                d.execute("INSERT INTO jobs (id,target,message,state) VALUES ('started-3333',?,'siguiente aviso','pending')",(NEW,))
            self.assertIsNone(kit.michi30_queue_supervise())
            clock[0]+=kit.MICHI30_QUEUE_MIN_INTERVAL+kit.MICHI30_QUEUE_BLOCK_DELAY+1
            rid2=kit.michi30_queue_supervise()
            self.assertIsNotNone(rid2)
            self.assertTrue(call_host('claim',url=NEW,id=rid2)['ok'])
            self.assertTrue(call_host('finish',id=rid2,state='submitted',note='ok')['ok'])
            # Must still be uncertain until Kit explicitly resolves it.
            self.assertEqual(self.rows("SELECT state FROM jobs WHERE id='read-abc123'"),[('uncertain',)])
            op2='op-'+str(uuid.uuid4())
            self.assertTrue(call_host('submitBlock',url=NEW,id=op2,payload=f'<<<KIT-DELIVERY-RESOLVE {rid2} read-abc123 submitted>>>')['ok'])
            with contextlib.closing(kit.history()) as hdb: kit.process_outgoing(hdb)
            self.assertEqual(self.rows("SELECT state FROM jobs WHERE id='read-abc123'"),[('submitted',)])
            self.assertFalse(call_host('peek')['paused'])
            self.assertEqual(call_host('peek')['id'],'started-3333')

    def test_michi30_queue_supervise_inactivity_dns_outage_recovery_and_expiry(self):
        clock=[1700000000.0]
        def call_host(op,**kw):
            with contextlib.closing(host.db_open()) as d,d: return host.handle(d,dict(op=op,**kw))
        with patch.object(kit.time,'time',side_effect=lambda: clock[0]), patch.object(host.time,'time',side_effect=lambda: clock[0]):
            with contextlib.closing(kit.delivery_db()) as d,d:
                d.execute("INSERT INTO jobs (id,target,message,state) VALUES ('dispatch-K-E020',?,'dispatch','blocked')",(NEW,))
                d.execute("INSERT INTO jobs (id,target,message,state) VALUES ('started-dns1',?,'inicio','pending')",(NEW,))
            # 1. Simulate sustained DNS outage during poll_cycle; independent queue supervision still works offline.
            with contextlib.closing(kit.history()) as hdb:
                dns_err=kit.KitError('DNS: resolución de nombre fallida.')
                with patch.object(kit,'poll_completions',side_effect=dns_err):
                    kit.poll_cycle(hdb); kit.poll_cycle(hdb)
                self.assertIsNone(kit.michi30_queue_supervise(hdb))
                clock[0]+=kit.MICHI30_QUEUE_BLOCK_DELAY+1
                rid1=kit.michi30_queue_supervise(hdb)
                self.assertIsNotNone(rid1)
                msg1=self.rows('SELECT message FROM jobs WHERE id=?',(rid1,))[0][0]
                self.assertIn('interrupción activa', msg1)
                # Claim & finish first report.
                self.assertTrue(call_host('claim',url=NEW,id=rid1)['ok'])
                self.assertTrue(call_host('finish',id=rid1,state='submitted',note='ok')['ok'])
                # 2. Simulate connection recovery in poll_cycle.
                with patch.object(kit,'poll_completions',return_value=None):
                    kit.poll_cycle(hdb)
                # Still within 15-min validity of rid1 -> NO duplicate report.
                clock[0]+=300
                self.assertIsNone(kit.michi30_queue_supervise(hdb))
                # 3. Prolonged inactivity > 15 min: rid1 expires; stale resolution rejected, fresh report issued once.
                clock[0]+=650
                kit.queue_resolve(f'<<<KIT-DELIVERY-RESOLVE {rid1} dispatch-K-E020 cancelled>>>', NEW)
                self.assertEqual(self.rows("SELECT state FROM jobs WHERE id='dispatch-K-E020'"),[('blocked',)])
                # Deliver the rejection receipt in queueLane first (FIFO order).
                rej=call_host('peek')
                self.assertTrue(rej['paused']); self.assertTrue(rej['queueLane']); self.assertTrue(rej['id'].startswith('queue-resolution-'))
                self.assertTrue(call_host('claim',url=NEW,id=rej['id'])['ok'])
                self.assertTrue(call_host('finish',id=rej['id'],state='submitted',note='ok')['ok'])
                rid2=kit.michi30_queue_supervise(hdb)
                self.assertIsNotNone(rid2); self.assertNotEqual(rid2, rid1)
                msg2=self.rows('SELECT message FROM jobs WHERE id=?',(rid2,))[0][0]
                self.assertIn('conexión recuperada', msg2)
                self.assertTrue(call_host('claim',url=NEW,id=rid2)['ok'])
                self.assertTrue(call_host('finish',id=rid2,state='submitted',note='ok')['ok'])
                # 4. Anti-storm cap during multi-hour inactivity: never exceeds MICHI30_QUEUE_MAX_AUTO_REPORTS.
                emitted=[rid1, rid2]
                for _ in range(5):
                    clock[0]+=kit.MICHI30_QUEUE_REPORT_COOLDOWN+10
                    r=kit.michi30_queue_supervise(hdb)
                    if r:
                        emitted.append(r)
                        self.assertTrue(call_host('claim',url=NEW,id=r)['ok'])
                        self.assertTrue(call_host('finish',id=r,state='submitted',note='ok')['ok'])
                self.assertEqual(len(emitted), kit.MICHI30_QUEUE_MAX_AUTO_REPORTS)
                # 5. Valid resolution with latest unexpired report resolves block and preserves poll-recovered & started.
                latest_rid=emitted[-1]
                # Reset clock inside latest_rid's 15-min window (subtract last loop advances past cap)
                with contextlib.closing(kit.delivery_db()) as d:
                    exp=d.execute('SELECT expires FROM queue_snapshot WHERE report=?',(latest_rid,)).fetchone()[0]
                clock[0]=exp-60
                kit.queue_resolve(f'<<<KIT-DELIVERY-RESOLVE {latest_rid} dispatch-K-E020 cancelled>>>', NEW)
                self.assertEqual(self.rows("SELECT state FROM jobs WHERE id='dispatch-K-E020'"),[('cancelled',)])
                self.assertFalse(call_host('peek')['paused'])
                # 6. A blocked queue-report itself NEVER triggers a self-referential report loop.
                with contextlib.closing(kit.delivery_db()) as d,d:
                    d.execute("UPDATE jobs SET state='submitted' WHERE target=?",(NEW,))
                    d.execute("INSERT INTO jobs (id,target,message,state) VALUES ('queue-report-00000000000000000000000000000000',?,'old','blocked')",(NEW,))
                clock[0]+=100
                self.assertIsNone(kit.michi30_queue_supervise(hdb))
                clock[0]+=kit.MICHI30_QUEUE_BLOCK_DELAY+10
                self.assertIsNone(kit.michi30_queue_supervise(hdb))

    def test_michi30_k_e021_real_pr30_reported_base_vs_main_and_merge_tree(self):
        # Reproduces the exact real GitHub API response observed by Kit for PR #30:
        # base.sha (61a600ee...) != main actual (bd45e784...), while merge-base == base.sha.
        branch='ia-ag1/k-e019-cierre-autonomia-30'
        repo,c0,head=self._make_agent_repo(branch,{'tools/demo.txt':'base\nautonomia-30-k-e021\n'})
        # Create an earlier commit before c0 to test rejecting stale base.sha older than merge-base,
        # and an unrelated orphan commit to test rejecting base.sha outside main history.
        subprocess.run(['git','checkout','--orphan','unrelated-tmp'],cwd=repo,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        (repo/'orphan.txt').write_text('alien\n',encoding='utf-8')
        subprocess.run(['git','add','-A'],cwd=repo,check=True)
        subprocess.run(['git','commit','-m','alien'],cwd=repo,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        alien_sha=subprocess.run(['git','rev-parse','HEAD'],cwd=repo,check=True,text=True,stdout=subprocess.PIPE).stdout.strip()
        subprocess.run(['git','checkout','main'],cwd=repo,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        # Advance main with administrative commits (closing K-E019 and K-E020) while GitHub PR base.sha stays at c0.
        for rel,content,msg in [
            ('docs/comunicaciones/privado/encargos/terminados/2026-12/K-E019.md','# K-E019\n','encargo: K-E019 terminado'),
            ('docs/comunicaciones/privado/encargos/terminados/2026-12/K-E020.md','# K-E020\n','encargo: K-E020 terminado'),
            ('docs/comunicaciones/privado/tableros/ia-ag1.md','# Tablero libre\n','encargo: tablero actualizado'),
        ]:
            p=repo/rel; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(content,encoding='utf-8')
            subprocess.run(['git','add','-A'],cwd=repo,check=True)
            subprocess.run(['git','commit','-m',msg],cwd=repo,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        main_tip=subprocess.run(['git','rev-parse','HEAD'],cwd=repo,check=True,text=True,stdout=subprocess.PIPE).stdout.strip()
        # GitHub API real response: base.sha stays at c0 (like 61a600ee0686b45ab0cc43ef9ab09d068a02bf72),
        # head.sha is head (like bc29d2322070f83d22a31f2d429d8209476dca5f),
        # refs/heads/main is main_tip (like bd45e7845bdba390ee4ad2b4249c3c8587233f02).
        reported_base=[c0]
        def pr_open():
            return {'number':30,'state':'open','merged':False,'draft':False,'mergeable':True,'mergeable_state':'clean','changed_files':1,'head':{'repo':{'full_name':kit.MICHI_REPO},'ref':branch,'sha':head},'base':{'repo':{'full_name':kit.MICHI_REPO},'ref':'main','sha':reported_base[0]}}
        # Strict Michi Build validator MUST still reject base.sha != main_tip.
        with self.assertRaises(kit.KitError):
            kit.michi_pr_validate(pr_open(), branch, head, main_tip)
        real_git=kit.git
        expected_tree=real_git(repo,'merge-tree','--write-tree',main_tip,head).stdout.splitlines()[0].strip()
        # Create a real Git merge commit with exact parents [main_tip, head] and expected_tree.
        real_merged=subprocess.run(['git','commit-tree',expected_tree,'-p',main_tip,'-p',head,'-m','Merge PR #30'],cwd=repo,check=True,text=True,stdout=subprocess.PIPE).stdout.strip()
        # Also create a tampered merge commit whose tree differs from expected_tree (to test tree_mismatch).
        wrong_tree=real_git(repo,'rev-parse',main_tip+'^{tree}').stdout.strip()
        bad_merged=subprocess.run(['git','commit-tree',wrong_tree,'-p',main_tip,'-p',head,'-m','Tampered merge'],cwd=repo,check=True,text=True,stdout=subprocess.PIPE).stdout.strip()
        merge_result=[real_merged]; writes=[]
        def gh(*args):
            if args[:3]==('api','--method','PUT'):
                writes.append(args); return json.dumps({'merged':True,'sha':merge_result[0]})
            ep=args[-1]
            if ep.endswith('/git/ref/heads/main'): return json.dumps({'object':{'sha':main_tip}})
            if ep.endswith('/files?per_page=100'): return json.dumps([{'filename':'tools/demo.txt','status':'modified'}])
            if ep.endswith('/check-runs'): return json.dumps({'check_runs':[{'status':'completed','conclusion':'success'}]})
            if ep.endswith('/status'): return json.dumps({'statuses':[]})
            raise AssertionError('unexpected gh: '+str(args))
        def fake_git(cwd,*args,**kw):
            if args[0]=='ls-remote': return types.SimpleNamespace(stdout=head+'\trefs/heads/'+branch+'\n',returncode=0)
            if args[0]=='fetch': return types.SimpleNamespace(stdout='',returncode=0)
            return real_git(cwd,*args,**kw)
        # 1. Alien base.sha outside main history MUST be rejected as base_outside_history.
        reported_base[0]=alien_sha
        with patch.object(kit,'michi_gh',side_effect=gh), patch.object(kit,'michi_pr_view',side_effect=lambda n: pr_open()), patch.object(kit,'refresh_agents',return_value=(repo,main_tip)), patch.object(kit,'git',side_effect=fake_git):
            kit.michi30_agent_pr_review(f'<<<KIT-AGENT-PR-REVIEW 30 {head} {main_tip}>>>', NEW)
        diag=json.loads(self.rows('SELECT report FROM michi_diagnostics ORDER BY rowid DESC LIMIT 1')[0][0])
        self.assertEqual(diag['reason'],'base_outside_history')
        # 2. Real GitHub response (reported_base == c0 != main_tip) succeeds and separates all three SHAs.
        reported_base[0]=c0
        with patch.object(kit,'michi_gh',side_effect=gh), patch.object(kit,'michi_pr_view',side_effect=lambda n: dict(pr_open(),state='closed',merged=True,merge_commit_sha=merge_result[0]) if writes else pr_open()), patch.object(kit,'refresh_agents',side_effect=lambda: (repo, merge_result[0] if writes else main_tip)), patch.object(kit,'git',side_effect=fake_git), patch.object(kit,'flow_gui_free',return_value=True), patch.object(kit,'timed_dialog',return_value=True):
            kit.michi30_agent_pr_review(f'<<<KIT-AGENT-PR-REVIEW 30 {head} {main_tip}>>>', NEW)
            row=self.rows('SELECT head,base,merge_base,reported_base,expected_tree,tree_digest,state FROM michi30_agent_pr WHERE number=30')[0]
            self.assertEqual(row[:5], (head, main_tip, c0, c0, expected_tree))
            self.assertEqual(row[6], 'reviewed')
            tdig=row[5]
            msg=self.rows("SELECT message FROM jobs WHERE id LIKE 'agent-pr-review-30-%' ORDER BY rowid DESC LIMIT 1")[0][0]
            self.assertIn('Main actual verificado (base): '+main_tip, msg)
            self.assertIn('Base informada por GitHub (base.sha): '+c0, msg)
            self.assertIn('Ancestro común (merge-base): '+c0, msg)
            # 3. Real merge commit passes both parents [main_tip, head] and resulting tree check!
            kit.michi30_agent_pr_merge(f'<<<KIT-AGENT-PR-MERGE 30 {head} {main_tip} {tdig}>>>', NEW)
            self.assertEqual(len(writes), 1)
            self.assertEqual(self.rows('SELECT state,merged FROM michi30_agent_pr WHERE number=30'), [('merged', real_merged)])
            # 4. Tampered resulting tree is caught as tree_mismatch, stays 'merging' and blocks replay.
            with contextlib.closing(kit.delivery_db()) as d,d:
                d.execute("UPDATE michi30_agent_pr SET state='reviewed',merged='' WHERE number=30")
            writes.clear(); merge_result[0]=bad_merged
            kit.michi30_agent_pr_merge(f'<<<KIT-AGENT-PR-MERGE 30 {head} {main_tip} {tdig}>>>', NEW)
            self.assertEqual(len(writes), 1)
            self.assertEqual(self.rows('SELECT state FROM michi30_agent_pr WHERE number=30'), [('merging',)])
            diag=json.loads(self.rows('SELECT report FROM michi_diagnostics ORDER BY rowid DESC LIMIT 1')[0][0])
            self.assertEqual(diag['reason'],'tree_mismatch')
            # Replay blocked as prior_uncertain without a second PUT.
            kit.michi30_agent_pr_merge(f'<<<KIT-AGENT-PR-MERGE 30 {head} {main_tip} {tdig}>>>', NEW)
            self.assertEqual(len(writes), 1)

    def test_michi30_k_e021_eyes_collision_revocation_and_no_dialog_deadlock(self):
        import fcntl
        identity=('org.kde.konsole',':1.7','/Sessions/1','/Windows/1')
        # 1. Collision of mapping_id='0' across two distinct portal sessions MUST NOT be accepted as verifiable identity.
        _,meta_s1=kit.michi30_window_stream([(101,{'source_type':2,'mapping_id':'0'})],2)
        _,meta_s2_other_window=kit.michi30_window_stream([(202,{'source_type':2,'mapping_id':'0'})],2)
        self.assertEqual(meta_s1['stream_id'], meta_s2_other_window['stream_id'])
        with self.assertRaises(kit.OperationError) as e:
            kit.michi30_verify_restored_stream(meta_s2_other_window, meta_s1['stream_id'])
        self.assertEqual(e.exception.code,'RESTORE_UNVERIFIABLE')
        # 2. Authorized reuse of the SAME live session & PipeWire node continues to work without selector/preview.
        lease='lease-same-session'
        bus_live=object()
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("INSERT OR REPLACE INTO settings VALUES ('eyes_auto_lease',?)",(lease,))
        kit.AUTO_EYES.update(
            portal={'bus':bus_live,'session':'/org/freedesktop/portal/desktop/session/t/1','node':101,'stream_id':'0','restore_token':'tok-s1','source_type':2,'identity_guaranteed':False},
            identity=identity,scope='scope-1',test=False,target=NEW,lease=lease,deadline=kit.time.monotonic()+600,
        )
        with patch.object(kit,'delivery_target',return_value=NEW), patch.object(kit,'eyes_scope',return_value='scope-1'), patch.object(kit,'eyes_identity',return_value=identity), patch.object(kit,'eyes_ensure_tab',return_value=True), patch.object(kit,'eyes_verify_tab',return_value=True), patch.object(kit,'eyes_portal_capture',return_value=b'\x89PNG\r\n\x1a\n'), patch.object(kit,'eyes_image',return_value=b'\xff\xd8ok\xff\xd9'), patch.object(kit,'timed_dialog') as dlg, patch.object(kit,'eyes_preview') as prev, patch.object(kit,'speak'), patch.object(kit,'return_firefox_focus'):
            kit.eyes_autonomous(test=False)
            dlg.assert_not_called(); prev.assert_not_called()
        reused_msg=self.rows("SELECT message FROM jobs WHERE id LIKE 'eyes-%' ORDER BY rowid DESC LIMIT 1")[0][0]
        self.assertIn('misma sesión y nodo PipeWire reutilizados', reused_msg)
        # 3. Expiry or revocation during recovery prevents selector fallback and image delivery.
        kit.AUTO_EYES['deadline']=kit.time.monotonic()+600
        def fail_and_revoke(source_type=2,retained=None,restore_token=None,expected_stream_id=None):
            with contextlib.closing(kit.delivery_db()) as d,d:
                d.execute("DELETE FROM settings WHERE key='eyes_auto_lease'")
            raise kit.OperationError('CAPTURE_PORTAL','closed during revocation')
        before_jobs=len(self.rows("SELECT id FROM jobs WHERE id LIKE 'eyes-%'"))
        with patch.object(kit,'delivery_target',return_value=NEW), patch.object(kit,'eyes_scope',return_value='scope-1'), patch.object(kit,'eyes_identity',return_value=identity), patch.object(kit,'eyes_ensure_tab',return_value=True), patch.object(kit,'eyes_verify_tab',return_value=True), patch.object(kit,'eyes_portal_capture',side_effect=fail_and_revoke), patch.object(kit,'timed_dialog') as dlg, patch.object(kit,'eyes_preview') as prev:
            with self.assertRaises(kit.OperationError): kit.eyes_autonomous(test=False)
            dlg.assert_not_called(); prev.assert_not_called()
        self.assertEqual(kit.AUTO_EYES, {})
        self.assertEqual(len(self.rows("SELECT id FROM jobs WHERE id LIKE 'eyes-%'")), before_jobs)
        # 4. Return-to-selector dialogs use real @gui_guard without deadlocking dialog.lock!
        lease2='lease-no-deadlock'
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("INSERT OR REPLACE INTO settings VALUES ('eyes_auto_lease',?)",(lease2,))
        kit.AUTO_EYES.update(
            portal={'bus':object(),'session':'/org/freedesktop/portal/desktop/session/t/2','node':102,'stream_id':'0','restore_token':'tok-s2','source_type':2,'identity_guaranteed':False},
            identity=identity,scope='scope-1',test=False,target=NEW,lease=lease2,deadline=kit.time.monotonic()+600,
        )
        lock_checks=[]
        def assert_lock_free_then_gui(label):
            # Verify dialog.lock is NOT held before entering @gui_guard (otherwise gui_guard would deadlock!).
            with (self.data/'dialog.lock').open('a') as probe:
                fcntl.flock(probe, fcntl.LOCK_EX | fcntl.LOCK_NB)
                lock_checks.append(label)
        @kit.gui_guard
        def guarded_dialog(*args, **kwargs):
            self.assertTrue(kwargs.get('manual'))
            return True
        @kit.gui_guard
        def guarded_preview(*args, **kwargs):
            return 'auto'
        def checked_dialog(*args, **kwargs):
            assert_lock_free_then_gui('timed_dialog')
            return guarded_dialog(*args, **kwargs)
        def checked_preview(*args, **kwargs):
            assert_lock_free_then_gui('eyes_preview')
            return guarded_preview(*args, **kwargs)
        cap_calls=[0]
        def cap_fail_then_manual(source_type=2,retained=None,restore_token=None,expected_stream_id=None):
            cap_calls[0]+=1
            if cap_calls[0]==1: raise kit.OperationError('CAPTURE_PORTAL','stream ended')
            self.assertIsNone(restore_token)
            retained.update(bus=object(),session='/org/freedesktop/portal/desktop/session/t/3',node=103,stream_id='0',source_type=2,identity_guaranteed=False)
            return b'\x89PNG\r\n\x1a\n'
        with patch.object(kit,'delivery_target',return_value=NEW), patch.object(kit,'eyes_scope',return_value='scope-1'), patch.object(kit,'eyes_identity',return_value=identity), patch.object(kit,'eyes_ensure_tab',return_value=True), patch.object(kit,'eyes_verify_tab',return_value=True), patch.object(kit,'eyes_portal_capture',side_effect=cap_fail_then_manual), patch.object(kit,'eyes_image',return_value=b'\xff\xd8ok\xff\xd9'), patch.object(kit,'timed_dialog',side_effect=checked_dialog), patch.object(kit,'eyes_preview',side_effect=checked_preview), patch.object(kit,'speak'), patch.object(kit,'return_firefox_focus'):
            kit.eyes_autonomous(test=False)
        self.assertEqual(lock_checks, ['timed_dialog', 'eyes_preview'])
        self.assertEqual(cap_calls[0], 2)



    def test_michi38_retry_same_session_and_node(self):
        identity=('org.kde.konsole',':1.7','/Sessions/1','/Windows/1')
        counts=[0,0];select=[]
        def fail_open(): counts[0]+=1;return False
        def no_sample(): counts[1]+=1;return counts[1]==1
        mods,make_bus=self._fake_portal_modules(fail_open=fail_open,sample_none=no_sample,observed_select=select)
        bus=make_bus();retained={'bus':bus,'session':'/org/freedesktop/portal/desktop/session/1_99/live','node':12,'source_type':2,'identity_guaranteed':False}
        kit.AUTO_EYES.update(portal=retained,identity=identity)
        previous=kit.michi25_portal_identity(retained)
        with patch.dict(sys.modules,mods),patch.object(kit,'eyes_auto_valid',return_value=True),patch.object(kit,'eyes_identity',return_value=identity),patch.object(kit,'eyes_verify_tab',return_value=True):
            png=kit.eyes_portal_capture(retained=retained)
        self.assertTrue(png.startswith(b'\x89PNG'));self.assertEqual(counts,[2,2]);self.assertEqual(select,[])
        self.assertFalse(bus.closed);self.assertEqual(bus.created,[]);self.assertEqual(kit.michi25_portal_identity(retained),previous)
        self.assertEqual(kit.michi25_portal_evidence(retained,previous),'recovered');self.assertIn('reintento',kit.michi25_capture_note('recovered','lease',False))

    def test_michi38_no_retry_without_bound_authorization(self):
        counts=[0]
        def no_sample(): counts[0]+=1;return True
        mods,make_bus=self._fake_portal_modules(fail_open=lambda:False,sample_none=no_sample)
        bus=make_bus();retained={'bus':bus,'session':'/org/freedesktop/portal/desktop/session/1_99/live','node':12}
        with patch.dict(sys.modules,mods),patch.object(kit,'eyes_auto_valid',return_value=True):
            with self.assertRaises(kit.OperationError) as e: kit.eyes_portal_capture(retained=retained)
        self.assertEqual(e.exception.code,'CAPTURE_PORTAL');self.assertEqual(counts,[1]);self.assertTrue(bus.closed)

    def test_michi38_retry_exhausted_preserves_restore_evidence(self):
        identity=('org.kde.konsole',':1.7','/Sessions/1','/Windows/1');counts=[0]
        def no_sample(): counts[0]+=1;return True
        mods,make_bus=self._fake_portal_modules(fail_open=lambda:False,sample_none=no_sample)
        bus=make_bus();retained={'bus':bus,'session':'/org/freedesktop/portal/desktop/session/1_99/live','node':12,'restore_token':'tok','stream_id':'win','portal_version':6}
        kit.AUTO_EYES.update(portal=retained,identity=identity)
        with patch.dict(sys.modules,mods),patch.object(kit,'eyes_auto_valid',return_value=True),patch.object(kit,'eyes_identity',return_value=identity),patch.object(kit,'eyes_verify_tab',return_value=True):
            with self.assertRaises(kit.OperationError) as e: kit.eyes_portal_capture(retained=retained)
        self.assertEqual(e.exception.code,'CAPTURE_PORTAL');self.assertEqual(counts,[2]);self.assertTrue(bus.closed);self.assertEqual(retained['restore_token'],'tok');self.assertNotIn('session',retained)

    def test_michi38_revocation_before_retry_prevents_second_open(self):
        counts=[0]
        def fail_open(): counts[0]+=1;return False
        mods,make_bus=self._fake_portal_modules(fail_open=fail_open,sample_none=lambda:True)
        bus=make_bus();retained={'bus':bus,'session':'/org/freedesktop/portal/desktop/session/1_99/live','node':12}
        with patch.dict(sys.modules,mods),patch.object(kit,'michi38_retry_allowed',side_effect=[True,False]):
            with self.assertRaises(kit.OperationError) as e: kit.eyes_portal_capture(retained=retained)
        self.assertEqual(e.exception.code,'AGENT_TAB_UNVERIFIED');self.assertEqual(counts,[1]);self.assertTrue(bus.closed)

    def test_michi38_revocation_during_retry_prevents_image(self):
        counts=[0]
        def no_sample(): counts[0]+=1;return counts[0]==1
        mods,make_bus=self._fake_portal_modules(fail_open=lambda:False,sample_none=no_sample)
        bus=make_bus();retained={'bus':bus,'session':'/org/freedesktop/portal/desktop/session/1_99/live','node':12}
        with patch.dict(sys.modules,mods),patch.object(kit,'michi38_retry_allowed',side_effect=[True,True,False]):
            with self.assertRaises(kit.OperationError) as e: kit.eyes_portal_capture(retained=retained)
        self.assertEqual(e.exception.code,'AGENT_TAB_UNVERIFIED');self.assertEqual(counts,[2]);self.assertTrue(bus.closed);self.assertEqual(retained,{})

    def test_michi38_new_selection_never_retries(self):
        counts=[0]
        def no_sample(): counts[0]+=1;return True
        mods,_=self._fake_portal_modules(fail_open=lambda:False,sample_none=no_sample)
        with patch.dict(sys.modules,mods),patch.object(kit,'michi38_retry_allowed',return_value=True) as guard:
            with self.assertRaises(kit.KitError): kit.eyes_portal_capture()
        self.assertEqual(counts,[1]);guard.assert_not_called()


class Michi31Voice(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.data=pathlib.Path(self.tmp.name)
        for obj,name,value in ((kit,'DATA',self.data),(host,'DATA',self.data),(kit,'log',lambda *a:None),(host,'gui_busy',lambda:False),(kit,'flow_gui_free',lambda:True)):
            p=patch.object(obj,name,value);p.start();self.addCleanup(p.stop)
        self.call('bind',url=NEW)
    def call(self,op,**kw):
        with contextlib.closing(host.db_open()) as d,d: return host.handle(d,dict(op=op,**kw))
    def pending(self,ident='voice-test'):
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("INSERT INTO jobs (id,target,message,state) VALUES (?,?,?,'pending')",(ident,NEW,'test'))
    def test_michi31_voice_only_other_and_deduplicated(self):
        self.pending()
        req=dict(url=NEW,kind='delivery',id='voice-test')
        with patch.object(kit,'michi31_query_desktop',return_value='other') as query,patch.object(kit,'speak',return_value=True) as voice:
            for _ in range(3):
                self.assertTrue(self.call('desktopProbe',**req)['ok']); self.assertTrue(kit.michi31_desktop_tick())
                with contextlib.closing(kit.delivery_db()) as d,d:
                    d.execute("DELETE FROM settings WHERE key='michi31_desktop_result'")
            voice.assert_called_once_with('Kit Local tiene comunicaciones pendientes. Cambia a su escritorio cuando puedas.')
            self.assertEqual(query.call_count,3)
            self.call('desktopProbe',**req); kit.michi31_desktop_tick()
            self.assertFalse(self.call('desktopProbe',**req,activate=True)['ok'])
        self.call('desktopClear',url=NEW)
        with patch.object(kit,'michi31_query_desktop',return_value='same'),patch.object(kit,'speak') as voice:
            self.call('desktopProbe',**req); kit.michi31_desktop_tick(); voice.assert_not_called()
            self.assertTrue(self.call('desktopProbe',**req,activate=True,autoMode=False,editorReady=True)['ok'])
        with patch.object(kit,'michi31_query_desktop',return_value='unknown') as query,patch.object(kit,'speak') as voice:
            kit.michi31_desktop_tick(); voice.assert_not_called(); self.assertTrue(query.call_args.kwargs['activate'])
    def test_michi31_rejects_wrong_chat_stale_and_absent_work(self):
        req=dict(url=NEW,kind='delivery',id='voice-test')
        self.assertFalse(self.call('desktopProbe',**req)['ok']); self.pending()
        self.assertFalse(self.call('desktopProbe',url=OLD,kind='delivery',id='voice-test')['ok'])
        self.call('desktopProbe',**req)
        with contextlib.closing(kit.delivery_db()) as d,d:
            r=json.loads(d.execute("SELECT value FROM settings WHERE key='michi31_desktop_request'").fetchone()[0]);r['at']-=60
            d.execute("UPDATE settings SET value=? WHERE key='michi31_desktop_request'",(json.dumps(r),))
        with patch.object(kit,'michi31_query_desktop') as q,patch.object(kit,'speak') as voice:
            self.assertFalse(kit.michi31_desktop_tick());q.assert_not_called();voice.assert_not_called()
            self.call('desktopProbe',**req); self.call('bind',url=OLD)
            self.assertFalse(kit.michi31_desktop_tick());q.assert_not_called()
    def test_michi31_kwin_guards_same_desktop_and_no_voice_on_unknown(self):
        script=kit.michi31_kwin_script(':1.42','/ClassProject/MichiVoice/'+'a'*32,True,kit.time.time()+60)
        # Execute the actual fixed KWin JavaScript with simulated compositor objects.
        pre=r"""const assert=require('assert');let focused=0,result=null;
const w={normalWindow:true,deleted:false,specialWindow:false,transient:false,resourceClass:'firefox',onAllDesktops:false,desktops:[{id:'one'}],activities:[]};
const workspace={stackingOrder:[w],activeWindow:w,currentDesktop:{id:'one'},currentActivity:'work',activateWindow(x){assert.equal(x,w);focused++}};
function callDBus(s,p,i,m,r){result=r}
function probe(){focused=0;result=null;eval(SCRIPT);return [result,focused]}
assert.deepEqual(probe(),['same',1]);
w.desktops=[{id:'two'}];assert.deepEqual(probe(),['other',0]);
w.desktops=[];assert.deepEqual(probe(),['unknown',0]);
w.onAllDesktops=true;assert.deepEqual(probe(),['same',1]);
w.activities=['personal'];assert.deepEqual(probe(),['unknown',0]);
w.activities=[];workspace.stackingOrder=[w,{...w}];assert.deepEqual(probe(),['unknown',0]);
workspace.stackingOrder=[w];workspace.currentDesktop=null;assert.deepEqual(probe(),['unknown',0]);
workspace.currentDesktop={id:'one'};w.onAllDesktops=true;workspace.activeWindow=null;assert.deepEqual(probe(),['same',0]);
workspace.activeWindow=w;w.fullScreen=true;assert.deepEqual(probe(),['same',0]);
w.fullScreen=false;workspace.activeWindow={...w,resourceClass:'konsole'};assert.deepEqual(probe(),['same',1]);
// Plasma 6 property-only API. Verify actual property assignment and all guards.
delete workspace.activateWindow;
let active={...w,resourceClass:'brave'}, assignments=0;
Object.defineProperty(workspace,'activeWindow',{get(){return active},set(x){active=x;assignments++}});
assert.deepEqual(probe(),['same',0]);assert.equal(active,w);assert.equal(assignments,1);
active={...w,resourceClass:'brave',fullScreen:true};probe();assert.equal(assignments,1);
active={...w,resourceClass:'brave',onAllDesktops:false,desktops:[{id:'two'}]};probe();assert.equal(assignments,1);
active={...w,resourceClass:'brave',activities:['other']};probe();assert.equal(assignments,1);
active={...w,resourceClass:'brave'};workspace.stackingOrder=[w,{...w}];probe();assert.equal(assignments,1);
workspace.stackingOrder=[w];
"""
        subprocess.run(['node','-e',pre.replace('SCRIPT',json.dumps(script))],check=True,timeout=10,capture_output=True)
        bg=kit.FIREFOX_FILES['background.js']
        self.assertNotIn('browser.windows.update(tab.windowId,{focused:true})',bg)
        self.assertIn("desk.state!=='same'",bg)
        self.assertIn('michi31SameDesktop(f[0])===true',pathlib.Path(HERE/'kit-local.py').read_text())


    def test_michi31_activation_rechecks_scope_and_editor(self):
        self.pending(); req=dict(url=NEW,kind='delivery',id='voice-test')
        with patch.object(kit,'michi31_query_desktop',return_value='same'):
            self.call('desktopProbe',**req); kit.michi31_desktop_tick()
        self.assertFalse(self.call('desktopProbe',**req,activate=True,autoMode=False)['ok'])
        self.assertFalse(self.call('desktopProbe',**req,activate=True,autoMode=True,editorReady=True)['ok'])
        self.assertTrue(self.call('desktopProbe',**req,activate=True,autoMode=False,editorReady=True)['ok'])
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("UPDATE jobs SET state='submitted' WHERE id='voice-test'")
        with patch.object(kit,'michi31_query_desktop') as query:
            self.assertFalse(kit.michi31_desktop_tick()); query.assert_not_called()
        self.pending('voice-next'); req=dict(url=NEW,kind='delivery',id='voice-next')
        self.assertTrue(self.call('desktopProbe',**req,activate=True,autoMode=False,editorReady=True)['ok'])
        def changed(**kw):
            self.assertTrue(kw['guard']())
            with contextlib.closing(kit.delivery_db()) as d,d:
                d.execute("INSERT OR REPLACE INTO settings VALUES ('auto_focus','0')")
            self.assertFalse(kw['guard']()); return 'unknown'
        with patch.object(kit,'michi31_query_desktop',side_effect=changed): kit.michi31_desktop_tick()
    def test_michi31_activation_rejects_passive_images_and_paused(self):
        self.pending(); req=dict(url=NEW,kind='delivery',id='voice-test')
        with patch.object(kit,'michi31_query_desktop',return_value='same'):
            self.call('desktopProbe',**req); kit.michi31_desktop_tick()
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("INSERT INTO images VALUES (?,?)",('voice-test',b'jpeg'))
        self.assertFalse(self.call('desktopProbe',**req,activate=True,autoMode=False,editorReady=True)['ok'])
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("DELETE FROM images WHERE id='voice-test'")
            d.execute("INSERT INTO jobs (id,target,message,state) VALUES ('blocked-test',?,'test','blocked')",(NEW,))
        self.assertFalse(self.call('desktopProbe',**req,activate=True,autoMode=False,editorReady=True)['ok'])



class Michi31Revision(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.data=pathlib.Path(self.tmp.name)
        for obj,name,value in ((kit,'DATA',self.data),(host,'DATA',self.data),(kit,'log',lambda *a:None),(host,'gui_busy',lambda:False)):
            p=patch.object(obj,name,value);p.start();self.addCleanup(p.stop)
        self.generator='f'*64; self.head='a'*40; self.base='b'*40; self.digest='c'*64
        self.branch='kit-local/pre2.36.'+str(kit.update_version_number(kit.UPDATE_VERSION)+1)
        self.name=kit.michi19_next_generator()
        self.raw=f'<<<KIT-REVISION-PREPARE 32 {self.head} {self.base} {self.digest} {self.generator}>>>'
        with contextlib.closing(host.db_open()) as d,d: host.handle(d,{'op':'bind','url':NEW})
        with contextlib.closing(kit.delivery_db()) as d,d:
            kit.michi31_revision_tables(d);kit.michi_tables(d);kit.michi21_tables(d);kit.flow_tables(d)
            d.execute("INSERT INTO michi_pr(number,target,branch,head,base,digest,state) VALUES (32,?,?,?,?,?,'review')",(NEW,self.branch,self.head,self.base,self.digest))
            d.execute("INSERT INTO michi21_build VALUES (?,?,?,?,?,'registered')",(self.head,NEW,self.branch,self.base,self.digest))
            self.boot=pathlib.Path('/proc/sys/kernel/random/boot_id').read_text().strip();self.expires=kit.time.time()+600
            d.execute("INSERT OR REPLACE INTO settings VALUES ('download_cycle',?)",(json.dumps({'target':NEW,'version':kit.update_version_number(kit.UPDATE_VERSION)+1,'boot':self.boot,'expires':self.expires,'remaining':3}),))
    def seed(self,state='planned'):
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("INSERT INTO michi31_revisions VALUES (?,?,?,?,?,?,?,?,?,?,?,NULL,NULL)",(self.generator,NEW,32,self.branch,self.head,self.base,self.digest,self.boot,self.expires,self.expires,state))
    def test_michi31_revision_exact_grammar_and_native_only(self):
        self.assertIsNotNone(kit.MICHI31_REVISION_RE.fullmatch(self.raw))
        self.assertFalse(kit.allowed_request(self.raw))
        self.assertIsNone(host.MICHI31_REVISION_RE.fullmatch(self.raw+';ls'))
        with self.assertRaises(kit.KitError): kit.michi31_revision_handle(self.raw,OLD)
        with contextlib.closing(host.db_open()) as d,d:
            self.assertTrue(host.handle(d,{'op':'submitBlock','url':NEW,'id':'op-'+str(uuid.uuid4()),'payload':self.raw})['ok'])
    def test_michi31_revision_download_exact_hash(self):
        self.seed()
        # Home is mocked so a real Downloads file cannot influence the test.
        with patch.object(host.Path,'home',return_value=self.data):
            with contextlib.closing(host.db_open()) as d,d:
                bad=host.handle(d,{'op':'downloadClaim','url':NEW,'id':'op-'+str(uuid.uuid4()),'payload':f'<<<KIT-DOWNLOAD {self.name} '+('e'*64)+'>>>'})
                self.assertFalse(bad['ok'])
                good=host.handle(d,{'op':'downloadClaim','url':NEW,'id':'op-'+str(uuid.uuid4()),'payload':f'<<<KIT-DOWNLOAD {self.name} {self.generator}>>>'})
                self.assertTrue(good['ok'])
    def test_michi31_revision_begin_one_shot_revoked(self):
        self.seed()
        with patch.object(kit,'michi31_revision_verify',return_value=True):
            p=kit.michi31_revision_begin(NEW,self.branch,self.head,self.generator)
            self.assertEqual(p['head'],self.head)
            kit.michi31_revision_guard(p)
            with self.assertRaises(kit.KitError): kit.michi31_revision_begin(NEW,self.branch,self.head,self.generator)
            with contextlib.closing(kit.delivery_db()) as d,d: d.execute("DELETE FROM settings WHERE key='download_cycle'")
            with self.assertRaises(kit.KitError): kit.michi31_revision_guard(p)
    def test_michi31_revision_reconcile_never_push_and_replaces_review(self):
        self.seed()
        new='d'*40; sha='e'*64
        with patch.object(kit,'michi31_revision_verify',return_value=True) as verify,patch.object(kit,'michi_gh') as gh,patch.object(kit,'git') as git:
            p=kit.michi31_revision_begin(NEW,self.branch,self.head,self.generator)
            kit.michi31_revision_intent(p,new,sha)
            kit.michi31_revision_finalize(NEW,self.generator)
            gh.assert_not_called();git.assert_not_called()
            self.assertTrue(verify.call_args.kwargs['new'])
            with contextlib.closing(kit.delivery_db()) as d:
                self.assertEqual(d.execute('SELECT head,digest,state FROM michi_pr WHERE number=32').fetchone(),(new,sha,'review'))
                self.assertEqual(d.execute('SELECT state FROM michi21_build WHERE head=?',(self.head,)).fetchone(),('superseded',))
                self.assertEqual(d.execute('SELECT state FROM michi31_revisions WHERE generator=?',(self.generator,)).fetchone(),('published',))
            with self.assertRaises(kit.KitError): kit.michi31_revision_finalize(NEW,self.generator)
    def test_michi31_revision_chain_scope(self):
        a=self.head; b=self.base; c='d'*40
        def result(stdout): return types.SimpleNamespace(stdout=stdout)
        with patch.object(kit,'git',side_effect=[result(a+' '+b+'\n'+c+' '+a+'\n'),result('M\ttools/kit-local/kit-local.py\n'),result('M\ttools/kit-local/test_update.py\n')]):
            kit.michi31_revision_scope(self.data,b,c)
        with patch.object(kit,'git',side_effect=[result(a+' '+b+'\n'),result('M\tdocs/03-registro-de-decisiones.md\n')]):
            with self.assertRaises(kit.KitError): kit.michi31_revision_scope(self.data,b,a)
        with patch.object(kit,'git',return_value=result(a+' '+b+' '+c+'\n')):
            with self.assertRaises(kit.KitError): kit.michi31_revision_scope(self.data,b,a)


class Michi33Lab(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=pathlib.Path(self.tmp.name)
        for obj in (kit,host):
            p=patch.object(obj,'DATA',self.root);p.start();self.addCleanup(p.stop)
        with contextlib.closing(host.db_open()) as d,d: host.handle(d,{'op':'bind','url':NEW})
    def encode(self,a):
        import base64
        return base64.urlsafe_b64encode(json.dumps(a).encode()).decode().rstrip('=')
    def test_michi33_lab_exact_grammar_and_native_transport(self):
        raw='<<<KIT-EXEC-LAB '+('a'*40)+' '+('b'*32)+' '+self.encode(['python3','-V'])+'>>>'
        self.assertIsNotNone(kit.MICHI33_LAB_RE.fullmatch(raw))
        self.assertFalse(kit.allowed_request(raw))
        self.assertEqual(kit.michi33_lab_argv(self.encode(['python3','-V'])),['python3','-V'])
        for bad in ('x',self.encode([]),self.encode(['x','\x00']),self.encode({'argv':['x']})):
            with self.assertRaises(kit.KitError): kit.michi33_lab_argv(bad)
        with contextlib.closing(host.db_open()) as d,d:
            self.assertTrue(host.handle(d,{'op':'submitBlock','url':NEW,'id':'op-'+str(uuid.uuid4()),'payload':raw})['ok'])
            with self.assertRaises(ValueError): host.handle(d,{'op':'submitBlock','url':NEW,'id':'op-'+str(uuid.uuid4()),'payload':raw+';id'})
    def test_michi33_lab_reservation_never_replays(self):
        with contextlib.closing(kit.delivery_db()) as d,d:
            self.assertTrue(kit.michi33_lab_reserve(d,NEW,'a'*40,'b'*32,'c'*64))
            self.assertFalse(kit.michi33_lab_reserve(d,NEW,'a'*40,'b'*32,'c'*64))
            self.assertFalse(kit.michi33_lab_reserve(d,OLD,'a'*40,'d'*32,'c'*64))
    def test_michi33_lab_no_host_writable_bind(self):
        with patch.object(kit.shutil,'which',return_value='/usr/bin/bwrap'):
            args=kit.michi33_lab_command(self.root,self.root/'request.json')
            service=kit.michi33_lab_service(self.root,self.root/'request.json')
        self.assertNotIn('--bind',args);self.assertIn('--unshare-all',args);self.assertIn('--clearenv',args);self.assertIn('--die-with-parent',args)
        self.assertIn('--size',args);self.assertIn('/snapshot',args);self.assertIn('/request.json',args)
        self.assertEqual(args[-1],kit.MICHI33_LAB_WRAPPER)
        self.assertIn('--property=TasksMax=48',service);self.assertIn('--property=MemoryMax=768M',service);self.assertIn('--property=RuntimeMaxSec=30s',service)
    def test_michi33_lab_archive_rejects_traversal_and_links(self):
        import tarfile,io
        for i,(name,kind) in enumerate([('../escape',tarfile.REGTYPE),('link',tarfile.SYMTYPE),('ok',tarfile.REGTYPE)]):
            a=self.root/('test'+str(i)+'.tar');dest=self.root/('d'+str(i));dest.mkdir()
            with tarfile.open(a,'w') as t:
                m=tarfile.TarInfo(name);m.type=kind
                if kind==tarfile.REGTYPE: m.size=1;t.addfile(m,io.BytesIO(b'x'))
                else: m.linkname='/etc/passwd';t.addfile(m)
            if name=='ok': kit.michi33_lab_unpack(a,dest);self.assertEqual((dest/'ok').read_bytes(),b'x')
            else:
                with self.assertRaises(kit.KitError): kit.michi33_lab_unpack(a,dest)
    def test_michi33_lab_cancel_and_duplicate_do_not_execute(self):
        raw='<<<KIT-EXEC-LAB '+('a'*40)+' '+('b'*32)+' '+self.encode(['python3','-V'])+'>>>'
        with patch.object(kit,'flow_gui_free',return_value=True),patch.object(kit,'michi13_guard',return_value=None),patch.object(kit,'timed_dialog',return_value=False),patch.object(kit,'michi33_lab_execute') as execute,patch.object(kit,'queue_delivery'):
            kit.michi33_lab_request(raw,NEW);kit.michi33_lab_request(raw,NEW);execute.assert_not_called()
        with contextlib.closing(kit.delivery_db()) as d: self.assertEqual(d.execute('SELECT state FROM michi33_lab').fetchone(),('cancelled',))



class Michi34Local(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=pathlib.Path(self.tmp.name)
        for obj in (kit,host):
            p=patch.object(obj,'DATA',self.root);p.start();self.addCleanup(p.stop)
        with contextlib.closing(host.db_open()) as d,d: host.handle(d,{'op':'bind','url':NEW})
    def authentic(self):
        p,expected,mode=kit.michi34_file_spec('native-host');p.write_bytes(expected);p.chmod(0o644);return p,expected,mode
    def test_michi34_mode_repair_verified_bytes(self):
        p,expected,mode=self.authentic()
        self.assertEqual(kit.michi34_file_status('native-host'),'mode_mismatch')
        self.assertEqual(kit.michi34_file_status('native-host',repair=True),'repaired')
        self.assertEqual(p.read_bytes(),expected);self.assertEqual(p.stat().st_mode&0o777,mode)
        self.assertEqual(kit.michi34_file_status('native-host',repair=True),'ok')
    def test_michi34_reject_changed_links_and_missing(self):
        p,expected,mode=self.authentic();p.write_bytes(b'not the host')
        self.assertEqual(kit.michi34_file_status('native-host',repair=True),'content_mismatch')
        self.assertEqual(p.stat().st_mode&0o777,0o644)
        p.unlink();self.assertEqual(kit.michi34_file_status('native-host',repair=True),'missing')
        other=self.root/'other';other.write_bytes(expected);other.chmod(0o644)
        p.symlink_to(other);self.assertEqual(kit.michi34_file_status('native-host',repair=True),'unsafe_or_unreadable');p.unlink()
        import os
        os.link(other,p);self.assertEqual(kit.michi34_file_status('native-host',repair=True),'unsafe_or_unreadable')
        self.assertEqual(other.stat().st_mode&0o777,0o644)
    def test_michi34_native_grammar_and_cancel_no_replay(self):
        raw='<<<KIT-LOCAL-FIX-MODE native-host '+('a'*32)+'>>>';p,expected,mode=self.authentic()
        self.assertIsNotNone(kit.MICHI34_FIX_RE.fullmatch(raw));self.assertFalse(kit.allowed_request(raw))
        with contextlib.closing(host.db_open()) as d,d:
            self.assertTrue(host.handle(d,{'op':'submitBlock','url':NEW,'id':'op-'+str(uuid.uuid4()),'payload':raw})['ok'])
            with self.assertRaises(ValueError): host.handle(d,{'op':'submitBlock','url':NEW,'id':'op-'+str(uuid.uuid4()),'payload':raw.replace('native-host','/etc/passwd')})
        with patch.object(kit,'flow_gui_free',return_value=True),patch.object(kit,'michi13_guard',return_value=None),patch.object(kit,'timed_dialog',return_value=False),patch.object(kit,'queue_delivery'):
            kit.michi34_fix(raw,NEW);kit.michi34_fix(raw,NEW)
        self.assertEqual(p.stat().st_mode&0o777,0o644)
        with contextlib.closing(kit.delivery_db()) as d: self.assertEqual(d.execute('SELECT state FROM michi34_fix').fetchone(),('cancelled',))
    def test_michi34_audio_only_fixed_services(self):
        with patch.object(kit,'run',return_value=types.SimpleNamespace(stdout='active\n')) as run:
            result=kit.michi34_local_audit()
        self.assertEqual(set(result['audio_services']),{'pipewire.service','pipewire-pulse.service','wireplumber.service'})
        self.assertEqual(run.call_count,3)
        for c in run.call_args_list: self.assertEqual(c.args[0][:3],['systemctl','--user','is-active'])



class Michi35Handoff(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        for obj in (kit,host):
            p=patch.object(obj,'DATA',pathlib.Path(self.tmp.name));p.start();self.addCleanup(p.stop)
        self.digest='a'*64;self.meta={'target':NEW,'commit':'b'*40,'version':kit.UPDATE_VERSION}
        self.now=kit.time.time();self.session={'target':NEW,'lease':str(uuid.uuid4()),'seconds':30,'boot':pathlib.Path('/proc/sys/kernel/random/boot_id').read_text().strip(),'started_at':self.now,'expires':self.now+300,'mode':'development','scope':None,'source':'kit','capture_allowed':False}
        with contextlib.closing(host.db_open()) as d,d: host.handle(d,{'op':'bind','url':NEW})
    def stage(self,d,session=None):
        d.execute("INSERT OR REPLACE INTO settings VALUES ('watchdog_session',?)",(json.dumps(self.session if session is None else session),))
        return kit.michi35_stage(d,self.meta,self.digest)
    def startup(self,d):
        with patch.object(kit,'michi35_installed_digest',return_value=self.digest): kit.michi35_startup(d)
    def reload(self,d):
        d.execute("INSERT OR REPLACE INTO settings VALUES ('reload_pending',?)",(json.dumps({'target':NEW,'digest':self.digest,'version':'0.3.36.'+kit.UPDATE_VERSION.rsplit('.',1)[1],'state':'confirmed','expires':self.now+100}),))
        for job in ('update-installed-','reload-confirmed-'):
            d.execute("INSERT INTO jobs (id,target,message,state) VALUES (?,?,?,'submitted')",(job+self.digest,NEW,'ok'))
    def test_michi35_resume_once_after_confirmed_reload(self):
        with contextlib.closing(kit.delivery_db()) as d,d:
            self.assertTrue(self.stage(d));self.startup(d)
            self.assertIsNone(d.execute("SELECT 1 FROM settings WHERE key='watchdog_session'").fetchone())
            self.assertFalse(kit.michi35_tick(d,self.now+1));self.reload(d)
            with patch.object(kit,'michi35_installed_digest',return_value=self.digest):
                self.assertTrue(kit.michi35_tick(d,self.now+2));self.assertFalse(kit.michi35_tick(d,self.now+3))
            s=json.loads(d.execute("SELECT value FROM settings WHERE key='watchdog_session'").fetchone()[0]);self.assertEqual(s['expires'],self.session['expires']);self.assertFalse(s['capture_allowed']);self.assertNotEqual(s['lease'],self.session['lease'])
    def test_michi35_no_visual_or_expired_handoff(self):
        with contextlib.closing(kit.delivery_db()) as d,d:
            self.assertFalse(self.stage(d,dict(self.session,capture_allowed=True)));self.assertFalse(self.stage(d,dict(self.session,expires=self.now-1)));self.assertFalse(self.stage(d,dict(self.session,source='local_menu')))
            self.assertIsNone(kit.michi35_get(d))
    def test_michi35_restart_or_wrong_digest_revokes(self):
        with contextlib.closing(kit.delivery_db()) as d,d:
            self.assertTrue(self.stage(d));self.startup(d);self.startup(d);self.assertIsNone(kit.michi35_get(d))
            self.assertTrue(self.stage(d));
            with patch.object(kit,'michi35_installed_digest',return_value='c'*64): kit.michi35_startup(d)
            self.assertIsNone(kit.michi35_get(d))
    def test_michi35_local_stop_and_rebind_revoke(self):
        with contextlib.closing(host.db_open()) as d,d:
            self.assertTrue(self.stage(d));self.startup(d);host.handle(d,{'op':'watchdogStop','url':NEW});self.assertIsNone(kit.michi35_get(d))
            self.assertTrue(self.stage(d));self.startup(d);host.handle(d,{'op':'bind','url':OLD});self.assertIsNone(kit.michi35_get(d))
    def test_michi35_expiry_and_kit_stop_revoke(self):
        with contextlib.closing(kit.delivery_db()) as d,d:
            self.assertTrue(self.stage(d));self.startup(d);self.reload(d);self.assertFalse(kit.michi35_tick(d,self.now+301));self.assertIsNone(kit.michi35_get(d))
            self.assertTrue(self.stage(d));self.startup(d);kit.michi27_revoke_watchdog(d,reason='kit_stop');self.assertIsNone(kit.michi35_get(d))



class Michi36Queue(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        for obj,name,value in ((kit,'DATA',pathlib.Path(self.tmp.name)),(host,'DATA',pathlib.Path(self.tmp.name)),(host,'gui_busy',lambda:False)):
            p=patch.object(obj,name,value);p.start();self.addCleanup(p.stop)
        self.call('bind',url=NEW)
    def call(self,op,**kw):
        with contextlib.closing(host.db_open()) as d,d:return host.handle(d,dict(op=op,**kw))
    def add(self,ident,state,target=NEW,image=False):
        with contextlib.closing(host.db_open()) as d,d:
            d.execute('INSERT INTO jobs (id,target,message,state) VALUES (?,?,?,?)',(ident,target,'fixture',state))
            if image:d.execute('INSERT INTO images VALUES (?,?)',(ident,b'fixture'))
    def rows(self):
        with contextlib.closing(host.db_open()) as d:return dict(d.execute('SELECT id,state FROM jobs'))
    def test_michi36_held_metadata_not_blocking_ordered_text(self):
        for p,n in host.MICHI36_META_IDS:self.add(p+'a'*n,'blocked')
        self.add('normal','pending');p=self.call('peek');self.assertFalse(p['paused']);self.assertEqual(p['id'],'normal')
        self.assertTrue(self.call('claim',url=NEW,id='normal')['ok']);self.call('finish',id='normal',state='submitted')
        for p,n in host.MICHI36_META_IDS:self.assertEqual(self.rows()[p+'a'*n],'blocked')
    def test_michi36_query_lane_preserves_normal_blocker(self):
        q='michi-query-'+'a'*32;self.add('normal-old','uncertain');self.add('normal-next','pending');self.add(q,'pending')
        self.add('other','uncertain',OLD);p=self.call('peek');self.assertTrue(p['paused']);self.assertTrue(p['queueLane']);self.assertEqual(p['id'],q)
        with self.assertRaises(ValueError):self.call('claim',url=NEW,id='normal-next')
        self.assertTrue(self.call('claim',url=NEW,id=q)['ok']);self.call('finish',id=q,state='blocked');self.assertIsNone(self.call('peek')['id'])
        self.assertEqual(self.rows(),{'normal-old':'uncertain','normal-next':'pending',q:'blocked','other':'uncertain'})
    def test_michi36_image_and_malformed_ids_not_exempt(self):
        self.add('queue-report-'+'a'*32,'uncertain',image=True);self.add('michi-query-'+'b'*32,'pending',image=True);self.add('michi-query-bad','pending');self.add('normal','pending')
        p=self.call('peek');self.assertTrue(p['paused']);self.assertIsNone(p['id'])
        with self.assertRaises(ValueError):self.call('claim',url=NEW,id='michi-query-'+'b'*32)
    def test_michi36_claimed_global_barrier_unchanged(self):
        self.add('queue-report-'+'a'*32,'claimed',OLD);self.add('michi-query-'+'b'*32,'pending');p=self.call('peek');self.assertTrue(p['paused']);self.assertIsNone(p['id'])
    def test_michi36_supervision_and_focus_consistent(self):
        self.add('michi-query-'+'a'*32,'uncertain');self.add('queue-report-'+'b'*32,'blocked');self.add('normal','pending')
        self.assertIsNone(kit.michi30_queue_supervise())
        with contextlib.closing(kit.delivery_db()) as d:
            self.assertTrue(kit.michi31_activation_allowed(d,NEW,'delivery','normal',('passive',None),True))
        self.add('normal-old','uncertain')
        with contextlib.closing(kit.delivery_db()) as d:
            self.assertFalse(kit.michi31_activation_allowed(d,NEW,'delivery','normal',('passive',None),True))
    def test_michi36_invalid_metadata_blocker_kept(self):
        self.add('michi-query-not-a-receipt','blocked');self.add('normal','pending');p=self.call('peek');self.assertTrue(p['paused']);self.assertIsNone(p['id'])



class Michi37Audio(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        for obj,name,value in ((kit,'DATA',pathlib.Path(self.tmp.name)),(host,'DATA',pathlib.Path(self.tmp.name)),(host,'gui_busy',lambda:False),(kit,'flow_gui_free',lambda:True)):
            p=patch.object(obj,name,value);p.start();self.addCleanup(p.stop)
        with contextlib.closing(host.db_open()) as d,d:host.handle(d,{'op':'bind','url':NEW})
        self.raw='<<<KIT-AUDIO-START pipewire '+'a'*32+'>>>'
    def state(self):
        with contextlib.closing(kit.delivery_db()) as d:return d.execute('SELECT state FROM michi37_audio').fetchone()[0]
    def test_michi37_healthy_no_start_and_no_replay(self):
        with patch.object(kit,'michi37_audio_state',return_value='active'),patch.object(kit,'run') as run,patch.object(kit,'timed_dialog') as dialog,patch.object(kit,'queue_delivery'):
            kit.michi37_audio_start(self.raw,NEW);kit.michi37_audio_start(self.raw,NEW)
        self.assertEqual(self.state(),'no_change');run.assert_not_called();dialog.assert_not_called()
    def test_michi37_start_only_fixed_inactive_unit(self):
        with patch.object(kit,'michi37_audio_state',side_effect=['inactive','inactive','active']),patch.object(kit,'run',side_effect=[types.SimpleNamespace(returncode=0,stdout='loaded\n'),types.SimpleNamespace(returncode=0)]) as run,patch.object(kit,'timed_dialog',return_value=True),patch.object(kit,'queue_delivery'):
            kit.michi37_audio_start(self.raw,NEW)
        self.assertEqual(self.state(),'started');self.assertEqual(run.call_args_list[1].args[0],['systemctl','--user','--job-mode=fail','start','pipewire.service']);self.assertEqual(run.call_count,2)
    def test_michi37_cancel_no_write(self):
        with patch.object(kit,'michi37_audio_state',return_value='failed'),patch.object(kit,'timed_dialog',return_value=False),patch.object(kit,'run') as run,patch.object(kit,'queue_delivery'):
            kit.michi37_audio_start(self.raw,NEW)
        self.assertEqual(self.state(),'cancelled');run.assert_not_called()
    def test_michi37_state_change_refuses_or_no_change(self):
        with patch.object(kit,'michi37_audio_state',side_effect=['inactive','active']),patch.object(kit,'timed_dialog',return_value=True),patch.object(kit,'run') as run,patch.object(kit,'queue_delivery'):
            kit.michi37_audio_start(self.raw,NEW)
        self.assertEqual(self.state(),'no_change');run.assert_not_called()
    def test_michi37_timeout_uncertain_no_replay(self):
        with patch.object(kit,'michi37_audio_state',return_value='failed'),patch.object(kit,'timed_dialog',return_value=True),patch.object(kit,'run',side_effect=[types.SimpleNamespace(returncode=0,stdout='loaded'),kit.KitError('timeout')]) as run,patch.object(kit,'queue_delivery'):
            kit.michi37_audio_start(self.raw,NEW);kit.michi37_audio_start(self.raw,NEW)
        self.assertEqual(self.state(),'unconfirmed');self.assertEqual(run.call_count,2)
    def test_michi37_probe_fixed_no_output_and_no_probe_inactive(self):
        with patch.object(kit,'michi37_audio_state',side_effect=['active','inactive']),patch.object(kit.shutil,'which',return_value='/usr/bin/pw-cli'),patch.object(kit.subprocess,'run',return_value=types.SimpleNamespace(returncode=0)) as run:
            result=kit.michi37_audio_probe()
        self.assertEqual(result,{'pipewire_core':'reachable','pulse_server':'not_probed'});run.assert_called_once();self.assertEqual(run.call_args.args[0],['/usr/bin/pw-cli','info','0']);self.assertEqual(run.call_args.kwargs['stdout'],subprocess.DEVNULL)
    def test_michi37_native_only_and_busy(self):
        self.assertFalse(kit.allowed_request(self.raw));self.assertIsNotNone(kit.MICHI37_AUDIO_RE.fullmatch(self.raw))
        with contextlib.closing(host.db_open()) as d,d:
            self.assertTrue(host.handle(d,{'op':'submitBlock','url':NEW,'id':'op-'+str(uuid.uuid4()),'payload':self.raw})['ok'])
            with self.assertRaises(ValueError):host.handle(d,{'op':'submitBlock','url':NEW,'id':'op-'+str(uuid.uuid4()),'payload':self.raw.replace('pipewire','sshd')})
        with patch.object(kit,'michi37_audio_guard',return_value=False),patch.object(kit,'run') as run,patch.object(kit,'queue_delivery'):
            kit.michi37_audio_start(self.raw,NEW)
        self.assertEqual(self.state(),'busy');run.assert_not_called()


class Michi39Diagnostics(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        for obj,name,value in ((kit,'DATA',pathlib.Path(self.tmp.name)),(host,'DATA',pathlib.Path(self.tmp.name)),(host,'gui_busy',lambda:False)):
            p=patch.object(obj,name,value);p.start();self.addCleanup(p.stop)
        with contextlib.closing(host.db_open()) as d,d:host.handle(d,{'op':'bind','url':NEW})
        self.raw='<<<KIT-EXEC-DIAG unit:kit-local,pkg:firefox,disk:kit>>>'
    def test_michi39_grammar_native_and_no_shell(self):
        self.assertEqual(kit.michi39_parse(self.raw),['unit:kit-local','pkg:firefox','disk:kit']);self.assertFalse(kit.allowed_request(self.raw))
        with contextlib.closing(host.db_open()) as d,d:
            self.assertTrue(host.handle(d,{'op':'submitBlock','url':NEW,'id':'op-'+str(uuid.uuid4()),'payload':self.raw})['ok'])
            for raw in ('<<<KIT-EXEC-DIAG unit:sshd>>>','<<<KIT-EXEC-DIAG disk:/home>>>','<<<KIT-EXEC-DIAG pkg:firefox;id>>>','<<<KIT-EXEC-DIAG unit:kit-local,pkg:firefox,disk:kit,pkg:kwin,pkg:git>>>'):
                self.assertIsNone(kit.MICHI39_DIAG_RE.fullmatch(raw))
                with self.assertRaises(ValueError):host.handle(d,{'op':'submitBlock','url':NEW,'id':'op-'+str(uuid.uuid4()),'payload':raw})
        with self.assertRaises(kit.KitError):kit.michi39_parse('<<<KIT-EXEC-DIAG disk:kit,disk:kit>>>')
    def test_michi39_unit_sanitizes_output(self):
        r=types.SimpleNamespace(returncode=0,stdout='LoadState=loaded\nActiveState=active\nSubState=SECRET\nNRestarts=4\nExecMainStatus=0\nResult=success\nEnvironment=SECRET\n')
        with patch.object(kit,'run',return_value=r) as run: result=kit.michi39_unit('kit-local')
        self.assertEqual(result['properties']['SubState'],'unknown');self.assertEqual(result['properties']['NRestarts'],4);self.assertNotIn('SECRET',json.dumps(result));self.assertEqual(run.call_args.args[0],['/usr/bin/systemctl','--user','show','--no-pager','--property='+','.join(kit.MICHI39_FIELDS),'--','kit-local.service'])
    def test_michi39_package_fixed_and_validated(self):
        with patch.object(kit,'run',return_value=types.SimpleNamespace(returncode=0,stdout='firefox 1:146.0-1\n')) as run:
            self.assertEqual(kit.michi39_package('firefox'),{'status':'ok','version':'1:146.0-1'});self.assertEqual(run.call_args.args[0],['/usr/bin/pacman','-Q','--','firefox'])
        with patch.object(kit,'run',return_value=types.SimpleNamespace(returncode=0,stdout='firefox 146\nSECRET')):self.assertEqual(kit.michi39_package('firefox'),{'status':'unconfirmed'})
    def test_michi39_disk_no_arbitrary_path(self):
        with patch.object(kit.os,'statvfs',return_value=types.SimpleNamespace(f_bavail=2,f_frsize=4096,f_blocks=9,f_favail=10)) as stat:
            self.assertEqual(kit.michi39_probe('disk:kit'),{'status':'ok','available_bytes':8192,'total_bytes':36864,'available_inodes':10});stat.assert_called_once_with(kit.DATA)
        with self.assertRaises(kit.KitError):kit.michi39_probe('disk:/home')
    def test_michi39_binding_rechecked_before_delivery(self):
        with patch.object(kit,'delivery_target',side_effect=[NEW,NEW,NEW,NEW,'other']),patch.object(kit,'michi39_probe',return_value={'status':'ok'}),patch.object(kit,'queue_delivery') as queue:
            with self.assertRaises(kit.KitError):kit.michi39_diag_query(self.raw,NEW)
        queue.assert_not_called()
    def test_michi39_batch_readonly_receipt(self):
        with patch.object(kit,'michi39_probe',return_value={'status':'ok'}) as probe,patch.object(kit,'queue_delivery') as queue:
            kit.michi39_diag_query(self.raw,NEW)
        self.assertEqual(probe.call_count,3);queue.assert_called_once();ident,target,msg=queue.call_args.args;self.assertRegex(ident,r'^michi-query-[a-f0-9]{32}$');self.assertEqual(target,NEW);self.assertIn('exec-diag',msg)
    def test_michi39_timeout_no_retry(self):
        with patch.object(kit,'run',side_effect=kit.KitError('timeout')) as run:
            self.assertEqual(kit.michi39_unit('pipewire'),{'status':'unconfirmed'});run.assert_called_once()
        with patch.object(kit,'run',return_value=types.SimpleNamespace(returncode=1,stdout='private')):self.assertEqual(kit.michi39_package('kwin'),{'status':'unconfirmed'})


    def test_michi39_unit_requires_valid_core_properties(self):
        for stdout in ('', 'LoadState=loaded\n', 'ActiveState=active\n', 'LoadState=secret\nActiveState=active\n', 'LoadState=loaded\nActiveState=secret\n'):
            with self.subTest(stdout=stdout),patch.object(kit,'run',return_value=types.SimpleNamespace(returncode=0,stdout=stdout)):
                self.assertEqual(kit.michi39_unit('kit-local'),{'status':'unconfirmed'})
    def test_michi39_unit_rejects_duplicate_properties(self):
        for duplicate in ('ActiveState=inactive\n','ActiveState=active\n','NRestarts=2\nNRestarts=2\n'):
            with self.subTest(duplicate=duplicate),patch.object(kit,'run',return_value=types.SimpleNamespace(returncode=0,stdout='LoadState=loaded\nActiveState=active\n'+duplicate)):
                self.assertEqual(kit.michi39_unit('kit-local'),{'status':'unconfirmed'})
    def test_michi39_unit_accepts_core_with_optional_missing(self):
        with patch.object(kit,'run',return_value=types.SimpleNamespace(returncode=0,stdout='LoadState=not-found\nActiveState=inactive\n')):
            result=kit.michi39_unit('xdg-desktop-portal-kde')
        self.assertEqual(result['status'],'ok');self.assertEqual(result['properties']['LoadState'],'not-found');self.assertEqual(result['properties']['ActiveState'],'inactive');self.assertEqual(result['properties']['NRestarts'],'unknown')



class Michi40Recovery(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        for obj,name,value in ((kit,'DATA',pathlib.Path(self.tmp.name)),(host,'DATA',pathlib.Path(self.tmp.name)),(host,'gui_busy',lambda:False),(kit,'flow_gui_free',lambda:True)):
            p=patch.object(obj,name,value);p.start();self.addCleanup(p.stop)
        self.head='a'*40;self.base='b'*40;self.digest='c'*64;self.nonce='d'*32;self.number=50
        self.branch='kit-local/pre2.36.'+str(kit.update_version_number(kit.UPDATE_VERSION)+1)
        self.raw=f'<<<KIT-PR-RECOVER {self.number} {self.head} {self.base} {self.digest} {self.nonce}>>>'
        self.bind(NEW)
        with contextlib.closing(kit.delivery_db()) as d,d:
            kit.michi40_tables(d)
            d.execute('INSERT INTO michi_pr(number,target,branch,head,base,digest,state) VALUES (?,?,?,?,?,?,?)',(self.number,OLD,self.branch,self.head,self.base,self.digest,'review'))
            d.execute('INSERT INTO michi21_build VALUES (?,?,?,?,?,?)',(self.head,OLD,self.branch,self.base,self.digest,'registered'))
            d.execute("INSERT INTO jobs(id,target,message,state) VALUES ('old-job',?,'old evidence','uncertain')",(OLD,))
    def bind(self,target):
        with contextlib.closing(host.db_open()) as d,d: host.handle(d,{'op':'bind','url':target})
    def rows(self,q,args=()):
        with contextlib.closing(kit.delivery_db()) as d: return d.execute(q,args).fetchall()
    def run_recovery(self,approve=True,verify=None):
        with patch.object(kit,'michi40_verify',side_effect=verify) as check,patch.object(kit,'timed_dialog',return_value=approve) as dialog:
            kit.michi40_recover(self.raw,NEW)
        return check,dialog
    def test_michi40_native_only_exact_grammar(self):
        self.assertTrue(kit.MICHI40_RECOVER_RE.fullmatch(self.raw));self.assertFalse(kit.allowed_request(self.raw));self.assertFalse(kit.allowed_request(kit.MICHI40_STATUS))
        with self.assertRaises(kit.KitError): kit.michi40_recover(self.raw,None)
        with contextlib.closing(host.db_open()) as d,d:
            for raw in (self.raw+'\nls',self.raw.replace(self.head,'a'*39),self.raw.replace('50','0',1)):
                with self.assertRaises(ValueError):host.handle(d,{'op':'submitBlock','url':NEW,'id':'op-'+str(uuid.uuid4()),'payload':raw})
            self.assertTrue(host.handle(d,{'op':'submitBlock','url':NEW,'id':'op-'+str(uuid.uuid4()),'payload':self.raw})['ok'])
    def test_michi40_atomic_recovery_and_no_replay(self):
        check,dialog=self.run_recovery();self.assertEqual(check.call_count,2);dialog.assert_called_once();self.assertEqual(dialog.call_args.kwargs['seconds'],30);self.assertTrue(dialog.call_args.kwargs['focus_required'])
        self.assertEqual(self.rows('SELECT target,state,merged FROM michi_pr'),[(NEW,'review','')]);self.assertEqual(self.rows('SELECT target,state FROM michi21_build'),[(NEW,'registered')]);self.assertEqual(self.rows('SELECT origin,target,state FROM michi40_recovery'),[(OLD,NEW,'completed')]);self.assertEqual(self.rows("SELECT target,state FROM jobs WHERE id='old-job'"),[(OLD,'uncertain')]);self.assertEqual(self.rows("SELECT target,state FROM jobs WHERE id=?",('recovery-completed-'+self.nonce,)),[(NEW,'pending')]);self.assertFalse(kit.michi_reviewed_update({'target':NEW,'commit':self.base},self.digest))
        with self.assertRaises(kit.KitError):self.run_recovery()
        self.assertEqual(len(self.rows('SELECT nonce FROM michi40_recovery')),1)
    def test_michi40_cancel_preserves_records_and_nonce(self):
        self.run_recovery(approve=False)
        self.assertEqual(self.rows('SELECT target FROM michi_pr'),[(OLD,)]);self.assertEqual(self.rows('SELECT state FROM michi40_recovery'),[('cancelled',)])
        with self.assertRaises(kit.KitError): self.run_recovery()
    def test_michi40_reject_other_project_and_uncertain(self):
        for sql,args in (("UPDATE michi_pr SET target=?",(OLD.replace('project-test','other-project'),)),("UPDATE michi_pr SET target=?,state='merging'",(OLD,)),("UPDATE michi_pr SET state='review'",())):
            with contextlib.closing(kit.delivery_db()) as d,d: d.execute(sql,args)
            if 'state=\'review\'' in sql:
                with contextlib.closing(kit.delivery_db()) as d,d: d.execute("INSERT INTO michi21_exec VALUES (?,?,?,?,?,'uncertain')",('t',OLD,self.head,'{}',0))
            with patch.object(kit,'michi40_verify') as verify,patch.object(kit,'timed_dialog') as dialog:
                with self.assertRaises(kit.KitError):kit.michi40_recover(self.raw,NEW)
                verify.assert_not_called();dialog.assert_not_called()
        self.assertEqual(self.rows('SELECT nonce FROM michi40_recovery'),[])
    def test_michi40_wrong_identity_no_dialog(self):
        with patch.object(kit,'michi40_verify') as verify,patch.object(kit,'timed_dialog') as dialog:
            with self.assertRaises(kit.KitError):kit.michi40_recover(self.raw.replace(self.digest,'e'*64),NEW)
            verify.assert_not_called();dialog.assert_not_called()
    def test_michi40_binding_epoch_changes_even_if_returned(self):
        def change(*args,**kwargs): self.bind(OLD);self.bind(NEW);return True
        with patch.object(kit,'michi40_verify'),patch.object(kit,'timed_dialog',side_effect=change):
            with self.assertRaises(kit.KitError):kit.michi40_recover(self.raw,NEW)
        self.assertEqual(self.rows('SELECT target FROM michi_pr'),[(OLD,)]);self.assertEqual(self.rows('SELECT state FROM michi40_recovery'),[('failed',)])
    def test_michi40_remote_change_after_dialog(self):
        with self.assertRaises(kit.KitError):self.run_recovery(verify=[None,kit.KitError('base changed')])
        self.assertEqual(self.rows('SELECT target FROM michi_pr'),[(OLD,)]);self.assertEqual(self.rows('SELECT state FROM michi40_recovery'),[('failed',)])
    def test_michi40_revision_in_flight_blocks(self):
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("INSERT INTO michi31_revisions VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",('g',OLD,self.number,self.branch,self.head,self.base,self.digest,'boot',0,0,'pushing',None,None))
        with self.assertRaises(kit.KitError):self.run_recovery()
        self.assertEqual(self.rows('SELECT nonce FROM michi40_recovery'),[])
    def test_michi40_status_is_project_scoped(self):
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute('INSERT INTO michi_pr(number,target,branch,head,base,digest,state) VALUES (?,?,?,?,?,?,?)',(51,OLD.replace('project-test','other-project'),self.branch,'e'*40,self.base,self.digest,'review'))
        with patch.object(kit,'queue_delivery') as queue:
            kit.michi40_status(NEW)
        msg=queue.call_args.args[2];self.assertIn(self.head,msg);self.assertNotIn('e'*40,msg);self.assertNotIn(OLD,msg);self.assertNotIn('other-project',msg);self.assertNotIn('old evidence',msg)
    def test_michi40_atomic_rollback_on_receipt_conflict(self):
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("INSERT INTO jobs(id,target,message,state) VALUES (?,?,?,'pending')",('recovery-completed-'+self.nonce,NEW,'conflict'))
        with self.assertRaises(sqlite3.IntegrityError):self.run_recovery()
        self.assertEqual(self.rows('SELECT target FROM michi_pr'),[(OLD,)]);self.assertEqual(self.rows('SELECT target FROM michi21_build'),[(OLD,)]);self.assertEqual(self.rows('SELECT state FROM michi40_recovery'),[('failed',)])


    def prepare_interrupted(self,nonce=None,target=NEW):
        nonce=nonce or self.nonce
        with contextlib.closing(kit.delivery_db()) as d,d:
            epoch=d.execute("SELECT value FROM settings WHERE key='michi40_binding_epoch'").fetchone()[0]
            d.execute("INSERT INTO michi40_recovery VALUES (?,?,?,?,?,?,?,?,'pending')",(nonce,self.number,self.head,self.base,self.digest,OLD,target,epoch))
        return '<<<KIT-PR-RECOVERY-RECONCILE '+nonce+'>>>'
    def reconcile(self,raw,target=NEW,approve=True,verify=None):
        with patch.object(kit,'michi40_verify',side_effect=verify) as check,patch.object(kit,'timed_dialog',return_value=approve) as dialog:
            kit.michi41_reconcile(raw,target)
        return check,dialog
    def test_michi41_reconcile_then_fresh_recovery(self):
        raw=self.prepare_interrupted()
        with self.assertRaises(kit.KitError): self.run_recovery()
        check,dialog=self.reconcile(raw)
        self.assertEqual(check.call_count,2);dialog.assert_called_once()
        self.assertTrue(dialog.call_args.kwargs['focus_required'])
        self.assertEqual(self.rows('SELECT target,state FROM michi_pr'),[(OLD,'review')])
        self.assertEqual(self.rows('SELECT target,state FROM michi21_build'),[(OLD,'registered')])
        self.assertEqual(self.rows('SELECT target,state FROM michi40_recovery'),[(NEW,'interrupted')])
        self.assertEqual(self.rows('SELECT target FROM michi41_reconciled'),[(NEW,)])
        self.assertEqual(self.rows("SELECT target,state FROM jobs WHERE id='old-job'"),[(OLD,'uncertain')])
        with self.assertRaises(kit.KitError): self.reconcile(raw)
        with self.assertRaises(kit.KitError): self.run_recovery()
        self.raw=self.raw.replace(self.nonce,'e'*32)
        self.run_recovery()
        self.assertEqual(self.rows('SELECT target FROM michi_pr'),[(NEW,)])
        self.assertEqual(self.rows('SELECT state FROM michi40_recovery ORDER BY rowid'),[('interrupted',),('completed',)])
    def test_michi41_reconcile_other_chat_same_project(self):
        raw=self.prepare_interrupted();third=NEW.replace('new-chat-1234','third-chat-1234')
        self.bind(third);self.reconcile(raw,third)
        self.assertEqual(self.rows('SELECT target,state FROM michi40_recovery'),[(NEW,'interrupted')])
        self.assertEqual(self.rows('SELECT target FROM michi41_reconciled'),[(third,)])
    def test_michi41_reject_other_project(self):
        raw=self.prepare_interrupted();third=NEW.replace('project-test','other-project')
        self.bind(third)
        with patch.object(kit,'michi40_verify') as check,patch.object(kit,'timed_dialog') as dialog:
            with self.assertRaises(kit.KitError): kit.michi41_reconcile(raw,third)
            check.assert_not_called();dialog.assert_not_called()
        self.assertEqual(self.rows('SELECT state FROM michi40_recovery'),[('pending',)])
    def test_michi41_cancel_and_remote_change(self):
        raw=self.prepare_interrupted();self.reconcile(raw,approve=False)
        with self.assertRaises(kit.KitError): self.reconcile(raw,verify=[None,kit.KitError('base changed')])
        self.assertEqual(self.rows('SELECT target FROM michi_pr'),[(OLD,)])
        self.assertEqual(self.rows('SELECT state FROM michi40_recovery'),[('pending',)])
    def test_michi41_binding_epoch_changed(self):
        raw=self.prepare_interrupted()
        def change(*args,**kw): self.bind(OLD);self.bind(NEW);return True
        with patch.object(kit,'michi40_verify'),patch.object(kit,'timed_dialog',side_effect=change):
            with self.assertRaises(kit.KitError): kit.michi41_reconcile(raw,NEW)
        self.assertEqual(self.rows('SELECT state FROM michi40_recovery'),[('pending',)])
    def test_michi41_receipt_conflict_rolls_back(self):
        raw=self.prepare_interrupted()
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("INSERT INTO jobs(id,target,message,state) VALUES (?,?,?,'pending')",('recovery-interrupted-'+self.nonce,NEW,'conflict'))
        with self.assertRaises(sqlite3.IntegrityError):self.reconcile(raw)
        self.assertEqual(self.rows('SELECT state FROM michi40_recovery'),[('pending',)])
        self.assertEqual(self.rows('SELECT target FROM michi_pr'),[(OLD,)])
    def test_michi41_completed_receipt_or_changed_owner_rejected(self):
        raw=self.prepare_interrupted()
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("INSERT INTO jobs(id,target,message,state) VALUES (?,?,?,'submitted')",('recovery-completed-'+self.nonce,NEW,'prior completion'))
        with patch.object(kit,'michi40_verify') as check,patch.object(kit,'timed_dialog') as dialog:
            with self.assertRaises(kit.KitError):kit.michi41_reconcile(raw,NEW)
            check.assert_not_called();dialog.assert_not_called()
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("DELETE FROM jobs WHERE id=?",('recovery-completed-'+self.nonce,))
            d.execute("UPDATE michi_pr SET target=?",(NEW,))
        with self.assertRaises(kit.KitError):self.reconcile(raw)
        self.assertEqual(self.rows('SELECT state FROM michi40_recovery'),[('pending',)])
    def test_michi41_active_lock_prevents_reconciliation(self):
        import fcntl
        raw=self.prepare_interrupted()
        with (kit.DATA/'auto-flow.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            with self.assertRaises(kit.KitError):self.reconcile(raw)
        self.assertEqual(self.rows('SELECT state FROM michi40_recovery'),[('pending',)])
    def test_michi41_status_scoped_and_native_grammar(self):
        raw=self.prepare_interrupted();third=NEW.replace('new-chat-1234','third-chat-1234');self.bind(third)
        with patch.object(kit,'queue_delivery') as queue:kit.michi40_status(third)
        msg=queue.call_args.args[2];self.assertIn('pending_reconciliation',msg);self.assertIn(self.nonce,msg);self.assertNotIn(OLD,msg);self.assertNotIn(NEW,msg)
        self.assertFalse(kit.allowed_request(raw));self.assertTrue(kit.MICHI41_RECONCILE_RE.fullmatch(raw))
        with contextlib.closing(host.db_open()) as d,d:
            for invalid in (raw+'\nls',raw.replace(self.nonce,'d'*31),raw.replace(self.nonce,'D'*32)):
                with self.assertRaises(ValueError):host.handle(d,{'op':'submitBlock','url':third,'id':'op-'+str(uuid.uuid4()),'payload':invalid})
            self.assertTrue(host.handle(d,{'op':'submitBlock','url':third,'id':'op-'+str(uuid.uuid4()),'payload':raw})['ok'])
    def test_michi41_other_target_pending_request_rejected(self):
        raw=self.prepare_interrupted();third=NEW.replace('new-chat-1234','third-chat-1234');self.bind(third)
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("INSERT INTO outgoing VALUES (?,?,?,'processing','test')",('op-test',NEW,'test'))
        with self.assertRaises(kit.KitError):self.reconcile(raw,third)
        self.assertEqual(self.rows('SELECT state FROM michi40_recovery'),[('pending',)])



class Michi42Reliability(unittest.TestCase):
    def test_session_refresh_stage_private(self):
        error=kit.KitError('SECRET RAW')
        with patch.object(kit,'michi22_session_guard'),patch.object(kit,'refresh_agents',side_effect=error):
            with self.assertRaises(kit.KitError) as cm: kit.start_session(target=NEW)
        msg=kit.michi22_session_failure(cm.exception)
        self.assertIn('SESSION_UNKNOWN',msg);self.assertIn('Etapa: refresh',msg);self.assertIn('KitError',msg);self.assertNotIn('SECRET RAW',msg)
    def test_session_plan_stage(self):
        with patch.object(kit,'michi22_session_guard'),patch.object(kit,'refresh_agents',return_value=(None,COMMIT)),patch.object(kit,'plan_today',side_effect=ValueError('private')):
            with self.assertRaises(ValueError) as cm: kit.start_session(target=NEW)
        msg=kit.michi22_session_failure(cm.exception)
        self.assertIn('Etapa: plan',msg);self.assertIn('ValueError',msg);self.assertNotIn('private',msg)
    def test_session_known_code_and_untrusted_stage(self):
        error=kit.OperationError('SESSION_BUSY','private');error.michi42_stage='private'
        msg=kit.michi22_session_failure(error)
        self.assertIn('SESSION_BUSY',msg);self.assertIn('Etapa: unknown',msg);self.assertNotIn('private',msg)
    def test_session_resume_stage_no_retry(self):
        with patch.object(kit,'michi22_session_guard'),patch.object(kit,'refresh_agents',return_value=(None,COMMIT)),patch.object(kit,'plan_today',return_value=('plan',{'ia-ag1':'continuar'})),patch.object(kit,'open_tabs',return_value={'ia-ag1'}),patch.object(kit,'michi18_plan_approved',return_value=True),patch.object(kit,'board',return_value=(False,[])),patch.object(kit,'michi22_session_dialog',return_value=(True,{})),patch.object(kit,'michi22_session_recheck'),patch.object(kit,'delivery_target',return_value=NEW),patch.object(kit,'michi18_resume_reviews',side_effect=RuntimeError('private')) as resume:
            with self.assertRaises(RuntimeError) as cm: kit.start_session(target=NEW)
            resume.assert_called_once()
        self.assertIn('Etapa: resume',kit.michi22_session_failure(cm.exception))
    def test_send_helper_stability_and_guards(self):
        import shutil
        if not shutil.which('node'): self.skipTest('node no disponible')
        js=kit.FIREFOX_FILES['content.js'];helper=js[js.index('function michi42_sendGuard('):js.index('async function deliver(m)')]
        mock=r"""const assert=require('node:assert/strict');
const p={},button={},other={};let ticks=0,mode='late',focused=true,body='expected',found=0,attachments=false,disabled=false;
const m={target:'chat',message:'expected'}, marker='marker';
const canonical=()=> 'chat', focusedEditor=()=>focused, composer=()=>p,busy=()=>false,editorDisabled=()=>disabled,hasAttachments=()=>attachments,norm=x=>x,text=()=>body,matchingUserCount=()=>found;
const sleep=async()=>{ticks++;if(mode==='lose'&&ticks===1)focused=false;if(mode==='marker'&&ticks===1)found=1;};
const sendButtons=()=>mode==='late'?(ticks>=32?[button]:[]):mode==='unstable'?[ticks%2?button:other]:mode==='multiple'?[button,other]:[button];
"""
        checks=r"""(async()=>{
let r=await michi42_waitSend(m,p,marker);assert.equal(r.button,button);assert.equal(ticks,33);
mode='unstable';ticks=0;r=await michi42_waitSend(m,p,marker);assert.equal(r.reason,'control');assert.equal(ticks,49);
mode='multiple';ticks=0;r=await michi42_waitSend(m,p,marker);assert.equal(r.reason,'control');
mode='lose';ticks=0;r=await michi42_waitSend(m,p,marker);assert.equal(r.reason,'context');assert.equal(ticks,1);focused=true;
mode='marker';ticks=0;r=await michi42_waitSend(m,p,marker);assert.equal(r.reason,'marker');found=0;
body='wrong';assert.equal((await michi42_waitSend(m,p,marker)).reason,'draft');body='expected';
attachments=true;assert.equal((await michi42_waitSend(m,p,marker)).reason,'context');attachments=false;
disabled=true;assert.equal((await michi42_waitSend(m,p,marker)).reason,'context');
})().catch(e=>{console.error(e);process.exitCode=1;});"""
        subprocess.run(['node','-e',mock+helper+checks],check=True,timeout=15)
    def test_send_exactly_one_click_and_conservative_exception(self):
        js=kit.FIREFOX_FILES['content.js']; body=js[js.index('async function deliver(m)'):js.index('// Autocopy is deliberately restricted')]
        self.assertEqual(body.count('button.click()'),1)
        self.assertIn('clicked=true;',body);self.assertIn('POSTCLICK error',body);self.assertIn('PRECLICK error',body)
        self.assertIn('no repetir automáticamente',body)


class Michi43Continuity(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        data=pathlib.Path(self.tmp.name)
        for mod,key,value in ((kit,'DATA',data),(host,'DATA',data),(kit,'log',lambda *a:None)):
            p=patch.object(mod,key,value);p.start();self.addCleanup(p.stop)
        self.bind(NEW)
        with patch.object(kit,'timed_dialog',return_value=True): kit.michi43_start(NEW)
        self.ident=self.rows('SELECT id FROM michi43_session')[0][0]
    def bind(self,target):
        with contextlib.closing(host.db_open()) as d,d:host.handle(d,{'op':'bind','url':target})
    def rows(self,q,args=()):
        with contextlib.closing(kit.delivery_db()) as d:return d.execute(q,args).fetchall()
    def test_new_rows_and_state_only(self):
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("INSERT INTO outgoing VALUES (?,?,?,'pending','')",('op-x',NEW,'SECRET_PAYLOAD'))
            d.execute("UPDATE outgoing SET state='processed',payload='' WHERE id='op-x'")
            d.execute("INSERT INTO jobs(id,target,message,state) VALUES (?,?,?,'pending')",('receipt-x',NEW,'SECRET_RECEIPT'))
            d.execute("UPDATE jobs SET state='submitted' WHERE id='receipt-x'")
        rows=self.rows('SELECT * FROM michi43_event ORDER BY id');self.assertIn(('request','op-x','processed'),[r[:3] for r in rows]);self.assertIn(('receipt','receipt-x','submitted'),[r[:3] for r in rows]);self.assertNotIn('SECRET',str(rows))
    def test_scope_and_no_new_session_on_rebind(self):
        self.bind(OLD)
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("INSERT INTO jobs(id,target,message,state) VALUES (?,?,?,'pending')",('other',OLD,'secret'))
            self.assertEqual(kit.michi43_status_data(d,OLD),{'state':'held_other_chat'})
        with patch.object(kit,'timed_dialog') as dialog:
            with self.assertRaises(kit.KitError):kit.michi43_start(OLD)
            dialog.assert_not_called()
        self.assertEqual(self.rows("SELECT id FROM michi43_event WHERE id='other'"),[])
        self.bind(NEW);self.assertEqual(self.rows('SELECT id FROM michi43_session'),[(self.ident,)])
    def test_cap_signals_gap_without_blocking_operations(self):
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.executemany("INSERT INTO jobs(id,target,message,state) VALUES (?,?,?,'pending')",((f'j-{i}',NEW,'x') for i in range(2050)))
        self.assertEqual(self.rows('SELECT count(*) FROM michi43_event'),[(2048,)])
        self.assertEqual(self.rows('SELECT overflow FROM michi43_session'),[(1,)])
        self.assertEqual(self.rows("SELECT count(*) FROM jobs WHERE id GLOB 'j-*'"),[(2050,)])
    def test_close_requires_document_and_no_uncertain(self):
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("UPDATE jobs SET state='uncertain'")
        with patch.object(kit,'michi43_documented') as check:
            with self.assertRaises(kit.KitError):kit.michi43_end(NEW,self.ident,COMMIT)
            check.assert_not_called()
        with contextlib.closing(kit.delivery_db()) as d,d:d.execute("UPDATE jobs SET state='submitted'")
        with patch.object(kit,'refresh_agents',return_value=(None,COMMIT)),patch.object(kit,'blob',return_value='missing'),patch.object(kit,'timed_dialog') as dialog:
            with self.assertRaises(kit.KitError):kit.michi43_end(NEW,self.ident,COMMIT)
            dialog.assert_not_called()
        self.assertEqual(self.rows('SELECT id FROM michi43_session'),[(self.ident,)])
    def test_close_preserves_original_jobs_and_requests(self):
        raw='<<<KIT-CONTINUITY-END '+self.ident+' '+COMMIT+'>>>'
        with contextlib.closing(kit.delivery_db()) as d,d:
            d.execute("UPDATE jobs SET state='submitted'")
            d.execute("INSERT INTO outgoing VALUES (?,?,?,'processing','')",('op-end',NEW,raw))
        with patch.object(kit,'refresh_agents',return_value=(None,COMMIT)),patch.object(kit,'blob',return_value='Continuity-Session: '+self.ident+'\n'),patch.object(kit,'timed_dialog',return_value=True):kit.michi43_end(NEW,self.ident,COMMIT)
        self.assertEqual(self.rows('SELECT * FROM michi43_event'),[]);self.assertEqual(self.rows('SELECT * FROM michi43_session'),[])
        self.assertEqual(self.rows('SELECT id FROM jobs ORDER BY id'),[('continuity-end-'+self.ident,),('continuity-start-'+self.ident,)])
        self.assertEqual(self.rows('SELECT id,state FROM outgoing'),[('op-end','processing')])
    def test_close_epoch_change_preserves_context(self):
        with contextlib.closing(kit.delivery_db()) as d,d:d.execute("UPDATE jobs SET state='submitted'")
        def rebind(*a,**kw):self.bind(OLD);self.bind(NEW);return True
        with patch.object(kit,'michi43_documented'),patch.object(kit,'timed_dialog',side_effect=rebind):
            with self.assertRaises(kit.KitError):kit.michi43_end(NEW,self.ident,COMMIT)
        self.assertEqual(self.rows('SELECT id FROM michi43_session'),[(self.ident,)])
    def test_native_grammar(self):
        raw='<<<KIT-CONTINUITY-END '+self.ident+' '+COMMIT+'>>>'
        self.assertTrue(kit.michi43_request(raw));self.assertFalse(kit.allowed_request(raw));self.assertFalse(kit.michi43_request(raw+'\nls'))
        with contextlib.closing(host.db_open()) as d,d:
            with self.assertRaises(ValueError):host.handle(d,{'op':'submitBlock','url':NEW,'id':'op-'+str(uuid.uuid4()),'payload':raw+'\nls'})
            self.assertTrue(host.handle(d,{'op':'submitBlock','url':NEW,'id':'op-'+str(uuid.uuid4()),'payload':raw})['ok'])



class Michi44Checkpoint(unittest.TestCase):
    setUp=Michi43Continuity.setUp
    bind=Michi43Continuity.bind
    rows=Michi43Continuity.rows
    def checkpoint(self,notes='Datos de prueba'):
        return kit.michi44_save(NEW,json.dumps({'objective':'Continuar .44','next':'Verificar estado','notes':notes}))
    def clear_queue(self):
        with contextlib.closing(kit.delivery_db()) as d,d:d.execute("UPDATE jobs SET state='submitted' WHERE state='pending'")
    def test_checkpoint_replaces_and_is_idempotent(self):
        a=self.checkpoint();b=self.checkpoint();c=self.checkpoint('Cambio')
        self.assertEqual(a,b);self.assertEqual(c['revision'],2);self.assertNotEqual(c['sha256'],a['sha256']);self.assertEqual(self.rows('SELECT count(*) FROM michi44_checkpoint'),[(1,)])
        self.bind(OLD)
        with self.assertRaises(kit.KitError):kit.michi44_save(OLD,'{"objective":"a","next":"b","notes":"c"}')
    def test_checkpoint_bounds_and_grammar(self):
        for raw in ('{"objective":"x","next":"y","notes":"<<<KIT-TEST>>>"}', '{"objective":"x","objective":"y","next":"z","notes":""}',json.dumps({'objective':'x','next':'y','notes':'é'*3000}),'{"objective":"x","next":"y","notes":"ghp_abc123"}'):
            with self.assertRaises((kit.KitError,ValueError)):kit.michi44_save(NEW,raw)
        self.assertEqual(self.rows('SELECT * FROM michi44_checkpoint'),[])
        cmd='<<<KIT-CONTINUITY-CHECKPOINT {"objective":"x","next":"y","notes":""}>>>'
        self.assertTrue(kit.michi44_request(cmd));self.assertFalse(kit.allowed_request(cmd));self.assertFalse(kit.michi44_request(cmd+'\nls'))
        with contextlib.closing(host.db_open()) as d,d:self.assertTrue(host.handle(d,{'op':'submitBlock','url':NEW,'id':'op-'+str(uuid.uuid4()),'payload':cmd})['ok'])
    def test_restore_same_project_no_owner_transfer_and_scrub(self):
        cp=self.checkpoint('Nota temporal');self.clear_queue();self.bind(OLD)
        with contextlib.closing(kit.delivery_db()) as d,d:
            self.assertEqual(kit.michi43_status_data(d,OLD)['checkpoint']['sha256'],cp['sha256'])
        with patch.object(kit,'timed_dialog',return_value=True) as dialog:
            ident=kit.michi44_restore(OLD,self.ident,cp['sha256']);self.assertEqual(dialog.call_args.kwargs['seconds'],30)
        self.assertEqual(self.rows('SELECT target FROM michi43_session'),[(NEW,)])
        self.assertIn('Nota temporal',self.rows('SELECT message FROM jobs WHERE id=?',(ident,))[0][0])
        self.assertEqual(self.rows('SELECT count(*) FROM michi44_delivery'),[(1,)])
        with contextlib.closing(kit.delivery_db()) as d,d:d.execute("UPDATE jobs SET state='uncertain' WHERE id=?",(ident,))
        self.assertIn('Nota temporal',self.rows('SELECT message FROM jobs WHERE id=?',(ident,))[0][0])
        self.bind(NEW)
        with self.assertRaises(kit.KitError):kit.michi43_end(NEW,self.ident,COMMIT)
        with contextlib.closing(kit.delivery_db()) as d,d:d.execute("UPDATE jobs SET state='submitted' WHERE id=?",(ident,))
        self.assertNotIn('Nota temporal',self.rows('SELECT message FROM jobs WHERE id=?',(ident,))[0][0]);self.assertEqual(self.rows('SELECT * FROM michi44_delivery'),[])
    def test_restore_wrong_project_hash_and_changed_epoch(self):
        cp=self.checkpoint();self.clear_queue();self.bind(OLD.replace('/g/','/g/different-'))
        with self.assertRaises(kit.KitError):kit.michi44_restore(OLD.replace('/g/','/g/different-'),self.ident,cp['sha256'])
        self.bind(OLD)
        with self.assertRaises(kit.KitError):kit.michi44_restore(OLD,self.ident,'f'*64)
        def rebind(*a,**kw):self.bind(NEW);self.bind(OLD);return True
        with patch.object(kit,'timed_dialog',side_effect=rebind):
            with self.assertRaises(kit.KitError):kit.michi44_restore(OLD,self.ident,cp['sha256'])
        self.assertEqual(self.rows('SELECT * FROM michi44_delivery'),[])
    def test_checkpoint_close_preserves_operational_history(self):
        self.checkpoint();self.clear_queue()
        with patch.object(kit,'refresh_agents',return_value=(None,COMMIT)),patch.object(kit,'blob',return_value='Continuity-Session: '+self.ident+'\n'),patch.object(kit,'timed_dialog',return_value=True):kit.michi43_end(NEW,self.ident,COMMIT)
        self.assertEqual(self.rows('SELECT * FROM michi44_checkpoint'),[]);self.assertEqual(self.rows('SELECT * FROM michi43_session'),[]);self.assertTrue(self.rows("SELECT id FROM jobs WHERE id GLOB 'continuity-checkpoint-*'"))



class Michi45Progress(unittest.TestCase):
    setUp=Michi43Continuity.setUp
    bind=Michi43Continuity.bind
    rows=Michi43Continuity.rows
    def checkpoint(self,notes='a'):
        cp=kit.michi44_save(NEW,json.dumps({'objective':'Continuar','next':'Verificar','notes':notes}))
        self.clear();return cp
    def clear(self):
        with contextlib.closing(kit.delivery_db()) as d,d:d.execute("UPDATE jobs SET state='submitted' WHERE state='pending'")
    def job(self,id_,state='uncertain',target=NEW):
        with contextlib.closing(kit.delivery_db()) as d,d:d.execute('INSERT INTO jobs(id,target,message,state) VALUES (?,?,?,?)',(id_,target,'original',state))
    def test_restore_ignores_only_exact_aux_text(self):
        cp=self.checkpoint();aux='poll-error-'+'a'*32;self.job(aux)
        self.job('michi-query-'+'b'*32,'blocked')
        ident=kit.michi44_restore(NEW,self.ident,cp['sha256'])
        self.assertEqual(self.rows('SELECT state,message FROM jobs WHERE id=?',(aux,)),[('uncertain','original')]);self.assertTrue(ident)
    def test_restore_rejects_ordinary_and_pending_and_claimed(self):
        cp=self.checkpoint()
        for id_,state,target,code in [('poll-error-typo','uncertain',NEW,'DELIVERY_UNRESOLVED'),('poll-error-'+'b'*32,'pending',NEW,'DELIVERY_PENDING'),('ordinary','claimed',OLD,'DELIVERY_CLAIMED')]:
            self.job(id_,state,target)
            with self.assertRaises(kit.Michi45Error) as e:kit.michi44_restore(NEW,self.ident,cp['sha256'])
            self.assertEqual(e.exception.code,code)
            with contextlib.closing(kit.delivery_db()) as d,d:d.execute("UPDATE jobs SET state='cancelled' WHERE id=?",(id_,))
    def test_restore_mismatch_code_and_status(self):
        cp=self.checkpoint()
        with self.assertRaises(kit.Michi45Error) as e:kit.michi44_restore(NEW,self.ident,'f'*64)
        self.assertEqual(e.exception.code,'CHECKPOINT_MISMATCH')
        with contextlib.closing(kit.delivery_db()) as d,d:self.assertEqual(kit.michi43_status_data(d,NEW)['restore_gate'],'READY')
    def test_watch_one_shot_and_no_rearm_same_checkpoint(self):
        self.checkpoint();kit.michi45_watch_arm(NEW);self.clear()
        t=self.rows('SELECT armed FROM michi45_watch')[0][0]
        with patch.object(kit,'michi13_guard',return_value=None):
            for delta in range(1,181,20):
                with contextlib.closing(kit.delivery_db()) as d,d:
                    epoch=d.execute("SELECT value FROM settings WHERE key='michi40_binding_epoch'").fetchone()[0]
                    d.execute('INSERT OR REPLACE INTO michi46_probe VALUES (?,?,?,?,?)',(self.ident,epoch,'no_block',3,t+delta))
                self.assertIsNone(kit.michi45_watch_tick(t+delta))
            self.assertIsNone(kit.michi45_watch_tick(t+180));self.assertTrue(kit.michi45_watch_tick(t+181));self.assertIsNone(kit.michi45_watch_tick(t+400))
        self.assertEqual(self.rows('SELECT state FROM michi45_watch'),[('notified',)])
        with self.assertRaises(kit.Michi45Error):kit.michi45_watch_arm(NEW)
    def test_watch_busy_binding_expiry_and_close(self):
        self.checkpoint();kit.michi45_watch_arm(NEW);self.clear()
        t=self.rows('SELECT armed FROM michi45_watch')[0][0]
        self.job('ordinary','pending')
        with patch.object(kit,'michi13_guard',return_value=None):
            self.assertIsNone(kit.michi45_watch_tick(t+200));self.assertEqual(self.rows('SELECT quiet FROM michi45_watch'),[(None,)])
            self.clear();self.assertIsNone(kit.michi45_watch_tick(t+201));self.bind(OLD);self.assertIsNone(kit.michi45_watch_tick(t+500))
        self.assertEqual(self.rows('SELECT state FROM michi45_watch'),[('revoked',)])
        self.bind(NEW);self.checkpoint('b');kit.michi45_watch_arm(NEW);self.clear()
        t=self.rows('SELECT expires FROM michi45_watch')[0][0];self.assertIsNone(kit.michi45_watch_tick(t+1));self.assertEqual(self.rows('SELECT state FROM michi45_watch'),[('revoked',)])
        with patch.object(kit,'refresh_agents',return_value=(None,COMMIT)),patch.object(kit,'blob',return_value='Continuity-Session: '+self.ident+'\n'),patch.object(kit,'timed_dialog',return_value=True):kit.michi43_end(NEW,self.ident,COMMIT)
        self.assertEqual(self.rows('SELECT * FROM michi45_watch'),[])
    def test_watch_revocation_and_budget(self):
        for n in range(3):
            self.checkpoint(str(n));kit.michi45_watch_arm(NEW);self.clear()
            with contextlib.closing(kit.delivery_db()) as d,d:kit.michi45_revoke(d)
        self.checkpoint('four')
        with self.assertRaises(kit.Michi45Error):kit.michi45_watch_arm(NEW)


class Michi46Handoff(unittest.TestCase):
    setUp=Michi43Continuity.setUp
    bind=Michi43Continuity.bind
    rows=Michi43Continuity.rows
    def clear(self):
        with contextlib.closing(kit.delivery_db()) as d,d:d.execute("UPDATE jobs SET state='submitted' WHERE state='pending'")
    def checkpoint(self,notes='a'):
        cp=kit.michi44_save(NEW,json.dumps({'objective':'Continuar','next':'Verificar','notes':notes}));self.clear();return cp
    def prepare(self,cp,reason='preventive'):
        raw='<<<KIT-CONTINUITY-PREPARE '+self.ident+' '+cp['sha256']+' '+reason+'>>>'
        with patch.object(kit,'michi13_guard',return_value=None):return kit.michi46_prepare(NEW,self.ident,cp['sha256'],reason,raw)
    def test_prepare_metadata_and_no_transfer(self):
        cp=self.checkpoint();p=self.prepare(cp);self.clear();p2=self.prepare(cp);self.assertEqual(p,p2)
        self.assertEqual(self.rows('SELECT target FROM michi43_session'),[(NEW,)])
        with contextlib.closing(kit.delivery_db()) as d,d:self.assertEqual(kit.michi46_meta(d,NEW,self.ident)['handoff']['nonce'],p['nonce'])
        self.clear();self.checkpoint('changed')
        with contextlib.closing(kit.delivery_db()) as d,d:self.assertEqual(kit.michi46_meta(d,NEW,self.ident)['handoff']['state'],'not_prepared')
    def test_prepare_rejects_uncertain_outgoing(self):
        cp=self.checkpoint()
        with contextlib.closing(kit.delivery_db()) as d,d:d.execute("INSERT INTO outgoing VALUES (?,?,?,'uncertain','')",('op-test',NEW,''))
        with self.assertRaises(kit.Michi45Error) as e:self.prepare(cp)
        self.assertEqual(e.exception.code,'REQUEST_UNRESOLVED');self.assertEqual(self.rows('SELECT * FROM michi46_plan'),[])
    def test_prepare_rejects_auxiliary_uncertain(self):
        cp=self.checkpoint()
        with contextlib.closing(kit.delivery_db()) as d,d:d.execute("INSERT INTO jobs(id,target,message,state) VALUES (?,?,?,'uncertain')",('poll-error-'+'a'*32,NEW,'old'))
        with self.assertRaises(kit.Michi45Error) as e:self.prepare(cp)
        self.assertEqual(e.exception.code,'DELIVERY_UNRESOLVED')
    def test_probe_owner_only_fixed_codes(self):
        with contextlib.closing(host.db_open()) as d,d:
            self.assertFalse(host.handle(d,{'op':'continuityObserve','url':NEW,'code':'secret','turns':1})['ok'])
            self.assertTrue(host.handle(d,{'op':'continuityObserve','url':NEW,'code':'unarmed','turns':7})['stored'])
        with contextlib.closing(kit.delivery_db()) as d,d:self.assertEqual(kit.michi46_meta(d,NEW,self.ident)['browser']['state'],'unarmed')
        self.bind(OLD)
        with contextlib.closing(host.db_open()) as d,d:self.assertFalse(host.handle(d,{'op':'continuityObserve','url':OLD,'code':'armed','turns':9})['stored'])
        self.bind(NEW)
        with contextlib.closing(kit.delivery_db()) as d,d:self.assertEqual(kit.michi46_meta(d,NEW,self.ident)['browser']['state'],'unknown')
    def test_prepare_expiry_and_close(self):
        cp=self.checkpoint();p=self.prepare(cp);self.clear()
        with patch.object(kit.time,'time',return_value=p['expires']+1),contextlib.closing(kit.delivery_db()) as d,d:self.assertEqual(kit.michi46_meta(d,NEW,self.ident)['handoff']['state'],'not_prepared')
        with patch.object(kit,'refresh_agents',return_value=(None,COMMIT)),patch.object(kit,'blob',return_value='Continuity-Session: '+self.ident+'\n'),patch.object(kit,'timed_dialog',return_value=True):kit.michi43_end(NEW,self.ident,COMMIT)
        self.assertEqual(self.rows('SELECT * FROM michi46_plan'),[]);self.assertEqual(self.rows('SELECT * FROM michi46_probe'),[])
    def test_prepare_grammar_native_only(self):
        cp=self.checkpoint();raw='<<<KIT-CONTINUITY-PREPARE '+self.ident+' '+cp['sha256']+' context-reported>>>'
        self.assertTrue(kit.michi44_request(raw));self.assertFalse(kit.allowed_request(raw));self.assertFalse(kit.michi44_request(raw.replace('context-reported','usage-limit')))
        with contextlib.closing(host.db_open()) as d,d:self.assertTrue(host.handle(d,{'op':'submitBlock','url':NEW,'id':'op-'+str(uuid.uuid4()),'payload':raw})['ok'])


class Michi47Opening(unittest.TestCase):
    setUp=Michi43Continuity.setUp
    bind=Michi43Continuity.bind
    rows=Michi43Continuity.rows
    clear=Michi46Handoff.clear
    checkpoint=Michi46Handoff.checkpoint
    prepare=Michi46Handoff.prepare
    def plan(self):
        cp=self.checkpoint();p=self.prepare(cp);self.clear()
        raw='<<<KIT-CONTINUITY-OPEN '+self.ident+' '+p['nonce']+'>>>'
        with patch.object(kit,'michi13_guard',return_value=None):kit.michi47_open(NEW,self.ident,p['nonce'],raw)
        return p,raw
    def browser(self,op,p,**kw):
        with contextlib.closing(host.db_open()) as d,d:
            return host.handle(d,dict(op=op,url=NEW,nonce=p['nonce'],**kw))
    def claim(self,p):
        with patch.object(host,'gui_busy',return_value=False),patch.object(host,'doctor_active',return_value=False):
            return self.browser('continuityOpenClaim',p)
    def destination(self):return NEW.rsplit('/c/',1)[0]+'/c/new-continuity-47'
    def test_one_shot_and_no_early_transfer(self):
        p,raw=self.plan();self.assertTrue(self.claim(p)['ok']);self.assertFalse(self.claim(p)['ok'])
        self.assertEqual(self.rows('SELECT target FROM michi43_session'),[(NEW,)])
        self.assertFalse(self.browser('continuityOpenResult',p,code='UNKNOWN')['ok'])
        with self.assertRaises(kit.Michi45Error):kit.michi47_open(NEW,self.ident,p['nonce'],raw)
    def test_transfer_atomic_context_and_epoch(self):
        p,raw=self.plan();old=self.rows("SELECT value FROM settings WHERE key='michi40_binding_epoch'")
        self.assertTrue(self.claim(p)['ok']);dest=self.destination()
        self.assertTrue(self.browser('continuityOpenResult',p,code='VERIFIED',dest=dest)['ok'])
        with patch.object(kit,'michi13_guard',return_value=None):kit.michi47_tick()
        self.assertEqual(self.rows('SELECT id,target FROM michi43_session'),[(self.ident,dest)])
        self.assertEqual(self.rows("SELECT value FROM settings WHERE key='target'"),[(dest,)])
        self.assertNotEqual(self.rows("SELECT value FROM settings WHERE key='michi40_binding_epoch'"),old)
        self.assertEqual(self.rows('SELECT state FROM michi47_open'),[('transferred',)])
        self.assertEqual(self.rows('SELECT count(*) FROM michi44_delivery'),[(1,)])
        self.assertEqual(self.rows("SELECT target FROM jobs WHERE id LIKE 'continuity-context-%'"),[(dest,)])
        message=self.rows("SELECT message FROM jobs WHERE id LIKE 'continuity-context-%'")[0][0]
        self.assertIn('<<<KIT-CONTINUITY-STATUS>>>',message)
        self.assertIn('bloque de código Markdown independiente',message)
        self.assertEqual(self.rows("SELECT count(*) FROM michi46_plan"),[(0,)])
        kit.michi47_tick();self.assertEqual(self.rows('SELECT count(*) FROM michi44_delivery'),[(1,)])
    def test_wrong_project_and_old_destination(self):
        p,_=self.plan();self.assertTrue(self.claim(p)['ok'])
        self.assertFalse(self.browser('continuityOpenResult',p,code='VERIFIED',dest='https://chatgpt.com/g/other/c/abcdefgh')['ok'])
        dest=self.destination()
        with contextlib.closing(kit.delivery_db()) as d,d:d.execute("INSERT INTO jobs(id,target,message,state) VALUES ('historic',?,'old','submitted')",(dest,))
        self.assertTrue(self.browser('continuityOpenResult',p,code='VERIFIED',dest=dest)['ok'])
        with patch.object(kit,'michi13_guard',return_value=None):kit.michi47_tick()
        self.assertEqual(self.rows('SELECT target FROM michi43_session'),[(NEW,)])
        self.assertEqual(self.rows('SELECT state,code FROM michi47_open'),[('stopped','DESTINATION_NOT_FRESH')])
    def test_uncertain_after_candidate_blocks_commit(self):
        p,_=self.plan();self.assertTrue(self.claim(p)['ok']);self.assertTrue(self.browser('continuityOpenResult',p,code='VERIFIED',dest=self.destination())['ok'])
        with contextlib.closing(kit.delivery_db()) as d,d:d.execute("INSERT INTO outgoing VALUES ('late',?,'','uncertain','')",(NEW,))
        with patch.object(kit,'michi13_guard',return_value=None):kit.michi47_tick()
        self.assertEqual(self.rows('SELECT target FROM michi43_session'),[(NEW,)])
        self.assertEqual(self.rows('SELECT state,code FROM michi47_open'),[('stopped','REQUEST_UNRESOLVED')])
    def test_expiry_no_retry(self):
        p,_=self.plan();self.assertTrue(self.claim(p)['ok']);kit.michi47_tick(now=p['expires']+1)
        self.assertEqual(self.rows('SELECT state,code FROM michi47_open'),[('stopped','OPEN_EXPIRED')])
        self.assertFalse(self.claim(p).get('active',False));self.assertEqual(self.rows('SELECT target FROM michi43_session'),[(NEW,)])
    def test_rebind_revokes_and_retains_other_jobs(self):
        p,_=self.plan();self.assertTrue(self.claim(p)['ok']);self.bind(OLD);kit.michi47_tick()
        self.assertEqual(self.rows('SELECT state,code FROM michi47_open'),[('cancelled','BINDING_CHANGED')]);self.assertEqual(self.rows('SELECT target FROM michi43_session'),[(NEW,)])
    def test_confirmed_reload_does_not_block_open(self):
        with contextlib.closing(kit.delivery_db()) as d,d:d.execute("INSERT OR REPLACE INTO settings VALUES ('reload_pending',?)",(json.dumps({'state':'confirmed'}),))
        p,_=self.plan();self.assertTrue(self.claim(p)['ok'])
        with contextlib.closing(kit.delivery_db()) as d,d:d.execute("UPDATE settings SET value=? WHERE key='reload_pending'",(json.dumps({'state':'claimed'}),))
        self.assertFalse(self.browser('continuityOpenPermit',p)['ok'])
    def test_grammar_native_only(self):
        cp=self.checkpoint();p=self.prepare(cp);self.clear()
        raw='<<<KIT-CONTINUITY-OPEN '+self.ident+' '+p['nonce']+'>>>'
        self.assertTrue(kit.michi44_request(raw));self.assertFalse(kit.allowed_request(raw))
        with contextlib.closing(host.db_open()) as d,d:self.assertTrue(host.handle(d,{'op':'submitBlock','url':NEW,'id':'op-'+str(uuid.uuid4()),'payload':raw})['ok'])


class Michi48Opening(unittest.TestCase):
    setUp=Michi43Continuity.setUp
    bind=Michi43Continuity.bind
    rows=Michi43Continuity.rows
    clear=Michi46Handoff.clear
    checkpoint=Michi46Handoff.checkpoint
    prepare=Michi46Handoff.prepare
    plan=Michi47Opening.plan
    claim=Michi47Opening.claim
    browser=Michi47Opening.browser
    def meta(self):
        with contextlib.closing(kit.delivery_db()) as d,d:return kit.michi46_meta(d,NEW,self.ident)['handoff']
    def current_cp(self,p):return {'sha256':p['sha256']}
    def test_consumed_plan_not_prepared_and_new_nonce(self):
        p,raw=self.plan();self.assertEqual(self.meta(),{'state':'in_use'});self.assertTrue(self.claim(p)['ok'])
        self.assertTrue(self.browser('continuityOpenResult',p,code='SOURCE_EDITOR')['ok'])
        kit.michi47_tick();self.assertEqual(self.meta(),{'state':'consumed'});self.clear()
        with self.assertRaises(kit.Michi45Error):kit.michi47_open(NEW,self.ident,p['nonce'],raw)
        p2=self.prepare(self.current_cp(p));self.assertNotEqual(p['nonce'],p2['nonce']);self.assertEqual(self.meta()['state'],'prepared');self.clear()
        with self.assertRaises(kit.Michi45Error):kit.michi47_open(NEW,self.ident,p['nonce'],raw)
        self.assertEqual(self.rows('SELECT target FROM michi43_session'),[(NEW,)])
    def test_no_reprepare_while_open(self):
        p,_=self.plan()
        with self.assertRaises(kit.Michi45Error) as e:self.prepare(self.current_cp(p))
        self.assertEqual(e.exception.code,'OPEN_ALREADY_ATTEMPTED')
        self.assertEqual(self.meta(),{'state':'in_use'})
    def test_precise_landing_failure(self):
        p,_=self.plan();self.assertTrue(self.claim(p)['ok'])
        self.assertFalse(self.browser('continuityOpenResult',p,code='arbitrary-text')['ok'])
        self.assertTrue(self.browser('continuityOpenResult',p,code='LANDING_HAS_TURNS')['ok'])
        kit.michi47_tick();self.assertEqual(self.rows('SELECT state,code FROM michi47_open'),[('stopped','LANDING_HAS_TURNS')]);self.assertEqual(self.meta(),{'state':'consumed'})
        self.assertEqual(self.rows('SELECT target FROM michi43_session'),[(NEW,)])
    def test_expired_consumed_plan_stays_unusable(self):
        p,_=self.plan();self.assertTrue(self.claim(p)['ok']);kit.michi47_tick(now=p['expires']+1)
        self.assertEqual(self.meta(),{'state':'consumed'});self.clear()
        p2=self.prepare(self.current_cp(p));self.assertNotEqual(p['nonce'],p2['nonce'])


class Michi49Composer(unittest.TestCase):
    setUp=Michi43Continuity.setUp
    bind=Michi43Continuity.bind
    rows=Michi43Continuity.rows
    clear=Michi46Handoff.clear
    checkpoint=Michi46Handoff.checkpoint
    prepare=Michi46Handoff.prepare
    claim=Michi47Opening.claim
    browser=Michi47Opening.browser
    def plan(self,reason='composer-probe'):
        cp=self.checkpoint();p=self.prepare(cp,reason);self.clear()
        raw='<<<KIT-CONTINUITY-OPEN '+self.ident+' '+p['nonce']+'>>>'
        with patch.object(kit,'michi13_guard',return_value=None):kit.michi47_open(NEW,self.ident,p['nonce'],raw)
        return p
    def diag(self):return dict.fromkeys(('editors', 'exact', 'field', 'modern', 'markdown', 'textbox', 'textarea', 'disabled', 'fieldsets', 'field_root', 'layout_root', 'scoped', 'controls', 'attach', 'dictate', 'voice', 'send', 'send_enabled', 'selected', 'selected_disabled'),0)
    def test_read_only_probe_no_transfer(self):
        p=self.plan();self.assertTrue(self.claim(p)['ok'])
        self.assertTrue(self.browser('continuityOpenPoll',p)['probeOnly'])
        self.assertFalse(self.browser('continuityOpenResult',p,code='VERIFIED',dest=NEW.rsplit('/c/',1)[0]+'/c/new-continuity-49')['ok'])
        self.assertTrue(self.browser('continuityOpenResult',p,code='COMPOSER_DIAG',diagnostic=self.diag())['ok'])
        kit.michi47_tick()
        self.assertEqual(self.rows('SELECT target FROM michi43_session'),[(NEW,)])
        self.assertEqual(self.rows('SELECT count(*) FROM michi44_delivery'),[(0,)])
        self.assertEqual(self.rows('SELECT state FROM michi47_open'),[('stopped',)])
        with contextlib.closing(kit.delivery_db()) as d,d:
            result=kit.michi47_meta(d,NEW,self.ident);self.assertEqual(result['diagnostic'],self.diag());self.assertEqual(result['code'],'COMPOSER_DIAG')
        self.assertEqual(len(self.rows("SELECT id FROM jobs WHERE message LIKE 'Michi Composer:%'")),1)
    def test_reject_extra_values_and_replay(self):
        p=self.plan();self.assertTrue(self.claim(p)['ok'])
        for bad in ({**self.diag(),'extra':'draft'}, {**self.diag(),'editors':True}, {**self.diag(),'editors':33}, {**self.diag(),'selected':2}, {**self.diag(),'editors':'1'}):
            self.assertFalse(self.browser('continuityOpenResult',p,code='COMPOSER_DIAG',diagnostic=bad)['ok'])
        self.assertTrue(self.browser('continuityOpenResult',p,code='COMPOSER_DIAG',diagnostic=self.diag())['ok'])
        self.assertFalse(self.browser('continuityOpenResult',p,code='COMPOSER_DIAG',diagnostic=self.diag())['ok'])
    def test_regular_handoff_rejects_probe_result(self):
        p=self.plan('preventive');self.assertTrue(self.claim(p)['ok'])
        self.assertFalse(self.browser('continuityOpenPoll',p)['probeOnly'])
        self.assertFalse(self.browser('continuityOpenResult',p,code='COMPOSER_DIAG',diagnostic=self.diag())['ok'])
    def test_probe_cannot_transfer_even_with_candidate(self):
        p=self.plan();self.assertTrue(self.claim(p)['ok'])
        with contextlib.closing(kit.delivery_db()) as d,d:d.execute("UPDATE michi47_open SET state='candidate',dest=?,code='VERIFIED'",(NEW.rsplit('/c/',1)[0]+'/c/new-continuity-49',))
        with patch.object(kit,'michi13_guard',return_value=None):kit.michi47_tick()
        self.assertEqual(self.rows('SELECT state,code FROM michi47_open'),[('stopped','PROBE_NO_TRANSFER')])
        self.assertEqual(self.rows('SELECT target FROM michi43_session'),[(NEW,)])


class Michi50LandingComposer(unittest.TestCase):
    def test_structural_landing_composer_guards(self):
        import shutil
        if not shutil.which('node'):self.skipTest('Node no disponible')
        js=kit.FIREFOX_FILES['content.js']
        helper=js[js.index('const editorSelector ='):js.index('function composer()')]
        subprocess.run(['node','-e', 'const assert=require(\'node:assert/strict\');\nconst location={origin:\'https://chatgpt.com\',pathname:\'/g/project-test/project\'};\nconst canonical=()=>location.origin+location.pathname;\nconst visible=e=>!!e&&!e.hidden;\nclass HTMLTextAreaElement {}\nlet editors=[],buttons=[],root;\nfunction makeButton(name,disabled=false,testid=\'\') {return {disabled,hidden:false,ancestorDisabled:false,getAttribute(k){return k===\'aria-label\'?name:k===\'data-testid\'?testid:null;},closest(s){return this.ancestorDisabled?{}:null;}};}\nfunction makeEditor(){return {isContentEditable:true,hidden:false,disabled:false,readOnly:false,hasAttribute(k){return k===\'contenteditable\'||k===\'data-composer-markdown\';},matches(s){return s===\'[data-composer-markdown][role="textbox"]\';},closest(s){return s===\'fieldset\'?root:null;},contains(){return false;}};}\nconst document={querySelector(s){return this.querySelectorAll(s)[0]||null;},querySelectorAll(s){if(s===editorSelector||s===\'[data-composer-markdown][role="textbox"]\')return editors;return [];}};\nfunction reset(){root={hidden:false,querySelector(){return null;},querySelectorAll(s){return s===editorSelector?editors:buttons;}};editors=[makeEditor()];buttons=[makeButton(\'Adjuntar archivos y más\'),makeButton(\'Dictar\'),makeButton(\'Iniciar voz\')];location.pathname=\'/g/project-test/project\';return editors[0];}\n'+helper+"let p=reset();assert.equal(composerInfo().p,p);assert.equal(fieldRoot(p),root);assert.equal(modernIdle(p),true);assert.deepEqual(sendButtons(p),[]);\nbuttons=[buttons[0],makeButton('Enviar mensaje')];assert.equal(composerInfo().p,p);assert.equal(fieldRoot(p),root);assert.equal(modernIdle(p),false);assert.equal(sendButtons(p).length,1);\nbuttons[1].ancestorDisabled=true;assert.equal(sendButtons(p).length,0);buttons[1].ancestorDisabled=false;\nbuttons.push(makeButton('Enviar mensaje',true));assert.equal(composerInfo().p,null);assert.deepEqual(sendButtons(p),[]);\np=reset();editors.push(makeEditor());assert.equal(composerInfo().p,null);assert.equal(fieldRoot(p),null);\np=reset();p.disabled=true;assert.equal(composerInfo().p,null);\np=reset();buttons[2].disabled=true;assert.equal(modernIdle(p),false);\np=reset();buttons[0].hidden=true;assert.equal(composerInfo().p,null);\np=reset();buttons.push(makeButton('Dictar'));assert.equal(composerInfo().p,null);\np=reset();location.pathname='/g/project-test/c/old-chat-1234';assert.equal(michi50Root(p),null);assert.equal(composerInfo().p,null);\np=reset();p.hasAttribute=()=>false;assert.equal(composerInfo().p,null);\n"],check=True,timeout=15)



class Michi51Protocol(unittest.TestCase):
    def test_narrow_missing_delimiters_classifier(self):
        import shutil
        if not shutil.which('node'): self.skipTest('node no disponible')
        js=kit.FIREFOX_FILES['content.js']
        helper=js[js.index('function michi21Assessment'):js.index('function michi21Alert')]
        script="const assert=require('node:assert/strict'); const isAutoBlock=x=>x==='<<<KIT-CONTINUITY-STATUS>>>';\n"+helper+r"""
const bare='KIT-CONTINUITY-STATUS';
assert.equal(michi21Assessment([bare]),'MISSING_DELIMITERS');
assert.equal(michi21Assessment([],bare),'MISSING_DELIMITERS');
assert.equal(michi21Assessment([' '+bare+' ']),'MISSING_DELIMITERS');
assert.equal(michi21Assessment(['<<<'+bare+'>>>']),null);
assert.equal(michi21Assessment(['<<<'+bare]),'INVALID_COMMAND');
assert.equal(michi21Assessment([], 'El comando '+bare+' es de lectura.'),null);
assert.equal(michi21Assessment([], 'Ejemplo histórico:\n'+bare+'\nNo ejecutar.'),null);
assert.equal(michi21Assessment(['KIT-CONTINUITY-OPEN']),null);
assert.equal(michi21Assessment(['otro ejemplo',bare]),null);
assert.equal(michi21Assessment(['<<<'+bare+'>>>',bare]),'AMBIGUOUS_BLOCK');
"""
        subprocess.run(['node','-e',script],check=True,timeout=15)
    def test_native_notice_once_and_never_execute_bare(self):
        with tempfile.TemporaryDirectory() as td,patch.object(host,'DATA',pathlib.Path(td)):
            with contextlib.closing(host.db_open()) as d,d:
                host.handle(d,{'op':'bind','url':NEW})
                msg={'op':'validatorError','url':NEW,'id':'op-'+str(uuid.uuid4()),'responseId':'response-1234','code':'MISSING_DELIMITERS'}
                self.assertTrue(host.handle(d,msg)['ok'])
                self.assertTrue(host.handle(d,msg)['ok'])
                self.assertEqual(d.execute('SELECT count(*) FROM validator_alerts').fetchone(),(1,))
                self.assertEqual(d.execute("SELECT count(*) FROM jobs WHERE id LIKE 'validator-error-%'").fetchone(),(1,))
                with self.assertRaises(ValueError): host.handle(d,dict(msg,url=OLD))
                with self.assertRaises(ValueError): host.handle(d,{'op':'submitBlock','url':NEW,'id':'op-'+str(uuid.uuid4()),'payload':'KIT-CONTINUITY-STATUS'})
                self.assertEqual(d.execute('SELECT count(*) FROM outgoing').fetchone(),(0,))



class Michi52Progress(unittest.TestCase):
    setUp=Michi43Continuity.setUp
    bind=Michi43Continuity.bind
    rows=Michi43Continuity.rows
    clear=Michi46Handoff.clear
    checkpoint=Michi46Handoff.checkpoint
    def sample(self,at,code='no_block',turns=3):
        with contextlib.closing(kit.delivery_db()) as d,d:
            epoch=d.execute("SELECT value FROM settings WHERE key='michi40_binding_epoch'").fetchone()[0]
            d.execute('INSERT OR REPLACE INTO michi46_probe VALUES (?,?,?,?,?)',(self.ident,epoch,code,turns,at))
    def test_watch_requires_recent_completed_turn_and_resets(self):
        self.checkpoint();kit.michi45_watch_arm(NEW);self.clear()
        t=self.rows('SELECT armed FROM michi45_watch')[0][0]
        with patch.object(kit,'michi13_guard',return_value=None):
            self.assertIsNone(kit.michi45_watch_tick(t+1))
            self.sample(t+2);self.assertIsNone(kit.michi45_watch_tick(t+2))
            self.assertIsNone(kit.michi45_watch_tick(t+48))
            self.assertEqual(self.rows('SELECT quiet FROM michi45_watch'),[(None,)])
            for i,code in enumerate(('generating','not_ready','unarmed_block','invalid_block','armed','ready_block','submission_started','unarmed')):
                self.sample(t+50+i,code);self.assertIsNone(kit.michi45_watch_tick(t+50+i))
                self.assertEqual(self.rows('SELECT quiet FROM michi45_watch'),[(None,)])
            self.sample(t+100);self.assertIsNone(kit.michi45_watch_tick(t+100))
            self.sample(t+120,turns=4);self.assertIsNone(kit.michi45_watch_tick(t+120))
            self.assertEqual(self.rows('SELECT quiet FROM michi45_watch'),[(t+120,)])
            for delta in range(140,300,20):
                self.sample(t+delta,turns=4);self.assertIsNone(kit.michi45_watch_tick(t+delta))
            self.sample(t+300,turns=4);self.assertTrue(kit.michi45_watch_tick(t+300))
            self.assertIsNone(kit.michi45_watch_tick(t+301))
        self.assertEqual(self.rows('SELECT state FROM michi45_watch'),[('notified',)])
        self.assertEqual(self.rows("SELECT count(*) FROM jobs WHERE id LIKE 'continuity-idle-%'"),[(1,)])
    def test_probe_classifier_does_not_arm_or_execute(self):
        import shutil
        if not shutil.which('node'):self.skipTest('Node no disponible')
        js=kit.FIREFOX_FILES['content.js']
        helper=js[js.index('function michi46Probe'):js.index('// .47: only a visible same-project landing link')]
        script=r"""const assert=require('node:assert/strict');
const target='test'; const canonical=()=>target;
let busyNow=false, delivering=false, ready=true, invalid=false, semanticAuto=null;
const busy=()=>busyNow, readyState=()=>({ok:ready}), codeText=x=>x, isAutoBlock=x=>x==='valid', michi21Assessment=()=>invalid?'INVALID_COMMAND':null;
let s={valid:true,keys:['k'],key:'k',status:'complete',complete:true,body:{innerText:'text'},codes:[]};
const semanticSnapshot=()=>s;
"""+helper+r"""
const state=()=>michi46Probe({target}).code;
assert.equal(state(),'unarmed');
s.codes=['valid'];assert.equal(state(),'unarmed_block');
semanticAuto={target,key:'k',armed:true};assert.equal(state(),'armed');
s.codes=[];assert.equal(state(),'no_block');
ready=false;assert.equal(state(),'not_ready');ready=true;
invalid=true;assert.equal(state(),'invalid_block');invalid=false;
busyNow=true;assert.equal(state(),'generating');busyNow=false;
s.codes=['valid'];semanticAuto.submission={};assert.equal(state(),'submission_started');
assert.equal(semanticAuto.armed,true);
assert.deepEqual(michi46Probe({target:'other'}),{ok:false});
"""
        subprocess.run(['node','-e',script],check=True,timeout=15)
    def test_host_accepts_only_fixed_diagnostic_codes(self):
        with contextlib.closing(host.db_open()) as d,d:
            for code in ('invalid_block','not_ready','unarmed_block'):
                d.execute('DELETE FROM michi46_probe')
                self.assertTrue(host.handle(d,{'op':'continuityObserve','url':NEW,'code':code,'turns':3})['stored'])
            self.assertFalse(host.handle(d,{'op':'continuityObserve','url':NEW,'code':'private text','turns':3})['ok'])
            self.assertFalse(host.handle(d,{'op':'continuityObserve','url':OLD,'code':'unarmed_block','turns':3})['ok'])
            self.assertEqual(d.execute('SELECT count(*) FROM outgoing').fetchone(),(0,))



class Michi53CloseDiagnostic(unittest.TestCase):
    def test_board_requires_all_explicit_empty_sections(self):
        b='# Tablero\n## En curso\n(nada)\n## Pendientes\n(nada)\n## Bloqueados\n(nada)\n## Terminados recientes\n- histórico\n'
        self.assertEqual(kit.michi53_board_state(b),'empty')
        self.assertEqual(kit.michi53_board_state(b.replace('## Bloqueados\n(nada)','## Bloqueados\n- activo')),'nonempty')
        self.assertEqual(kit.michi53_board_state(b.replace('## Bloqueados\n(nada)\n','')),'unknown')
        self.assertEqual(kit.michi53_board_state(b+'## En curso\n(nada)\n'),'unknown')
        self.assertEqual(kit.michi53_board_state(None),'unknown')
    def test_close_never_eligible_even_with_empty_board_and_identity(self):
        board='## En curso\n(nada)\n## Pendientes\n(nada)\n## Bloqueados\n(nada)\n'
        identity=('org.kde.konsole',':1.42','/Sessions/1','/Windows/1')
        import sqlite3
        with contextlib.closing(sqlite3.connect(':memory:')) as d:
            d.execute('CREATE TABLE flow_launch(state TEXT)')
            with patch.object(kit,'delivery_target',return_value=NEW),patch.object(kit,'refresh_agents',return_value=(None,COMMIT)),patch.object(kit,'phase0',return_value={'ia-ag1'}),patch.object(kit,'blob',return_value=board),patch.object(kit,'eyes_identity',return_value=identity),patch.object(kit,'michi53_process_capability',return_value={'konsole':'verified','foreground_pid_method':'advertised'}),patch.object(kit,'michi62_foreground_kind',return_value='unknown'),patch.object(kit,'delivery_db',return_value=d),patch.object(kit,'michi13_guards',return_value={'doctor_active':False}):
                result=kit.michi53_close_status(NEW)
        self.assertEqual(result['board'],'empty');self.assertEqual(result['identity'],'verified');self.assertEqual(result['guards'],'clear')
        self.assertFalse(result['close_eligible']);self.assertEqual(result['context_saved'],'unknown');self.assertEqual(result['agent_idle'],'unknown')
        self.assertEqual(result['local_work_saved'],'unknown')
    def test_wrong_binding_does_not_probe(self):
        with patch.object(kit,'delivery_target',return_value=OLD),patch.object(kit,'refresh_agents') as refresh,patch.object(kit,'eyes_identity') as probe:
            result=kit.michi53_close_status(NEW)
        refresh.assert_not_called();probe.assert_not_called();self.assertFalse(result['close_eligible'])
    def test_no_discovered_method_execution(self):
        identity=('org.kde.konsole',':1.42','/Sessions/1','/Windows/1')
        from types import SimpleNamespace
        xml='<node><interface name="org.kde.konsole.Session"><method name="foregroundProcessId"/><method name="close"/></interface></node>'
        with patch.object(kit.shutil,'which',return_value='/usr/bin/qdbus6'),patch.object(kit.Path,'read_text',return_value='konsole\n'),patch.object(kit,'eyes_identity',return_value=identity),patch.object(kit,'run',side_effect=[SimpleNamespace(returncode=0,stdout='42'),SimpleNamespace(returncode=0,stdout=xml)]) as run:
            result=kit.michi53_process_capability(identity)
        self.assertEqual(result,{'konsole':'verified','foreground_pid_method':'advertised'})
        self.assertEqual(run.call_count,2)
        self.assertEqual(run.call_args.args[0][-1],'org.freedesktop.DBus.Introspectable.Introspect')



class Michi54TextReceipt(unittest.TestCase):
    def test_partial_and_duplicate_receipts_never_confirm(self):
        import shutil
        if not shutil.which('node'): self.skipTest('node no disponible')
        js=kit.FIREFOX_FILES['content.js']
        helper=js[js.index('function michi54ReceivedText('):js.index('async function deliver(m)')]
        mock=r"""const assert=require('node:assert/strict');
let prefix=0,exact=0;
const matchingUserCount=(m,k,isExact=false)=>isExact?exact:prefix;
"""
        checks=r"""
for(const [p,e,want] of [[0,0,false],[1,0,false],[1,1,true],[2,1,false],[2,2,false],[0,1,false],[1,2,false]]) {
  prefix=p;exact=e;assert.equal(michi54ReceivedText('full body','marker'),want);
}
"""
        subprocess.run(['node','-e',mock+helper+checks],check=True,timeout=15)
    def test_postclick_uses_complete_receipt_without_replay(self):
        js=kit.FIREFOX_FILES['content.js']
        body=js[js.index('async function deliver(m)'):js.index('// Autocopy is deliberately restricted')]
        self.assertEqual(body.count('button.click()'),1)
        after=body[body.index('button.click()'):]
        self.assertIn('michi54ReceivedText(m.message,marker)',after)
        self.assertNotIn('matchingUserCount(m.message, marker) > previous',after)
        self.assertIn("state:'uncertain'",after)
        self.assertIn('no repetir',after)



class Michi55ThreeAgentSimulation(unittest.TestCase):
    def test_plan_exact_and_expiring(self):
        from datetime import date
        day=date.today().isoformat(); tasks={'app-cx1':'K-E901','plat-cl1':'K-E902','ia-ag1':'K-E903'}
        plan='---\nsesion: '+day+'\nfase: 0\ntipo: simulacion\nexcepcion: recepcion-tres-agentes\nequipo: app-cx1:nuevo plat-cl1:nuevo ia-ag1:nuevo\nencargos: app-cx1=K-E901 plat-cl1=K-E902 ia-ag1=K-E903\n---\n## Trabajo por agente\n'+''.join('### '+n+'\n1. **Prueba '+n+'**. Espera y registra. `contexto: nuevo`\n' for n in tasks)
        notice='## Vigentes\n- JP autoriza exclusivamente la simulación de recepción de tres agentes del '+day+'; no cambia la fase 0.\n## Archivados\n'
        with patch.object(kit,'phase0',return_value={'ia-ag1'}),patch.object(kit,'instances',return_value=kit.MICHI55_TEAM),patch.object(kit,'blob',return_value=notice):
            self.assertEqual(kit.michi55_plan_tasks(None,None,day,plan),tasks)
            for bad in (plan.replace('K-E903','K-E902'),plan.replace('ia-ag1:nuevo','cal-cl1:nuevo'),plan.replace('tipo: simulacion','tipo: ordinario'),plan.replace('excepcion: recepcion-tres-agentes','excepcion: otra')):
                self.assertIsNone(kit.michi55_plan_tasks(None,None,day,bad))
            self.assertIsNone(kit.michi55_plan_tasks(None,None,'2000-01-01',plan))
        with patch.object(kit,'phase0',return_value={'ia-ag1'}),patch.object(kit,'instances',return_value=kit.MICHI55_TEAM),patch.object(kit,'blob',return_value='## Vigentes\n'):
            self.assertIsNone(kit.michi55_plan_tasks(None,None,day,plan))
    def test_no_scope_does_not_widen(self):
        with patch.object(kit,'phase0',return_value={'ia-ag1'}),patch.object(kit,'active_scope',return_value=None):
            self.assertEqual(kit.michi55_coord_agents(None,None),{'ia-ag1'})
            self.assertFalse(kit.michi55_task_allowed(None,None,'app-cx1',('K-E901','nuevo')))
    def test_wrong_id_and_context_rejected(self):
        scope=('p','plan',{'app-cx1':'K-E901','plat-cl1':'K-E902','ia-ag1':'K-E903'})
        with patch.object(kit,'michi55_scope',return_value=scope),patch.object(kit,'board') as board:
            self.assertFalse(kit.michi55_task_allowed(None,None,'app-cx1',('K-E902','nuevo')))
            self.assertFalse(kit.michi55_task_allowed(None,None,'app-cx1',('K-E901','continuar')))
            self.assertFalse(kit.michi55_task_allowed(None,None,'cal-cl1',('K-E901','nuevo')))
            board.assert_not_called()
    def test_event_exact_author_and_id(self):
        scope=('p','plan',{'app-cx1':'K-E901','plat-cl1':'K-E902','ia-ag1':'K-E903'})
        with patch.object(kit,'git') as git:
            for header,expected in [('app-cx1@classproject.invalid\nencargo: K-E901 terminado',{'app-cx1'}),('plat-cl1@classproject.invalid\nencargo: K-E901 terminado',set()),('app-cx1@other.invalid\nencargo: K-E901 terminado',set()),('cal-cl1@classproject.invalid\nencargo: K-E901 terminado',set())]:
                git.return_value.stdout=header
                self.assertEqual(kit.michi55_event_agents(None,'commit',{'ia-ag1'},scope),expected)



class Michi56BoundedFlow(unittest.TestCase):
    def test_dialog_failure_never_falls_back(self):
        with patch.object(kit,'timed_dialog',side_effect=RuntimeError('no display')),patch.object(kit,'run') as run,patch.object(kit,'log'):
            self.assertFalse(kit.dialog('--yesno','review',manual=False))
            run.assert_not_called()
    def test_publication_gui_failure_cancels(self):
        with patch.object(kit,'timed_dialog',side_effect=RuntimeError('no display')),patch.object(kit,'dialog') as dialog,patch.object(kit,'log'):
            a={};self.assertFalse(kit.confirm_publication('x',False,3,approval=a));self.assertEqual(a['mode'],'cancelled');dialog.assert_not_called()
    def test_deadline_never_approves(self):
        import inspect
        src=inspect.getsource(kit.timed_dialog)
        expiry=src[src.index('def expire_tick():'):src.index('root.mainloop()')]
        self.assertIn("finish(False, outcome='expired')",expiry);self.assertNotIn('finish(True',expiry)
        self.assertIn('120 if manual',src)
    def test_rebase_rejects_generic_document_and_moves(self):
        p=kit.Michi21Parsed(('x','a'*40,{'docs/x.md':'x'},[],''),{})
        with self.assertRaises(kit.OperationError): kit.michi56_rebase_pending(None,'b'*40,p)
        p=kit.Michi21Parsed(('x','a'*40,{},[('docs/a.md','docs/b.md')],''),{})
        with self.assertRaises(kit.OperationError): kit.michi56_rebase_pending(None,'b'*40,p)
    def test_rebase_rejects_changed_authority(self):
        task=kit.ACTIVE+'K-E901-x.md';bp=kit.PRIVATE+'tableros/ia-ag1.md';pp=kit.PRIVATE+'sesiones/2026-12-05.md'
        p=kit.Michi21Parsed(('x','a'*40,{task:'---\nid: K-E901\npara: ia-ag1\nplan: '+pp+'#X\n---\n',bp:'x'},[],''),{})
        def git(repo,*args,**kwargs):
            return types.SimpleNamespace(returncode=0,stdout=('new' if args[0]=='ls-tree' and args[2]=='b'*40 and args[-1]==pp else 'old'))
        with patch.object(kit,'instances',return_value={'ia-ag1':'agy'}),patch.object(kit,'git',side_effect=git):
            with self.assertRaises(kit.OperationError): kit.michi56_rebase_pending(None,'b'*40,p)
    def test_rebase_compatible_exact_plan(self):
        task=kit.ACTIVE+'K-E901-x.md';bp=kit.PRIVATE+'tableros/ia-ag1.md';pp=kit.PRIVATE+'sesiones/2026-12-05.md'
        p=kit.Michi21Parsed(('x','a'*40,{task:'---\nid: K-E901\npara: ia-ag1\nplan: '+pp+'#X\n---\n',bp:'x'},[],''),{})
        with patch.object(kit,'instances',return_value={'ia-ag1':'agy'}),patch.object(kit,'git',return_value=types.SimpleNamespace(returncode=0,stdout='same')),patch.object(kit,'blob',side_effect=lambda r,s,p:'plan' if p==pp else None),patch.object(kit,'michi18_plan_approved',return_value=True),patch.object(kit,'phase0',return_value={'ia-ag1'}),patch.object(kit,'publication_policy',return_value=(False,3,'exact')):
            result=kit.michi56_rebase_pending(None,'b'*40,p)
            self.assertEqual(result[1],'b'*40);self.assertEqual(result[2],p[2]);self.assertEqual(p[1],'a'*40)



class Michi57SemanticReceipt(unittest.TestCase):
    def test_semantic_receipt_exact_identity(self):
        import shutil
        if not shutil.which('node'): self.skipTest('node no disponible')
        js=kit.FIREFOX_FILES['content.js']; helper=js[js.index('function michi57SemanticReceiptCount('):js.index('function matchingUserCount(')]
        mock=r"""const assert=require('node:assert/strict');
const transcriptSelector='root', semanticUserSelector='user', semanticTurnSelector='turn', semanticAssistantSelector='assistant', idRE=/^[A-Za-z0-9_-]{8,128}$/;
const norm=s=>s.replace(/\s+/g,' ').trim(); const markerPrefix=(s,m)=>norm(s||'')===m||norm(s||'').startsWith(m+' ');
let roots=[], users=[]; const document={querySelectorAll:()=>roots}; const visible=e=>!e.hidden;
const root={querySelectorAll:()=>users,contains:()=>true};const michi61TrailingControl=()=>false;
function make(key,body,opts={}) {
  const state={};const turn={parentElement:{closest:()=>null},contains:()=>true,getAttribute:()=>key,querySelectorAll:()=>[u]};
  const u={innerText:body,textContent:body,hidden:opts.hidden,getAttribute:()=>opts.bad?'wrong':key,querySelector:()=>opts.echo?{}:null,closest:q=>q==='turn'?turn:q==='[data-talvt-turn-state]'?state:null};return u;
}
"""
        checks=r"""
const m='KITLOCAL-ID: test-123', full=m+'\n\ntexto completo';
assert.equal(michi57SemanticReceiptCount(full,m,true),null);
roots=[root]; users=[make('turn-1234',full)];
assert.equal(michi57SemanticReceiptCount(full,m),1);assert.equal(michi57SemanticReceiptCount(full,m,true),1);
users=[make('turn-1234',m+' texto')];assert.equal(michi57SemanticReceiptCount(full,m,true),0);
users=[make('turn-1234',full),make('turn-5678',m)];assert.equal(michi57SemanticReceiptCount(full,m,true),2);
for(const opts of [{bad:true},{hidden:true},{echo:true}]){users=[make('turn-1234',full,opts)];assert.equal(michi57SemanticReceiptCount(full,m,true),2);}
roots=[root,root];assert.equal(michi57SemanticReceiptCount(full,m,true),2);
"""
        subprocess.run(['node','-e',mock+helper+checks],check=True,timeout=15)
    def test_reconcile_requires_unique_marker_and_complete_text(self):
        js=kit.FIREFOX_FILES['content.js'];body=js[js.index('function reconcile('):js.index('let delivering = false')]
        self.assertIn('michi54ReceivedText(',body)
    def test_structural_preflight(self):
        import shutil
        if not shutil.which('node'): self.skipTest('node no disponible')
        js=kit.FIREFOX_FILES['content.js']; helper=js[js.index('function isAutoBlock('):js.index('function lastUser(')]
        mock=r"const assert=require('node:assert/strict');const autoTests=new Set();const dispatchReadyRE=/^never$/;const downloadRE=/^never$/;"
        checks=r"""
const base='<<<COMMIT kit: test\n<<<BASE '+'a'.repeat(40)+'\n';const file=p=>'<<<ARCHIVO '+p+'\nx\n>>>FIN\n';
assert.equal(isAutoBlock(base+file('docs/a.md')),true);
assert.equal(isAutoBlock(base+file('docs/a.md')+file('docs/a.md')),false);
const edit='<<<EDIT docs/b.md 0 1 '+'a'.repeat(64)+' '+'b'.repeat(64)+'>>>\n';
assert.equal(isAutoBlock(base+edit+file('docs/a.md')),false);
assert.equal(isAutoBlock(base+edit+edit+file('docs/b.md')),false);
assert.equal(isAutoBlock(base+edit+file('docs/b.md')),true);

const prefix='docs/comunicaciones/privado/encargos/';
const src=prefix+'activos/K-E999-prueba.md', dst=prefix+'terminados/2026-12/K-E999-prueba.md';
const move='<<<MOVER '+src+' '+dst+'\n';
const insert=p=>'<<<INSERTAR '+p+' '+'a'.repeat(64)+' DESPUES\n<<<ANCLA\nx\n>>>FIN-ANCLA\n<<<CONTENIDO\ny\n>>>FIN\n';
const archiveEdit='<<<EDIT '+dst+' 0 1 '+'a'.repeat(64)+' '+'b'.repeat(64)+'>>>\n';
assert.equal(isAutoBlock(base+move+file(dst)),true);
assert.equal(isAutoBlock(base+file(dst)+move),true);
assert.equal(isAutoBlock(base+archiveEdit+move+file(dst)),true);
assert.equal(isAutoBlock(base+move+file(src)),false);
assert.equal(isAutoBlock(base+file(src)+move),false);
assert.equal(isAutoBlock(base+move+insert(dst)),false);
assert.equal(isAutoBlock(base+insert(dst)+move),false);
assert.equal(isAutoBlock(base+move+insert(src)),false);
assert.equal(isAutoBlock(base+insert(src)+move),false);
assert.equal(isAutoBlock(base+move+move),false);
assert.equal(isAutoBlock(base+move+file(dst)+file(dst)),false);
assert.equal(isAutoBlock(base+move.replace('terminados/2026-12/K-E999-prueba.md','terminados/2026-12/K-E998-prueba.md')),false);
assert.equal(isAutoBlock(base+move.replace('terminados/2026-12/','terminados/2026-13/')),false);
"""
        subprocess.run(['node','-e',mock+helper+checks],check=True,timeout=15)



class Michi58ReceiptDiagnostics(unittest.TestCase):
    def test_metadata_only(self):
        good='RECEIPT58 mode=semantic prefix=1 exact=0 editor=empty; no repetir'
        self.assertEqual(kit.michi58_receipt_note(good),good.split(';')[0])
        self.assertEqual(kit.michi58_receipt_note(good+' private'),'')
        self.assertEqual(kit.michi58_receipt_note('RECEIPT58 mode=private prefix=1 exact=0 editor=empty; no repetir'),'')
        self.assertEqual(kit.michi58_receipt_note('Conexión interrumpida; no reenviar automáticamente'),'RECEIPT58 transport-interrupted')
        self.assertEqual(kit.michi58_receipt_note('POSTCLICK error: private'),'RECEIPT58 postclick-error')
        self.assertEqual(kit.michi58_receipt_note(None),'')
    def test_browser_diagnostic_no_content(self):
        import shutil
        if not shutil.which('node'): self.skipTest('node no disponible')
        js=kit.FIREFOX_FILES['content.js']; helper=js[js.index('function michi58ReceiptDiagnostic('):js.index('async function deliver(m)')]
        mock=r'''const assert=require('node:assert/strict'); const transcriptSelector='root';
let roots=[{}], p={}, content='', prefix=1, exact=0;
const document={querySelectorAll:()=>roots}; const composer=()=>p; const text=()=>content;
const norm=s=>s.replace(/\s+/g,' ').trim(); const matchingUserCount=(m,k,e=false)=>e?exact:prefix;
'''
        checks=r'''
assert.equal(michi58ReceiptDiagnostic('private','marker'),'RECEIPT58 mode=semantic prefix=1 exact=0 editor=empty');
roots=[];prefix=0;exact=0;content='private';assert.equal(michi58ReceiptDiagnostic('private','marker'),'RECEIPT58 mode=legacy prefix=0 exact=0 editor=occupied');
roots=[{},{}];prefix=2;exact=2;p=null;assert.equal(michi58ReceiptDiagnostic('private','marker'),'RECEIPT58 mode=ambiguous prefix=many exact=many editor=missing');
'''
        subprocess.run(['node','-e',mock+helper+checks],check=True,timeout=15)
    def test_diagnostic_does_not_authorize_submission(self):
        js=kit.FIREFOX_FILES['content.js']; body=js[js.index('async function deliver(m)'):js.index('// Autocopy is deliberately restricted')]
        self.assertIn("state:'uncertain',note:michi58ReceiptDiagnostic",body)
        self.assertIn('michi54ReceivedText(m.message,marker)',body)
        self.assertEqual(body.count('button.click()'),1)



class Michi59RenderedReceipt(unittest.TestCase):
    def test_full_text_only(self):
        import shutil
        if not shutil.which('node'): self.skipTest('node no disponible')
        js=kit.FIREFOX_FILES['content.js']; helper=js[js.index('function michi59RenderedText('):js.index('function matchingUserCount(')]
        mock=r"""const assert=require('node:assert/strict');const norm=s=>s.replace(/\s+/g,' ').trim();
const t=s=>({nodeType:3,nodeValue:s});
const e=(tag,children=[],attrs={})=>({nodeType:1,tagName:tag,childNodes:children,textContent:children.map(c=>c.nodeValue||c.textContent||'').join(''),getAttribute:k=>attrs[k]||null,querySelector:()=>null});
const marker='KITLOCAL-ID: test-59';const full=marker+' texto completo';
const button=e('BUTTON',[t('Show more')],{'aria-label':'Show more'});
const user=(...c)=>e('DIV',c);
assert.equal(michi59RenderedText(user(e('P',[t(marker)]),e('P',[t('texto completo')]),button),full),true);
assert.equal(michi59RenderedText(user(t(marker),e('BR'),t('texto completo'),button),full),true);
assert.equal(michi59RenderedText(user(t(marker+' texto'),button),full),false);
assert.equal(michi59RenderedText(user(t(full+' extra'),button),full),false);
assert.equal(michi59RenderedText(user(t(full),e('BUTTON',[t('texto ajeno')])),full),false);
assert.equal(michi59RenderedText(user(t(full),e('BUTTON',[t('Show more')],{'aria-label':'Delete'})),full),false);
assert.equal(michi59RenderedText(user(t(full),e('IMG')),full),false);
assert.equal(michi59RenderedText(user(t(marker+' textocompleto')),full),false);
assert.equal(michi59RenderedText(user(t(full),e('DIV',[t('extra')],{'hidden':'true'})),full),false);
assert.equal(michi59RenderedText(user(t(marker+' texto Completo')),full),false);
assert.equal(michi59RenderedText({},full),false);
"""
        subprocess.run(['node','-e',helper+mock],check=True,timeout=15)
    def test_existing_identity_gate_unchanged(self):
        js=kit.FIREFOX_FILES['content.js']; body=js[js.index('function michi57SemanticReceiptCount('):js.index('function michi59RenderedText(')]
        self.assertIn('michi59RenderedText(e,want)',body)
        self.assertIn('matched.has(key)',body)
        self.assertIn('if(matched.size>1)',body)
        self.assertIn('!visible(user)',body)



class Michi60ReceiptDifference(unittest.TestCase):
    def test_bounded_diagnostic_metadata(self):
        good='RECEIPT58 mode=semantic prefix=1 exact=0 editor=empty w=123 i=124:100:23:as t=120:100:20:ap; no repetir'
        self.assertEqual(kit.michi58_receipt_note(good),good.split(';')[0])
        self.assertEqual(kit.michi58_receipt_note(good.replace('100:23:as','100:23:private')),'')
        self.assertEqual(kit.michi58_receipt_note(good.replace('w=123','w=123456')),'')
    def test_local_comparison(self):
        import shutil
        if not shutil.which('node'): self.skipTest('node no disponible')
        js=kit.FIREFOX_FILES['content.js']; helper=js[js.index('function michi60Difference('):js.index('function michi58ReceiptDiagnostic(')]
        mock=r'''const assert=require('node:assert/strict');const norm=s=>s.replace(/\s+/g,' ').trim();const markerPrefix=(s,m)=>norm(s||'')===m||norm(s||'').startsWith(m+' ');
const transcriptSelector='root',semanticUserSelector='user';const visible=()=>true;let users=[];const root={querySelectorAll:()=>users};const document={querySelectorAll:()=>[root]};
'''
        checks=r'''
assert.equal(michi60Difference('abc','abc'),'3:3:0:ee');
assert.equal(michi60Difference('abc','ab'),'2:2:0:ae');
assert.equal(michi60Difference('abc','ab!c'),'4:2:1:ap');
assert.equal(michi60Difference('abc','ab\u200bc'),'4:2:1:az');
const m='KITLOCAL-ID: op-status-'+'a'.repeat(32),w=m+' abc';users=[{innerText:m+' ab',textContent:m+' abc!'}];
const r=michi60ReceiptDetail(w,m);assert.match(r,/^ w=\d+ i=\d+:\d+:\d+:[eszapu]{2} t=\d+:\d+:\d+:[eszapu]{2}$/);assert.ok(!r.includes('abc'));assert.equal(michi60ReceiptDetail(w,'KITLOCAL-ID: other'),'');users.push(users[0]);assert.equal(michi60ReceiptDetail(w,m),'');
'''
        subprocess.run(['node','-e',mock+helper+checks],check=True,timeout=15)



class Michi61TrailingReceipt(unittest.TestCase):
    def test_control_exact_removal(self):
        import shutil
        if not shutil.which('node'): self.skipTest('node no disponible')
        js=kit.FIREFOX_FILES['content.js']; helper=js[js.index('function michi61ExpansionLabel('):js.index('function michi60ReceiptDetail(')]
        mock=r'''const assert=require('node:assert/strict'); const norm=s=>s.replace(/\s+/g,' ').trim();const visible=n=>!n.hidden;
class E {
  constructor(tag, children=[], attrs={}) {this.tagName=tag;this.children=children;this.attrs=attrs;for(const c of children)c.parentNode=this;}
  get textContent(){return this.children.map(c=>c.textContent).join('');}
  get nextSibling(){if(!this.parentNode)return null;return this.parentNode.children[this.parentNode.children.indexOf(this)+1]||null;}
  getAttribute(k){return this.attrs[k]||null;}
  querySelectorAll(sel){let found=[];for(const c of this.children){if(c.tagName){if(c.tagName==='BUTTON'||c.attrs.role==='button')found.push(c);found.push(...c.querySelectorAll(sel));}}return found;}
  querySelector(sel){return this.querySelectorAll(sel)[0]||null;}
  cloneNode(){return new E(this.tagName,this.children.map(c=>c.cloneNode(true)),{...this.attrs});}
  remove(){this.parentNode.children.splice(this.parentNode.children.indexOf(this),1);this.parentNode=null;}
}
class T{constructor(s){this.textContent=s;}cloneNode(){return new T(this.textContent);}get nextSibling(){return this.parentNode.children[this.parentNode.children.indexOf(this)+1]||null;}}
const t=s=>new T(s);const e=(tag,c=[],a={})=>new E(tag,c,a);const b=(s='Show more',a={})=>e('DIV',[t(s)],{role:'button',...a});const u=(...c)=>e('DIV',c);
'''
        checks=r'''
const w='KITLOCAL-ID: probe complete';
assert.equal(michi61TrailingControl(u(t(w),b()),w),true);
assert.equal(michi61TrailingControl(u(e('DIV',[t(w)]),e('DIV',[b()])),w),true);
assert.equal(michi61TrailingControl(u(t(w+' '),e('BUTTON',[t('Read more')],{'aria-label':'Read more'})),w),true);
assert.equal(michi61TrailingControl(u(t(w),t('Show more')),w),false);
assert.equal(michi61TrailingControl(u(t(w),b('Unexpected')),w),false);
assert.equal(michi61TrailingControl(u(t(w),b('Show more',{'aria-label':'Delete'})),w),false);
assert.equal(michi61TrailingControl(u(t(w+' extra'),b()),w),false);
assert.equal(michi61TrailingControl(u(t(w.slice(0,-1)),b()),w),false);
assert.equal(michi61TrailingControl(u(t(w),b(),b()),w),false);
assert.equal(michi61TrailingControl(u(t(w),b(),t(' extra')),w),false);
const hidden=b();hidden.hidden=true;assert.equal(michi61TrailingControl(u(t(w),hidden),w),false);
assert.equal(michi61TailMetadata(u(t(w),b()),w),' c=role');
assert.equal(michi61TailMetadata(u(t(w),t('Show more')),w),' c=label-only');
assert.equal(michi61TailMetadata(u(t(w),t('private')),w),' c=unknown');
'''
        subprocess.run(['node','-e',mock+helper+checks],check=True,timeout=15)
    def test_metadata_allowlist(self):
        good='RECEIPT58 mode=semantic prefix=1 exact=0 editor=empty w=1911 i=1921:1911:0:es t=1920:1911:0:ea c=role; no repetir'
        self.assertEqual(kit.michi58_receipt_note(good),good.split(';')[0])
        self.assertEqual(kit.michi58_receipt_note(good.replace('c=role','c=private')),'')

class Michi62ForegroundDiagnostic(unittest.TestCase):
    identity=('org.kde.konsole',':1.42','/Sessions/1','/Windows/1')
    xml='<node><interface name="org.kde.konsole.Session"><method name="foregroundProcessId"><arg type="i" direction="out"/></method><method name="close"/></interface></node>'
    def probe(self,xml=None,samples=(('123','agy_name'),('123','agy_name')),pids=('42','42'),identities=None):
        from types import SimpleNamespace
        def response(text): return SimpleNamespace(returncode=0,stdout=text)
        with patch.object(kit,'eyes_identity',side_effect=identities or [self.identity]*4),patch.object(kit.shutil,'which',return_value='/usr/bin/qdbus6'),patch.object(kit,'run',side_effect=[response(self.xml if xml is None else xml),response(pids[0]),response(pids[1])]) as run,patch.object(kit,'michi62_foreground_sample',side_effect=samples):
            result=kit.michi62_foreground_kind(self.identity)
        methods=[call.args[0][-1] for call in run.call_args_list]
        return result,methods
    def test_fixed_read_only_method_and_stable_process(self):
        result,methods=self.probe()
        self.assertEqual(result,'agy_name')
        self.assertEqual(methods,['org.freedesktop.DBus.Introspectable.Introspect']+['org.kde.konsole.Session.foregroundProcessId']*2)
    def test_wrong_signature_never_calls_pid(self):
        result,methods=self.probe(xml=self.xml.replace('direction="out"','direction="in"'))
        self.assertEqual(result,'unknown');self.assertEqual(len(methods),1)
    def test_changed_identity_never_calls_pid(self):
        result,methods=self.probe(identities=[self.identity,('org.kde.konsole',':1.43','/Sessions/1','/Windows/1')])
        self.assertEqual(result,'unknown');self.assertEqual(len(methods),1)
    def test_changed_process_or_missing_sample_is_unknown(self):
        for kwargs in ({'pids':('42','43')},{'samples':(('123','agy_name'),('124','agy_name'))},{'samples':(None,None)}):
            with self.subTest(kwargs=kwargs): self.assertEqual(self.probe(**kwargs)[0],'unknown')
    def test_shell_and_other_are_only_names(self):
        for kind in ('shell_name','other'):
            self.assertEqual(self.probe(samples=(('123',kind),('123',kind)))[0],kind)
    def test_invalid_pid_not_read(self):
        with patch.object(kit,'Path') as p:
            self.assertIsNone(kit.michi62_foreground_sample('../self'));p.assert_not_called()
    def test_close_report_remains_ineligible_with_foreground_hint(self):
        board='## En curso\n(nada)\n## Pendientes\n(nada)\n## Bloqueados\n(nada)\n'
        with contextlib.closing(sqlite3.connect(':memory:')) as d:
            d.execute('CREATE TABLE flow_launch(state TEXT)')
            with patch.object(kit,'delivery_target',return_value=NEW),patch.object(kit,'refresh_agents',return_value=(None,COMMIT)),patch.object(kit,'phase0',return_value={'ia-ag1'}),patch.object(kit,'blob',return_value=board),patch.object(kit,'eyes_identity',return_value=self.identity),patch.object(kit,'michi53_process_capability',return_value={'konsole':'verified','foreground_pid_method':'advertised'}),patch.object(kit,'michi62_foreground_kind',return_value='agy_name'),patch.object(kit,'delivery_db',return_value=d),patch.object(kit,'michi13_guards',return_value={}):
                result=kit.michi53_close_status(NEW)
        self.assertEqual(result['foreground_kind'],'agy_name');self.assertFalse(result['close_eligible']);self.assertEqual(result['agent_idle'],'unknown');self.assertEqual(result['context_saved'],'unknown');self.assertEqual(result['local_work_saved'],'unknown')


class Michi63InterfaceGate(unittest.TestCase):
    identity=('org.kde.konsole',':1.42','/Sessions/3','/Windows/1')
    def test_shell_blocks_manual_and_visual_dispatch(self):
        with patch.object(kit,'michi63_interface_kind',return_value='shell_name'):
            for visual in (False,True):
                with self.assertRaises(kit.OperationError) as e: kit.michi63_require_interface('ia-ag1',visual)
                self.assertEqual(e.exception.code,'AGENT_INTERFACE_SHELL')
    def test_ambiguous_auto_fails_and_manual_review_remains(self):
        for kind in ('other','unknown'):
            with patch.object(kit,'michi63_interface_kind',return_value=kind):
                kit.michi63_require_interface('ia-ag1',False)
                with self.assertRaises(kit.OperationError) as e: kit.michi63_require_interface('ia-ag1',True)
                self.assertEqual(e.exception.code,'AGENT_INTERFACE_UNKNOWN')
    def test_identity_change_blocks_both_paths(self):
        with patch.object(kit,'eyes_identity',side_effect=[self.identity,self.identity,('org.kde.konsole',':1.43','/Sessions/3','/Windows/1')]),patch.object(kit,'michi53_process_capability',return_value={'konsole':'verified','foreground_pid_method':'advertised'}),patch.object(kit,'michi62_foreground_kind',return_value='agy_name'):
            self.assertEqual(kit.michi63_interface_kind('ia-ag1'),'identity_unknown')
        with patch.object(kit,'michi63_interface_kind',return_value='identity_unknown'):
            for visual in (False,True):
                with self.assertRaises(kit.OperationError) as e: kit.michi63_require_interface('ia-ag1',visual)
                self.assertEqual(e.exception.code,'AGENT_TAB_UNVERIFIED')
    def test_name_hint_is_not_readiness_and_other_agents_unchanged(self):
        with patch.object(kit,'michi63_interface_kind',return_value='agy_name') as probe:
            kit.michi63_require_interface('ia-ag1',True)
            kit.michi63_require_interface('app-cx1',False)
            probe.assert_called_once_with('ia-ag1')
    def test_dispatch_rechecks_before_any_reservation_or_send(self):
        task=('K-E099','nuevo')
        with contextlib.closing(sqlite3.connect(':memory:')) as db,contextlib.ExitStack() as st:
            db.execute('CREATE TABLE dispatched(agent TEXT, task TEXT)')
            mocks={n:st.enter_context(patch.object(kit,n,**kw)) for n,kw in {
                'michi55_task_allowed':{'return_value':True},'next_task':{'return_value':task},
                'open_tabs':{'return_value':{'ia-ag1'}},'active_scope':{'return_value':None},
                'select_agent_tab':{'return_value':True},'dialog':{'return_value':True},
                'refresh_agents':{'return_value':('repo',COMMIT)},'checked_script':{'return_value':'test-script'},
                'michi63_interface_kind':{'side_effect':['agy_name','shell_name']},'run':{},'speak':{},
            }.items()}
            with self.assertRaises(kit.OperationError) as e: kit.dispatch_pending(db,'repo',COMMIT,'ia-ag1',task)
            self.assertEqual(e.exception.code,'AGENT_INTERFACE_SHELL')
            self.assertEqual(mocks['michi63_interface_kind'].call_count,2)
            mocks['dialog'].assert_called_once();mocks['run'].assert_not_called();mocks['speak'].assert_not_called()
            self.assertEqual(db.execute('SELECT * FROM dispatched').fetchall(),[])
    def test_shell_reuse_is_not_session_unknown(self):
        with patch.object(kit,'phase0',return_value={'ia-ag1'}),patch.object(kit,'board',return_value=(False,[])),patch.object(kit,'eyes_identity',return_value=self.identity),patch.object(kit.shutil,'which',return_value='/usr/bin/qdbus6'),patch.object(kit,'run',return_value=types.SimpleNamespace(returncode=0,stdout='42')),patch.object(kit.Path,'read_text',return_value='konsole'),patch.object(kit,'michi62_foreground_kind',return_value='shell_name'):
            with self.assertRaises(kit.OperationError) as e: kit.michi30_verify_reusable_agent('repo',COMMIT,{'ia-ag1':'nuevo'})
            self.assertEqual(e.exception.code,'SESSION_AGENT_SHELL')
            e.exception.michi42_stage='identity'
            self.assertIn('Código: SESSION_AGENT_SHELL.',kit.michi22_session_failure(e.exception))


class Michi64ReadReceiptDiagnostics(unittest.TestCase):
    def test_read_marker_metadata_only_and_no_receipt_change(self):
        import shutil
        if not shutil.which('node'): self.skipTest('node no disponible')
        js=kit.FIREFOX_FILES['content.js']
        helper=js[js.index('function michi60Difference('):js.index('async function deliver(m)')]
        mock=r'''const assert=require('node:assert/strict');const norm=s=>s.replace(/\s+/g,' ').trim();
const markerPrefix=(s,m)=>norm(s||'')===m||norm(s||'').startsWith(m+' ');
const transcriptSelector='root',semanticUserSelector='user';const visible=()=>true;
let users=[],prefix=1,exact=0;const root={querySelectorAll:()=>users};const document={querySelectorAll:()=>[root]};
const composer=()=>({});const text=()=>'';const matchingUserCount=(m,k,e=false)=>e?exact:prefix;
'''
        checks=r'''
const m='KITLOCAL-ID: read-'+'a'.repeat(32),w=m+' private-payload';users=[{innerText:m+' private-payloa',textContent:w+'!'}];
let r=michi58ReceiptDiagnostic(w,m);assert.match(r,/^RECEIPT58 mode=semantic prefix=1 exact=0 editor=empty w=\d+ i=\d+:\d+:\d+:[eszapu]{2} t=\d+:\d+:\d+:[eszapu]{2}$/);assert.ok(!r.includes('private'));
assert.equal(michi60ReceiptDetail(w,'KITLOCAL-ID: read-'+'a'.repeat(31)),'');
assert.equal(michi60ReceiptDetail(w,'KITLOCAL-ID: update-'+'a'.repeat(32)),'');
exact=1;assert.ok(!michi58ReceiptDiagnostic(w,m).includes(' w='));exact=0;prefix=2;assert.ok(!michi58ReceiptDiagnostic(w,m).includes(' w='));
users.push(users[0]);assert.equal(michi60ReceiptDetail(w,m),'');
'''
        subprocess.run(['node','-e',mock+helper+checks],check=True,timeout=15)


class Michi65CheckoutDiagnostic(unittest.TestCase):
    def test_fixed_scope_and_unknown_without_clone(self):
        from unittest.mock import patch
        import tempfile, os
        from pathlib import Path
        with tempfile.TemporaryDirectory() as t, patch.object(kit,'ROOT',Path(t)/'repo'), patch.object(kit.subprocess,'run') as run:
            self.assertEqual(kit.michi65_agent_checkout('a'*40),{'checkout':'unknown','checkout_relation':'unknown'})
            self.assertEqual(kit.michi65_agent_checkout('bad'),{'checkout':'unknown','checkout_relation':'unknown'})
            run.assert_not_called()
    def test_clean_dirty_non_main_and_ahead(self):
        from unittest.mock import patch
        import tempfile, os
        from pathlib import Path
        from types import SimpleNamespace
        with tempfile.TemporaryDirectory() as t, patch.object(kit,'ROOT',Path(t)/'repo'):
            p=Path(t)/'agentes'/'ia-ag1'; (p/'.git').mkdir(parents=True)
            state={'head':'a'*40,'branch':b'refs/heads/main\n','status':b'','ancestor':0}
            def run(argv,**kw):
                self.assertEqual(argv[0],'/usr/bin/git'); self.assertEqual(kw['cwd'],p); self.assertEqual(kw['env']['GIT_OPTIONAL_LOCKS'],'0')
                self.assertIn('--no-optional-locks',argv)
                if '--show-toplevel' in argv: out=os.fsencode(p)+b'\n'
                elif 'rev-parse' in argv: out=state['head'].encode()+b'\n'
                elif 'symbolic-ref' in argv: out=state['branch']
                elif 'status' in argv: out=state['status']
                elif 'merge-base' in argv: return SimpleNamespace(returncode=state['ancestor'],stdout=b'')
                else: self.fail('unexpected query')
                return SimpleNamespace(returncode=0,stdout=out)
            with patch.object(kit.subprocess,'run',side_effect=run), patch.object(kit,'michi66_cached_ancestor',return_value=False):
                self.assertEqual(kit.michi65_agent_checkout('a'*40),{'checkout':'clean_snapshot','checkout_relation':'equal_main'})
                state['status']=b'?? private\0'; state['branch']=b'refs/heads/ia-ag1/test\n'
                self.assertEqual(kit.michi65_agent_checkout('a'*40),{'checkout':'dirty','checkout_relation':'non_main'})
                state.update(head='b'*40,branch=b'refs/heads/main\n',status=b'')
                self.assertEqual(kit.michi65_agent_checkout('a'*40)['checkout_relation'],'ancestor_main')
                state['ancestor']=128
                self.assertEqual(kit.michi65_agent_checkout('a'*40)['checkout_relation'],'unknown')
    def test_no_start_or_close_authority(self):
        import inspect
        body=inspect.getsource(kit.michi53_close_status)
        self.assertIn("'close_eligible':False",body)
        self.assertIn("'local_work_saved':'unknown'",body)
        self.assertIn('michi65_agent_checkout(sha)',body)


class Michi66CachedAncestry(unittest.TestCase):
    def test_verified_cache_with_real_git(self):
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        if not Path('/usr/bin/git').is_file(): self.skipTest('git no disponible')
        with tempfile.TemporaryDirectory() as t, patch.object(kit,'DATA',Path(t)):
            p=Path(t)/'agents.git'
            def g(*args,input=None):
                return subprocess.run(['/usr/bin/git',*args],cwd=t,input=input,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True,env={'PATH':'/usr/bin','HOME':t,'GIT_AUTHOR_NAME':'Test','GIT_AUTHOR_EMAIL':'test@example.invalid','GIT_COMMITTER_NAME':'Test','GIT_COMMITTER_EMAIL':'test@example.invalid','GIT_CONFIG_NOSYSTEM':'1'}).stdout.strip().decode()
            g('init','--bare',str(p)); tree=g('--git-dir='+str(p),'mktree',input=b'')
            a=g('--git-dir='+str(p),'commit-tree',tree,input=b'a\n')
            b=g('--git-dir='+str(p),'commit-tree',tree,'-p',a,input=b'b\n')
            g('--git-dir='+str(p),'update-ref','refs/heads/main',b)
            self.assertTrue(kit.michi66_cached_ancestor(a,b))
            self.assertFalse(kit.michi66_cached_ancestor(b,a))
            self.assertFalse(kit.michi66_cached_ancestor('f'*40,b))
            (p/'shallow').write_text(a+'\n')
            self.assertFalse(kit.michi66_cached_ancestor(a,b))
    def test_fallback_does_not_certify_work(self):
        import inspect
        s=inspect.getsource(kit.michi65_agent_checkout)
        self.assertIn("result['checkout_relation']=='unknown'",s)
        self.assertIn('michi66_cached_ancestor(before[0],main_sha)',s)
        self.assertIn('if before!=sample()',s)
        self.assertIn('GIT_NO_LAZY_FETCH',s)
        self.assertIn('GIT_NO_REPLACE_OBJECTS',s)


class Michi67ReadParts(unittest.TestCase):
    def test_exact_reassembly_and_bounds(self):
        import re
        group='read-'+'a'*32
        base='b'*40
        body='<<<KIT-READ-RESULT>>>\nRepositorio: JP-777/ClassProject\nBase: '+base+'\n'+('á😀 texto\n'*1400)+'x'*5000+'\n<<<END-KIT-READ-RESULT>>>\n'
        parts=kit.delivery_parts(group,body)
        self.assertGreater(len(parts),1)
        rebuilt=[]
        for i,(ident,message) in enumerate(parts,1):
            self.assertEqual(ident,f'{group}-p{i:04d}')
            self.assertIn(f'Parte {i}/{len(parts)} · SHA {base}',message)
            self.assertLessEqual(len(('KITLOCAL-ID: '+ident+'\n\n'+message).encode('utf-16-le'))//2,4000)
            self.assertTrue(message.endswith('\n<<<FIN-PARTE>>>'))
            rebuilt.append(message.split('\n<<<PARTE>>>\n',1)[1][:-len('\n<<<FIN-PARTE>>>')])
        self.assertEqual(''.join(rebuilt),body)
        self.assertEqual(kit.delivery_parts(group,body),parts)
    def test_short_and_other_deliveries_unchanged(self):
        group='read-'+'c'*32
        short='😀'*1800
        self.assertEqual(kit.delivery_parts(group,short),[(group,short)])
        self.assertGreater(len(kit.delivery_parts(group,short+'😀')),1)
        other='op-status-'+'d'*32
        body='x'*10321
        self.assertEqual(kit.delivery_parts(other,body),[(other,body)])
        self.assertEqual(kit.delivery_parts('read-invalid',body),[('read-invalid',body)])
    def test_long_single_line_and_sparse_newline(self):
        group='read-'+'e'*32
        body='a\n'+'😀'*5000
        parts=kit.delivery_parts(group,body)
        self.assertEqual(len(parts),3)
        self.assertTrue(all(len(m.encode('utf-16-le'))//2<4000 for _,m in parts))


class Michi68ShellSnapshot(unittest.TestCase):
    def test_metadata_only_candidate_and_negative_cases(self):
        from pathlib import Path
        if not Path('/usr/bin/bash').is_file(): self.skipTest('bash no disponible')
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); clone=root/'agentes'/'ia-ag1'; clone.mkdir(parents=True)
            proc=root/'proc'; p=proc/'42'; task=p/'task'/'42'; task.mkdir(parents=True)
            (p/'exe').symlink_to('/usr/bin/bash'); (p/'cwd').symlink_to(clone)
            (task/'children').write_text('')
            def statline(state='S',foreground='42'):
                f=[state,'1','42','42','34816',foreground]+['0']*13+['123']
                (p/'stat').write_text('42 (bash) '+' '.join(f))
            with patch.object(kit,'ROOT',root/'repo'):
                statline(); self.assertEqual(kit.michi68_shell_sample('42',proc)[1],'shell_candidate_snapshot')
                (task/'children').write_text('43 '); self.assertIsNone(kit.michi68_shell_sample('42',proc))
                (task/'children').write_text(''); statline(foreground='43'); self.assertEqual(kit.michi68_shell_sample('42',proc)[1],'shell_not_foreground')
                statline(state='R'); self.assertEqual(kit.michi68_shell_sample('42',proc)[1],'shell_not_waiting')
                statline(); (p/'cwd').unlink(); (p/'cwd').symlink_to(root); self.assertEqual(kit.michi68_shell_sample('42',proc)[1],'shell_cwd_other')
                (p/'exe').unlink(); self.assertIsNone(kit.michi68_shell_sample('42',proc))
                self.assertIsNone(kit.michi68_shell_sample('../self',proc))
    def test_double_sample_dbus_and_no_authorization(self):
        ident=Michi62ForegroundDiagnostic.identity; xml=Michi62ForegroundDiagnostic.xml
        sample=('123','shell_candidate_snapshot',('42','42','34816','42'))
        def probe(samples):
            replies=[types.SimpleNamespace(returncode=0,stdout=x) for x in (xml,'42','42')]
            with patch.object(kit,'eyes_identity',return_value=ident),patch.object(kit.shutil,'which',return_value='/usr/bin/qdbus6'),patch.object(kit,'run',side_effect=replies) as r:
                result=kit.michi62_foreground_kind(ident,sampler=__import__('unittest.mock',fromlist=['Mock']).Mock(side_effect=samples))
                self.assertEqual(len(r.call_args_list),3)
                return result
        self.assertEqual(probe([sample,sample]),'shell_candidate_snapshot')
        self.assertEqual(probe([sample,('124',*sample[1:])]),'unknown')
        self.assertIn("'close_eligible':False",__import__('inspect').getsource(kit.michi53_close_status))


class Michi69DescendantMetadata(unittest.TestCase):
    def test_bounded_descendants_and_name_only(self):
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            def proc(pid,ppid,name,children='',start='123'):
                p=root/pid; task=p/'task'/pid; task.mkdir(parents=True,exist_ok=True)
                (task/'children').write_text(children)
                f=['S',ppid,pid,pid,'34816',pid]+['0']*13+[start]
                (p/'stat').write_text(pid+' ('+name+') '+' '.join(f))
            proc('42','1','bash','43 '); proc('43','42','bash','44 '); proc('44','43','agy')
            a=kit.michi69_shell_children('42',root)
            self.assertEqual(a[0],'shell_descendant_agy_name')
            proc('44','43','other'); self.assertEqual(kit.michi69_shell_children('42',root)[0],'shell_children_present')
            proc('44','99','agy'); self.assertIsNone(kit.michi69_shell_children('42',root))
            proc('44','43','agy','42 '); self.assertIsNone(kit.michi69_shell_children('42',root))
            proc('44','43','agy',start='124'); self.assertNotEqual(kit.michi69_shell_children('42',root),a)
            (root/'42'/'task'/'45').mkdir(); self.assertEqual(kit.michi69_shell_children('42',root)[0],'shell_threads_present')
    def test_unavailable_or_over_limit_fails_closed(self):
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); task=root/'42'/'task'/'42'; task.mkdir(parents=True)
            (task/'children').write_text('43 '); self.assertIsNone(kit.michi69_shell_children('42',root))
            (task/'children').write_text(' '.join(str(i) for i in range(43,70))); self.assertIsNone(kit.michi69_shell_children('42',root))
            (task/'children').write_text(''); self.assertEqual(kit.michi69_shell_children('42',root),('shell_candidate_snapshot',()))


class Michi70MetadataWatchdog(unittest.TestCase):
    def node(self,script):
        import shutil
        if not shutil.which('node'): self.skipTest('Node no disponible')
        subprocess.run(['node','-e',script],check=True,timeout=15)
    def test_background_metadata_without_focus_and_guards(self):
        js=kit.FIREFOX_FILES['background.js']; js=js[js.index('async function michi70MetadataWatchdog'):js.index('async function michi26Watchdog')]
        self.node("""const assert=require('node:assert/strict');let michi26Session={url:'chat',lease:'lease',startTime:1};const s=michi26Session;let status={ok:true,target:'chat',watchdogLease:'lease',watchdogSource:'kit',watchdogCaptureAllowed:false,watchdogMode:'development',guiBusy:false};let tabs=[{id:1,url:'chat'}],probe={turn:'turn-abcdefgh',reason:'no_command',observedAt:2},calls=[],fresh=status;const canonical=x=>x;const browser={tabs:{query:async()=>tabs,get:async()=>tabs[0],sendMessage:async(id,m)=>{assert.equal(m.metadataOnly,true);return probe;}}};const native=async m=>{calls.push(m);return m.op==='peek'?fresh:m.op==='watchdogObserve'?{action:'emit'}:{ok:true,emitted:true};};const badge=async()=>{};
"""+js+"""(async()=>{assert.equal(await michi70MetadataWatchdog(status,tabs[0],s),true);assert.equal(calls.at(-1).image,null);calls=[];tabs.push({id:2,url:'chat'});assert.equal(await michi70MetadataWatchdog(status,tabs[0],s),false);assert.equal(calls.length,0);tabs.pop();fresh={...status,watchdogLease:'changed'};assert.equal(await michi70MetadataWatchdog(status,tabs[0],s),false);assert.ok(!calls.some(x=>x.op==='watchdogEmit'));calls=[];assert.equal(await michi70MetadataWatchdog({...status,watchdogCaptureAllowed:true},tabs[0],s),false);assert.equal(calls.length,0);})().catch(e=>{console.error(e);process.exitCode=1;});""")
    def test_development_receipt_probe_and_exclusions(self):
        js=kit.FIREFOX_FILES['content.js']; js=js[js.index('function michi26Probe('):js.index('// Observe without issuing operations')]
        self.node("""const assert=require('node:assert/strict');let focused=false,ready=true,user='KITLOCAL-ID: read-example',body='DESARROLLO EN CURSO.',codes=[];const canonical=()=> 'chat',delivering=false,busy=()=>false,focusedPage=()=>focused,readyState=(target,requireFocus=true)=>({ok:ready&&(!requireFocus||focused)}),michi26Track={url:'chat',fresh:'turn-abcdefgh',freshAt:2};const semanticUserSelector='user',visible=()=>true,norm=s=>s.trim(),codeText=x=>x,isAutoBlock=x=>x==='operation',michi21Assessment=()=>false,michi26Live=()=>true;const semanticSnapshot=()=>({valid:true,key:'turn-abcdefgh',complete:true,turn:{querySelectorAll:()=>[{innerText:user}]},body:{innerText:body},codes});
"""+js+"""const m={target:'chat',metadataOnly:true};assert.equal(michi26Probe(m).reason,'no_command');assert.equal(michi26Probe(m).image,false);assert.equal(michi26Probe({target:'chat'}),null);body='Recibo confirmado.';assert.equal(michi26Probe(m),null);body='DESARROLLO EN CURSO.';user='KITLOCAL-ID: watchdog-example';assert.equal(michi26Probe(m),null);user='KITLOCAL-ID: read-example';ready=false;assert.equal(michi26Probe(m),null);ready=true;focused=true;codes=['operation'];assert.equal(michi26Probe({target:'chat'}).reason,'no_activity');""")


class Michi71EyesReceipt(unittest.TestCase):
    def test_selection_and_preview_declined(self):
        with patch.object(kit,'delivery_target',return_value=NEW),patch.object(kit,'select_agent_tab',return_value=True),patch.object(kit,'michi72_eyes_selection',return_value='selection_declined'),patch.object(kit,'eyes_portal_capture') as portal:
            self.assertEqual(kit.eyes_capture(),'selection_declined');portal.assert_not_called()
        with tempfile.TemporaryDirectory() as td,patch.object(kit,'DATA',pathlib.Path(td)),patch.object(kit,'delivery_target',return_value=NEW),patch.object(kit,'select_agent_tab',return_value=True),patch.object(kit,'michi72_eyes_selection',return_value='approved'),patch.object(kit,'eyes_portal_capture',return_value=b'png'),patch.object(kit,'eyes_image',return_value=b'jpeg'),patch.object(kit,'eyes_preview',return_value=None),patch.object(kit,'eyes_queue') as q:
            self.assertEqual(kit.eyes_capture(),'preview_declined');q.assert_not_called()
    def test_receipt_target_dedupe_and_no_raw_error(self):
        with tempfile.TemporaryDirectory() as td,patch.object(kit,'DATA',pathlib.Path(td)):
            with contextlib.closing(kit.delivery_db()) as d,d:
                d.execute("INSERT OR REPLACE INTO settings VALUES ('target',?)",(NEW,))
                self.assertFalse(kit.michi71_eyes_result(d,OLD,'op-wrong','failed'))
                self.assertTrue(kit.michi71_eyes_result(d,NEW,'op-one','CAPTURE_CANCELLED'))
                self.assertTrue(kit.michi71_eyes_result(d,NEW,'op-one','CAPTURE_CANCELLED'))
                self.assertFalse(kit.michi71_eyes_result(d,NEW,'op-one','queued_auto'))
                self.assertTrue(kit.michi71_eyes_result(d,NEW,'op-two','secret raw error'))
                rows=d.execute('SELECT id,target,message,state FROM jobs ORDER BY rowid').fetchall()
                self.assertEqual(len(rows),2);self.assertIn('CAPTURE_CANCELLED',rows[0][2]);self.assertIn('unknown',rows[1][2]);self.assertNotIn('secret raw error',rows[1][2]);self.assertTrue(all(r[0].startswith('michi-query-') and r[1]==NEW and r[3]=='pending' for r in rows))
                self.assertEqual(d.execute('SELECT COUNT(*) FROM images').fetchone()[0],0)
    def test_native_cancel_and_failure_without_doctor(self):
        with tempfile.TemporaryDirectory() as td,patch.object(kit,'DATA',pathlib.Path(td)),patch.object(kit,'log'),patch.object(kit,'delivery_target',return_value=NEW),patch.object(kit,'report_operation_failure'):
            for i,result in enumerate(('selection_declined',kit.OperationError('CAPTURE_TIMEOUT','raw private error'))):
                ident='op-'+str(uuid.uuid4())
                with contextlib.closing(kit.delivery_db()) as d,d:
                    d.execute("INSERT OR REPLACE INTO settings VALUES ('target',?)",(NEW,));d.execute("INSERT INTO outgoing (id,target,payload,state) VALUES (?,?,?,'pending')",(ident,NEW,kit.EYES_REQUEST))
                kw={'side_effect':result} if isinstance(result,Exception) else {'return_value':result}
                with patch.object(kit,'handle',**kw):kit.process_outgoing(None)
                with contextlib.closing(kit.delivery_db()) as d:
                    self.assertEqual(d.execute('SELECT state FROM outgoing WHERE id=?',(ident,)).fetchone()[0],'failed' if i else 'processed')
                    msg=d.execute('SELECT message FROM jobs WHERE target=? ORDER BY rowid DESC LIMIT 1',(NEW,)).fetchone()[0];self.assertIn('CAPTURE_TIMEOUT' if i else result,msg);self.assertNotIn('raw private error',msg)


class Michi72EyesSelection(unittest.TestCase):
    def test_manual_outcomes_and_fail_closed(self):
        for accepted,outcome,expected in ((True,'approved_manual','approved'),(False,'declined','selection_declined'),(False,'expired','selection_expired'),(True,'approved_timer','selection_dialog_failed'),(True,None,'selection_dialog_failed'),(False,None,'selection_dialog_failed'),(False,'approved_manual','selection_dialog_failed')):
            def fake(*args,**kwargs):
                self.assertIs(kwargs['manual'],True)
                if outcome is not None: kwargs['outcome_record']['outcome']=outcome
                return accepted
            with patch.object(kit,'timed_dialog',side_effect=fake):
                self.assertEqual(kit.michi72_eyes_selection(),expected)
        with patch.object(kit,'timed_dialog',side_effect=RuntimeError('private')),patch.object(kit,'log') as log:
            self.assertEqual(kit.michi72_eyes_selection(),'selection_dialog_failed')
            self.assertNotIn('private',str(log.call_args))
    def test_no_portal_without_manual_approval(self):
        for result in ('selection_declined','selection_expired','selection_dialog_failed'):
            with patch.object(kit,'delivery_target',return_value=NEW),patch.object(kit,'select_agent_tab',return_value=True),patch.object(kit,'michi72_eyes_selection',return_value=result),patch.object(kit,'eyes_portal_capture') as portal:
                self.assertEqual(kit.eyes_capture(),result);portal.assert_not_called()
    def test_expiry_path_sets_outcome_without_changing_approval_mode(self):
        import inspect
        src=inspect.getsource(kit.timed_dialog)
        self.assertIn("finish(False, outcome='expired')",src)
        self.assertIn("approval_record['mode']='cancelled' if not ok",src)
        self.assertIn("if not manual:",src)
        self.assertIn("outcome_record['outcome']",src)


class Michi73ReadLiteral(unittest.TestCase):
    def test_literal_wire_and_exact_receipt(self):
        import shutil
        if not shutil.which('node'): self.skipTest('node no disponible')
        js=kit.FIREFOX_FILES['content.js']
        helper=js[js.index('function michi54ReceivedText('):js.index('// .58: bounded receipt diagnostics')]
        mock=r"""const assert=require('node:assert/strict');
const norm=s=>s.replace(/\s+/g,' ').trim();
let users=[];
function matchingUserCount(m,k,exact=false){return users.filter(u=>norm(u)===norm(m)||(!exact&&(norm(u)===k||norm(u).startsWith(k+' ')))).length;}
"""
        checks=r"""
const id='read-'+'a'.repeat(32), marker='KITLOCAL-ID: '+id;
const raw=marker+'\n\n<<<KIT-READ-RESULT>>>\nBase: '+'b'.repeat(40)+'\nReferencia: `docs/comunicaciones/README.md`.\n<<<END-KIT-READ-RESULT>>>\n';
const wire=michi73ReadWire(raw,marker);
assert.equal(wire,marker+'\n\n```\n'+raw.slice(marker.length+2)+'```');
for(const u of [raw,wire]) {users=[u];assert.equal(michi54ReceivedText(raw,marker),true);}
for(const u of [raw.replace(/`/g,''),wire.replace('README.md','README2.md'),wire.slice(0,-20),wire+' extra']) {users=[u];assert.equal(michi54ReceivedText(raw,marker),false);}
users=[raw,wire];assert.equal(michi54ReceivedText(raw,marker),false);
users=[wire,marker];assert.equal(michi54ReceivedText(raw,marker),false);
users=[];assert.equal(michi54ReceivedText(raw,marker),false);
const other='KITLOCAL-ID: op-status-'+'a'.repeat(32);assert.equal(michi73ReadWire(raw.replace(marker,other),other),raw.replace(marker,other));
assert.equal(michi73ReadWire(marker+'\n\nother',marker),marker+'\n\nother');
const partMarker=marker+'-p0001';
const part=partMarker+'\n\nKIT LOCAL · Entrega '+id+' · Parte 1/2 · SHA '+'b'.repeat(40)+'\nNo proceses ni respondas con operaciones hasta recibir todas las partes.\n<<<PARTE>>>\n``````\n~~~\n`texto`\n<<<FIN-PARTE>>>';
const partWire=michi73ReadWire(part,partMarker);
assert.equal(partWire,partMarker+'\n\n```````\n'+part.slice(partMarker.length+2)+'\n```````');
const long=raw.replace('Referencia:', 'Bloque: **negrita**\n```text\nabc\n```\n~~~\n'+('línea de prueba\n'.repeat(125))+'Referencia:');
const longWire=michi73ReadWire(long,marker);
assert.equal(longWire,marker+'\n\n````\n'+long.slice(marker.length+2)+'````');
for(const u of [long,longWire]) {users=[u];assert.equal(michi54ReceivedText(long,marker),true);}
for(const u of [longWire.replace('abc','abd'),longWire.slice(0,-1),longWire.replace('````','~~~'),longWire+' extra']) {users=[u];assert.equal(michi54ReceivedText(long,marker),false);}
users=[longWire,longWire];assert.equal(michi54ReceivedText(long,marker),false);
users=[partWire];assert.equal(michi54ReceivedText(part,partMarker),true);
users=[partWire.replace('`texto`','texto')];assert.equal(michi54ReceivedText(part,partMarker),false);
"""
        subprocess.run(['node','-e',mock+helper+checks],check=True,timeout=15)
    def test_transport_keeps_single_click_and_original_receipt(self):
        js=kit.FIREFOX_FILES['content.js'];body=js[js.index('async function deliver(m)'):js.index('// Autocopy is deliberately restricted')]
        self.assertIn('const wire=michi73ReadWire(m.message,marker)',body)
        self.assertIn("document.execCommand('insertText',false,wire)",body)
        self.assertIn('michi42_waitSend(outgoing,p,marker)',body)
        self.assertIn('michi42_sendGuard(outgoing,p,marker)',body)
        self.assertEqual(body.count('button.click()'),1)
        self.assertIn('michi54ReceivedText(m.message,marker)',body)
        self.assertIn('michi58ReceiptDiagnostic(m.message,marker)',body)


class Michi75ExecutableReference(unittest.TestCase):
    def test_match_is_local_reference_not_readiness(self):
        with tempfile.TemporaryDirectory() as d:
            root=pathlib.Path(d); clone=root/'agentes'/'ia-ag1'; clone.mkdir(parents=True)
            binary=root/'agy'; binary.write_bytes(b'fixture'); binary.chmod(0o700)
            other=root/'other'; other.write_bytes(b'fixture'); other.chmod(0o700)
            proc=root/'proc'/'42'; proc.mkdir(parents=True)
            (proc/'exe').symlink_to(binary); (proc/'cwd').symlink_to(clone)
            fields=['S','1','42','42','34816','42']+['0']*13+['123']
            with patch.object(kit,'ROOT',root/'repo'), patch.object(kit.shutil,'which',return_value=str(binary)):
                a=kit.michi75_agy_reference_match(proc,fields,fields)
                self.assertIsNotNone(a)
                bad=fields.copy(); bad[4]='34817'
                self.assertIsNone(kit.michi75_agy_reference_match(proc,bad,fields))
                self.assertIsNone(kit.michi75_agy_reference_match(proc,fields,None))
                (proc/'exe').unlink(); (proc/'exe').symlink_to(other)
                self.assertIsNone(kit.michi75_agy_reference_match(proc,fields,fields))
                (proc/'exe').unlink(); (proc/'exe').symlink_to(binary)
                (proc/'cwd').unlink(); (proc/'cwd').symlink_to(root)
                self.assertIsNone(kit.michi75_agy_reference_match(proc,fields,fields))
            with patch.object(kit.shutil,'which',return_value=None):
                self.assertIsNone(kit.michi75_agy_reference_match(proc,fields,fields))
    def test_unique_descendant_and_stable_fingerprint(self):
        with tempfile.TemporaryDirectory() as d:
            root=pathlib.Path(d)
            def proc(pid,ppid,name,children=''):
                p=root/pid; task=p/'task'/pid; task.mkdir(parents=True,exist_ok=True)
                (task/'children').write_text(children)
                fields=['S',ppid,'42','42','34816','42']+['0']*13+['123']
                (p/'stat').write_text(pid+' ('+name+') '+' '.join(fields))
                return fields
            shell=proc('42','1','bash','43 '); proc('43','42','agy')
            with patch.object(kit,'michi76_agy_reference_status',return_value=('match',(1,2,3,4,5))) as matcher:
                a=kit.michi69_shell_children('42',root,shell)
                self.assertEqual(a[0],'shell_descendant_agy_executable_match')
                self.assertEqual(matcher.call_count,1)
                matcher.return_value=('match',(1,6,3,4,5))
                self.assertNotEqual(a,kit.michi69_shell_children('42',root,shell))
                proc('42','1','bash','43 44 '); proc('44','42','agy')
                self.assertEqual(kit.michi69_shell_children('42',root,shell)[0],'shell_descendant_agy_multiple')
            source=__import__('inspect').getsource(kit.michi53_close_status)
            self.assertIn("'agent_idle':'unknown'",source); self.assertIn("'close_eligible':False",source)
            self.assertNotIn('shell_descendant_agy_executable_match',__import__('inspect').getsource(kit.michi63_require_interface))


class Michi76ReferenceReasons(unittest.TestCase):
    def test_fixed_categories_and_no_sensitive_values(self):
        with tempfile.TemporaryDirectory() as d:
            root=pathlib.Path(d); clone=root/'agentes'/'ia-ag1'; clone.mkdir(parents=True)
            proc=root/'proc'; proc.mkdir(); binary=root/'agy'; binary.write_bytes(b'fixture'); binary.chmod(0o700)
            other=root/'other'; other.write_bytes(b'fixture'); other.chmod(0o700)
            fields=['S','1','42','42','34816','42']+['0']*13+['123']
            with patch.object(kit,'ROOT',root/'repo'), patch.object(kit.shutil,'which',return_value=str(binary)) as which:
                status=lambda f=fields,s=fields: kit.michi76_agy_reference_status(proc,f,s)
                self.assertEqual(status(s=None),('fields_unknown',None))
                bad=fields.copy(); bad[3]='43'; self.assertEqual(status(bad),('session_mismatch',None))
                bad=fields.copy(); bad[4]='34817'; self.assertEqual(status(bad),('tty_mismatch',None))
                which.return_value=None; self.assertEqual(status(),('reference_missing',None))
                which.return_value='agy'; self.assertEqual(status(),('reference_relative',None))
                which.return_value=str(root/'absent'); self.assertEqual(status(),('reference_unavailable',None))
                which.return_value=str(binary); self.assertEqual(status(),('cwd_unavailable',None))
                (proc/'cwd').symlink_to(root); self.assertEqual(status(),('cwd_mismatch',None))
                (proc/'cwd').unlink(); (proc/'cwd').symlink_to(clone); self.assertEqual(status(),('exe_unavailable',None))
                (proc/'exe').symlink_to(other); self.assertEqual(status(),('exe_mismatch',None))
                (proc/'exe').unlink(); (proc/'exe').symlink_to(binary); self.assertEqual(status()[0],'match')
                self.assertIsNotNone(status()[1]); self.assertNotIn(str(root),str(status()))
                clone.rmdir(); self.assertEqual(status(),('clone_unverified',None))
    def test_reason_changes_snapshot_and_never_authorizes(self):
        with tempfile.TemporaryDirectory() as d:
            root=pathlib.Path(d)
            def proc(pid,ppid,name,children=''):
                p=root/pid; task=p/'task'/pid; task.mkdir(parents=True,exist_ok=True)
                (task/'children').write_text(children)
                f=['S',ppid,'42','42','34816','42']+['0']*13+['123']
                (p/'stat').write_text(pid+' ('+name+') '+' '.join(f)); return f
            f=proc('42','1','bash','43 '); proc('43','42','agy')
            with patch.object(kit,'michi76_agy_reference_status',return_value=('reference_missing',None)) as check:
                a=kit.michi69_shell_children('42',root,f)
                self.assertEqual(a[0],'shell_descendant_agy_reference_missing')
                check.return_value=('exe_mismatch',None)
                self.assertNotEqual(a,kit.michi69_shell_children('42',root,f))
                check.return_value=('unrecognized',None)
                self.assertEqual(kit.michi69_shell_children('42',root,f)[0],'shell_descendant_agy_name')
            source=__import__('inspect').getsource(kit.michi63_require_interface)
            self.assertNotIn('MICHI76_AGY_REASONS',source)
            self.assertIn("'close_eligible':False",__import__('inspect').getsource(kit.michi53_close_status))



class Michi77ArchiveIntegrity(unittest.TestCase):
    def test_archive_rewrite_requires_exact_original_hunks(self):
        prefix='docs/comunicaciones/privado/encargos/'
        src=prefix+'activos/K-E999-prueba.md'
        dst=prefix+'terminados/2026-12/K-E999-prueba.md'
        sha='a'*40; old='estado: en-curso\ncontexto conservado\n'; new=old.replace('en-curso','terminado')
        head=f'<<<COMMIT kit: archive\n<<<BASE {sha}\n'
        move=f'<<<MOVER {src} {dst}\n'
        file=lambda text:f'<<<ARCHIVO {dst}\n{text}>>>FIN\n'
        with patch.object(kit,'blob',side_effect=lambda r,s,p:old if p==src else None):
            self.assertFalse(kit.michi21_validate_documents(None,sha,kit.michi21_parse(head+move+file(old)))['explicit'])
            with self.assertRaises(kit.Michi21ValidationError) as error:
                kit.michi21_validate_documents(None,sha,kit.michi21_parse(head+move+file(new)))
            self.assertEqual(error.exception.validator_code,'CONTENT_LOSS')
            a,b,oh,nh,*_=kit.michi21_hunks(old,new)[0]
            edit=f'<<<EDIT {dst} {a} {b} {oh} {nh}>>>\n'
            self.assertTrue(kit.michi21_validate_documents(None,sha,kit.michi21_parse(head+edit+move+file(new)))['explicit'])
            with self.assertRaises(kit.Michi21ValidationError):
                kit.michi21_validate_documents(None,sha,kit.michi21_parse(head+edit+move+file('estado: terminado\n')))
        with patch.object(kit,'blob',return_value=None):
            with self.assertRaises(kit.Michi21ValidationError):
                kit.michi21_validate_documents(None,sha,kit.michi21_parse(head+move+file(new)))



class Michi78ContinuationWatchdog(unittest.TestCase):
    def test_opt_in_native_chain_budget_and_guards(self):
        # Reuse the existing real host database harness, with a controlled clock.
        h=Michi26Watchdog();h.setUp();self.addCleanup(h.doCleanups)
        h.start()
        self.assertFalse(h.obs(reason='continuation')['ok'])
        with contextlib.closing(host.db_open()) as d,d:
            x=json.loads(d.execute("SELECT value FROM settings WHERE key='watchdog_session'").fetchone()[0]);x.update(source='kit',capture_allowed=False,continuation=True,continuation_used=0)
            d.execute("UPDATE settings SET value=? WHERE key='watchdog_session'",(json.dumps(x),))
        self.assertTrue(h.call('peek',url=NEW)['watchdogContinuation'])
        self.assertFalse(h.obs(reason='continuation_retry',parent='fake')['ok'])
        self.assertEqual(h.obs(reason='continuation_retry',parent='watchdog-'+'a'*32)['action'],'continuation_parent_unverified_or_exhausted')
        def emit(turn,parent=None):
            m=dict(turn=turn,reason='continuation_retry' if parent else 'continuation',parent=parent)
            self.assertEqual(h.obs(**m)['action'],'wait');h.clock+=31;h.board();self.assertEqual(h.obs(**m)['action'],'emit')
            self.assertTrue(h.obs('watchdogEmit',image='unused',**m)['emitted']);self.assertEqual(h.obs(**m)['action'],'already_reported')
            job=h.call('peek',url=NEW)['id'];self.assertTrue(job.startswith('watchdog-'));self.assertTrue(h.call('claim',url=NEW,id=job)['ok']);self.assertTrue(h.call('finish',id=job,state='submitted')['ok']);return job
        one=emit('turn-abcdefgh1');two=emit('turn-abcdefgh2',one);three=emit('turn-abcdefgh3',two)
        self.assertEqual(h.obs(turn='turn-abcdefgh4',reason='continuation_retry',parent=three)['action'],'continuation_parent_unverified_or_exhausted')
        self.assertEqual(h.rows('SELECT count(*) FROM images'),[(0,)])
        for i in range(9):emit('turn-more-%08d'%i)
        self.assertEqual(h.obs(turn='turn-more-final',reason='continuation')['action'],'continuation_budget_exhausted')
        h.call('watchdogStop',url=NEW);self.assertFalse(h.obs(reason='continuation')['ok'])
    def test_opt_in_start_parser(self):
        self.assertIsNotNone(kit.MICHI30_WATCHDOG_START_RE.fullmatch('<<<KIT-WATCHDOG-START desarrollo-continuo 30>>>'))
        self.assertIsNone(kit.MICHI30_WATCHDOG_START_RE.fullmatch('<<<KIT-WATCHDOG-START trabajo-continuo 30>>>'))
    def test_probe_baseline_and_own_receipt_only_in_opt_in(self):
        js=kit.FIREFOX_FILES['content.js'];js=js[js.index('function michi26Probe('):js.index('// Observe without issuing operations')]
        script=r"""const assert=require('node:assert/strict');let user='KITLOCAL-ID: read-example',ready=true,complete=true,valid=true;
const canonical=()=> 'chat',delivering=false,busy=()=>false,focusedPage=()=>false,readyState=()=>({ok:ready}),michi26Track={url:'chat',fresh:null,freshAt:0};const semanticUserSelector='user',visible=()=>true,norm=s=>s.trim(),codeText=x=>x,isAutoBlock=()=>false,michi21Assessment=()=>false,michi26Live=()=>false;const semanticSnapshot=()=>({valid,complete,key:'turn-abcdefgh',responseId:'resp-abcdefgh',turn:{querySelectorAll:()=>[{innerText:user}]},body:{innerText:'Recibo confirmado.'},codes:[]});
"""+js+r"""const m={target:'chat',metadataOnly:true,continuation:true,lease:'test-lease',startedAt:1};assert.equal(michi26Probe({target:'chat',metadataOnly:true}),null);let p=michi26Probe(m);assert.equal(p.reason,'continuation');assert.equal(p.image,false);assert.equal(michi26Probe(m).observedAt,p.observedAt);user='KITLOCAL-ID: watchdog-'+'a'.repeat(32)+' texto';p=michi26Probe(m);assert.equal(p.reason,'continuation_retry');assert.equal(p.parent,'watchdog-'+'a'.repeat(32));complete=false;assert.equal(michi26Probe(m),null);complete=true;valid=false;assert.equal(michi26Probe(m),null);valid=true;ready=false;assert.equal(michi26Probe(m),null);"""
        subprocess.run(['node','-e',script],check=True,timeout=15)

if __name__=='__main__': unittest.main(verbosity=2)
