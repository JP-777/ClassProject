"""Offline focused tests; run python test_regression.py (requires Playwright + Chromium for DOM)."""
import importlib.util, pathlib, tempfile, sqlite3, unittest, shutil, contextlib, unittest.mock as mock
HERE=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('kit',HERE/'kit-local.py'); kit=importlib.util.module_from_spec(spec); spec.loader.exec_module(kit)
OLD='https://chatgpt.com/g/project/c/old-chat-1234'; NEW='https://chatgpt.com/g/project/c/new-chat-1234'
class Migration(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.patch=mock.patch.object(kit,'DATA',pathlib.Path(self.temp.name)); self.patch.start(); self.addCleanup(self.patch.stop)
        self.logpatch=mock.patch.object(kit,'log'); self.logpatch.start(); self.addCleanup(self.logpatch.stop)
        self.db=kit.delivery_db(); self.addCleanup(self.db.close)
        self.db.execute("INSERT INTO settings VALUES ('target',?)",(NEW,)); self.db.commit()
    def job(self,id_,state='pending',target=OLD,message='contenido'):
        self.db.execute('INSERT INTO jobs VALUES (?,?,?,?,?)',(id_,target,message,state,'')); self.db.commit()
    def test_transfer_and_backup(self):
        a='read-'+'a'*32; b='poll-error-'+'b'*32; self.job(a); self.job(b); self.job('eyes-'+'c'*32)
        with mock.patch('sys.stdin.isatty',return_value=True), mock.patch('builtins.input',return_value='CONFIRMO'): kit.migrate_deliveries('old-chat-1234')
        self.assertEqual(self.db.execute('SELECT id,target,state FROM jobs ORDER BY rowid').fetchall(),[(a,NEW,'pending'),(b,NEW,'pending'),('eyes-'+'c'*32,OLD,'pending')]); backup=next(kit.DATA.glob('*.bak'))
        with contextlib.closing(sqlite3.connect(backup)) as d: self.assertEqual(d.execute('SELECT DISTINCT target FROM jobs').fetchall(),[(OLD,)])
        self.assertEqual(backup.stat().st_mode&0o777,0o600)
    def test_partial_group(self):
        a='read-'+'a'*32; self.job(a+'-p0001','submitted'); self.job(a+'-p0002'); self.assertEqual(kit.migration_plan(self.db,OLD,NEW),([],[a+'-p0002']))
    def test_inflight(self):
        self.job('read-'+'a'*32,'claimed'); self.assertRaises(kit.KitError,kit.migration_plan,self.db,OLD,NEW)
    def test_uncertain(self):
        self.job('read-'+'a'*32,'uncertain'); self.assertRaises(kit.KitError,kit.migration_plan,self.db,OLD,NEW)
    def test_cancel(self):
        self.job('read-'+'a'*32)
        with mock.patch('sys.stdin.isatty',return_value=True), mock.patch('builtins.input',return_value='NO'): kit.migrate_deliveries('old-chat-1234')
        self.assertEqual(self.db.execute('SELECT target FROM jobs').fetchone(),(OLD,)); self.assertFalse(list(kit.DATA.glob('*.bak')))
    def test_cross_project(self): self.assertRaises(kit.KitError,kit.migration_plan,self.db,OLD,NEW.replace('/project/','/different/'))
    def test_outgoing(self):
        self.db.execute("INSERT INTO outgoing VALUES ('op-x',?,'payload','processing','')",(OLD,)); self.db.commit(); self.assertRaises(kit.KitError,kit.migration_plan,self.db,OLD,NEW)
    def test_changed_during_confirmation(self):
        a='read-'+'a'*32; self.job(a)
        def change(*args): self.db.execute('UPDATE jobs SET message=? WHERE id=?',('changed',a)); self.db.commit(); return 'CONFIRMO'
        with mock.patch('sys.stdin.isatty',return_value=True), mock.patch('builtins.input',side_effect=change): self.assertRaises(kit.KitError,kit.migrate_deliveries,'old-chat-1234')
        self.assertEqual(self.db.execute('SELECT target FROM jobs').fetchone(),(OLD,))

class Host(unittest.TestCase):
    def test_peek_counts_and_order(self):
        spec=importlib.util.spec_from_file_location('host',HERE/'kit-firefox-host.py'); host=importlib.util.module_from_spec(spec); spec.loader.exec_module(host)
        with tempfile.TemporaryDirectory() as td, mock.patch.object(host,'DATA',pathlib.Path(td)), contextlib.closing(host.db_open()) as db:
            db.execute("INSERT INTO settings VALUES ('target',?)",(NEW,))
            db.execute("INSERT INTO jobs VALUES (?,?,?,'pending','')",('poll-error-'+'a'*32,NEW,'poll'))
            db.execute("INSERT INTO jobs VALUES (?,?,?,'pending','')",('read-'+'b'*32,NEW,'read'))
            db.execute("INSERT INTO jobs VALUES (?,?,?,'pending','')",('read-'+'c'*32,OLD,'old'))
            db.commit(); result=host.handle(db,{'op':'peek'})
            self.assertEqual(result['pendingDeliveries'],2); self.assertEqual(result['outgoing'],0); self.assertEqual(result['id'],'read-'+'b'*32)

class DOM(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from playwright.sync_api import sync_playwright
        cls.pw=sync_playwright().start(); cls.browser=cls.pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']); cls.page=cls.browser.new_page()
        cls.js=(HERE/'content.js').read_text()
    @classmethod
    def tearDownClass(cls): cls.browser.close(); cls.pw.stop()
    def load(self,html):
        self.page.set_content(html); self.page.evaluate("window.browser={runtime:{onMessage:{addListener(){}},id:'test'}}"); self.page.add_script_tag(content='(()=>{'+self.js+';window.probe=()=>({ready:readyState(canonical(),false), editor:!!composer(), send:composer()?sendButtons(composer()).length:0});})();')
    def html(self,body='',control='Start Voice',extra='',fieldset=''):
        return f'<fieldset {fieldset}><div class="ProseMirror" role="textbox" data-composer-markdown contenteditable="true" aria-label="Ask ChatGPT">{body}</div><button aria-label="Add files and more">+</button><button aria-label="Dictate">D</button><button aria-label="{control}">X</button>{extra}</fieldset>'
    def probe(self): return self.page.evaluate('probe()')
    def test_empty(self): self.load(self.html()); self.assertTrue(self.probe()['ready']['ok'])
    def test_draft(self): self.load(self.html('Prueba Kit','Send')); r=self.probe(); self.assertEqual(r['send'],1); self.assertFalse(r['ready']['ok'])
    def test_busy(self): self.load(self.html(control='Stop generating')); self.assertFalse(self.probe()['ready']['ok'])
    def test_unknown_control(self): self.load(self.html(control='Unknown')); self.assertFalse(self.probe()['ready']['ok'])
    def test_ambiguous(self): self.load(self.html()+self.html()); self.assertFalse(self.probe()['editor'])
    def test_disabled(self): self.load(self.html(fieldset='disabled')); self.assertFalse(self.probe()['ready']['ok'])
    def test_attachment(self): self.load(self.html(extra='<button aria-label="Remove attachment">X</button>')); self.assertFalse(self.probe()['ready']['ok'])
    def test_unrelated_fieldset(self): self.load('<fieldset><div class="ProseMirror" role="textbox" data-composer-markdown contenteditable="true" aria-label="Ask ChatGPT"></div></fieldset>'); self.assertFalse(self.probe()['editor'])
    def test_legacy(self): self.load('<form><textarea id="prompt-textarea"></textarea><button data-testid="send-button" disabled>Send</button></form>'); self.assertTrue(self.probe()['ready']['ok'])
    def test_old_modern(self): self.load('<div class="ComposerLayoutRoot-x"><div class="ProseMirror" role="textbox" contenteditable="true" aria-label="Ask ChatGPT"></div><button aria-label="Start Voice">V</button></div>'); self.assertTrue(self.probe()['ready']['ok'])
    def test_unknown_editor(self): self.load('<div role="textbox" contenteditable="true"></div>'); self.assertFalse(self.probe()['editor'])
if __name__=='__main__': unittest.main(verbosity=2)
