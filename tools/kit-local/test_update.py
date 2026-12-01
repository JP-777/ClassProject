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

if __name__=='__main__': unittest.main(verbosity=2)
