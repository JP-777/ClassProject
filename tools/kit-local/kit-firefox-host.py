#!/usr/bin/python3
"""Native messaging host: only a private SQLite delivery queue, no shell/network."""
import json, os, re, sqlite3, struct, sys, fcntl, base64, time, hashlib
from contextlib import closing
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit
DATA = Path.home() / '.local/share/kit-local'
EXT = 'kit-local@classproject.local'
REMOTE_COMMANDS = frozenset(['<<<KIT-DIAG-PORTAL>>>', '<<<KIT-TEST>>>', '<<<KIT-AUTOCOPY-TEST>>>', '<<<KIT-AUTOCOPY-TEST-2>>>', '<<<KIT-AUTOCOPY-TEST-3>>>', '<<<KIT-SESSION>>>', '<<<KIT-SESSION-SIMULATION>>>', '<<<KIT-SESSION-SIMULATION-2>>>', '<<<KIT-SEND-TEST>>>', '<<<KIT-ROUNDTRIP-TEST>>>', '<<<KIT-DELIVERY-STATUS>>>', '<<<KIT-COPY-RESULT>>>', '<<<KIT-RESUME-PENDING>>>', '<<<KIT-HISTORY>>>', '<<<KIT-SOUND-TEST>>>', '<<<KIT-SOUND-SETTINGS>>>', '<<<KIT-EYES-CAPTURE>>>', '<<<KIT-EYES-CAPTURE-TEST>>>', '<<<KIT-DIAGNOSTIC-CAPTURE>>>', '<<<KIT-CHECK-AGENT>>>', '<<<KIT-EYES-AUTONOMOUS>>>', '<<<KIT-EYES-AUTONOMOUS-TEST>>>', '<<<KIT-EYES-AUTONOMOUS-STOP>>>', '<<<KIT-SESSION-END>>>', '<<<KIT-OP-STATUS>>>', '<<<KIT-DIAG-MERGE>>>', '<<<KIT-DIAG-FLOW>>>', '<<<KIT-DIAG-DOWNLOAD>>>', '<<<KIT-DIAG-UPDATE>>>', '<<<KIT-DIAG-FOCUS>>>', '<<<KIT-DIAG-LOCAL>>>', '<<<KIT-DIAG-TEST>>>', '<<<KIT-DOWNLOAD-CYCLE-START>>>', '<<<KIT-DOWNLOAD-CYCLE-STOP>>>', '<<<KIT-DIAG-RELOAD>>>', '<<<KIT-DIAG-WATCHDOG>>>'])
DISPATCH_READY_RE = re.compile('<<<KIT-DISPATCH-READY K-E[0-9]{3,8} eyes-[a-f0-9]{32}>>>')

UPDATE_RE = re.compile(r'<<<KIT-UPDATE (0\.3\.0-pre2\.36\.[1-9][0-9]{0,3}) ([a-f0-9]{40}) ([a-f0-9]{64})>>>')

DOWNLOAD_RE = re.compile(r'<<<KIT-DOWNLOAD (kit-local-pre2\.36\.79-generar\.py|michi-download-test-[a-f0-9]{8}\.txt) ([a-f0-9]{64})>>>')


MICHI_MERGE_RE = re.compile(r'<<<KIT-MERGE ([1-9][0-9]{0,8}) ([a-f0-9]{40}) ([a-f0-9]{40}) ([a-f0-9]{64})>>>')
AGENT_PR_REVIEW_RE = re.compile(r'<<<KIT-AGENT-PR-REVIEW ([1-9][0-9]{0,8}) ([a-f0-9]{40}) ([a-f0-9]{40})>>>')
AGENT_PR_MERGE_RE = re.compile(r'<<<KIT-AGENT-PR-MERGE ([1-9][0-9]{0,8}) ([a-f0-9]{40}) ([a-f0-9]{40}) ([a-f0-9]{64})>>>')
RECOVER_FLOW_RE = re.compile(r'<<<KIT-RECOVER-FLOW (update-[a-f0-9]{64}|build-op-[a-f0-9-]{36}) ([a-f0-9]{32})>>>')
QUEUE_RESOLVE_RE = re.compile(r'<<<KIT-DELIVERY-RESOLVE (queue-report-[a-f0-9]{32}) ([A-Za-z0-9_-]{1,180}) (submitted|cancelled|retry)>>>')
WATCHDOG_START_RE = re.compile(r'<<<KIT-WATCHDOG-START (desarrollo|desarrollo-continuo|trabajo) (30|60)>>>')


def download_file(name):
    # Only fixed filename grammar reaches here. No URL or arbitrary path from chat.
    import stat, hashlib
    p=Path.home()/'Downloads'/name
    try:
        fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    except FileNotFoundError: return None
    with os.fdopen(fd,'rb') as f:
        s=os.fstat(f.fileno())
        if not stat.S_ISREG(s.st_mode) or s.st_uid!=os.getuid() or s.st_mode&0o022 or s.st_size>2*1024*1024: raise ValueError('Archivo de descarga no regular')
        b=f.read(2*1024*1024+1)
        if len(b)>2*1024*1024: raise ValueError('Archivo demasiado grande')
        return hashlib.sha256(b).hexdigest()


def download_poll(db,target):
    for id_,name,sha,deadline in db.execute("SELECT id,name,sha,deadline FROM download_attempt WHERE target=? AND state='pending'",(target,)).fetchall():
        try: actual=download_file(name)
        except (OSError,ValueError): actual='invalid'
        if actual==sha: state='verified'; message='Michi Download: archivo descargado e integridad SHA256 verificada: '+name+'. No se ejecutó.'
        elif actual is not None and time.time()>deadline: state='failed'; message='Michi Download: archivo no coincide o no es regular. No ejecutar: '+name+'. Michi Diagnostics: etapa=integrity; motivo='+('invalid_file' if actual=='invalid' else 'hash_mismatch')+'.'
        elif time.time()>deadline: state='failed'; message='Michi Download: descarga no confirmada. Michi Diagnostics: etapa=download; motivo=file_missing_at_deadline. No se repetirá automáticamente.'
        else: continue
        db.execute('UPDATE download_attempt SET state=? WHERE id=?',(state,id_))
        db.execute("INSERT OR IGNORE INTO jobs (id,target,message,state) VALUES (?,?,?,'pending')",('download-'+id_,target,message))


def cycle_claim(db,target,name):
    row=db.execute("SELECT value FROM settings WHERE key='download_cycle'").fetchone()
    try:
        cycle=json.loads(row[0]); valid=cycle['target']==target and bool(boot_id()) and cycle.get('boot')==boot_id() and time.time()<cycle['expires'] and type(cycle['remaining']) is int and 0<cycle['remaining']<=3 and name=='kit-local-pre2.36.'+str(cycle['version'])+'-generar.py'
        return cycle if valid else None
    except (TypeError,ValueError,KeyError,IndexError): return None


def reload_handshake(db,target,m):
    # Marker is written only by the verified installer. No arbitrary reload requests.
    if not target or canonical(m.get('url'))!=target: return {'ok':False}
    try:
        row=db.execute("SELECT value FROM settings WHERE key='reload_pending'").fetchone(); p=json.loads(row[0])
        if p['target']!=target or not re.fullmatch(r'0\.3\.36\.[1-9][0-9]{0,3}',p['version']) or not re.fullmatch(r'[a-f0-9]{64}',p['digest']): return {'ok':False}
    except (TypeError,ValueError,KeyError,IndexError): return {'ok':False}
    version=m.get('version')
    if not isinstance(version,str) or not re.fullmatch(r'0\.3\.36\.[1-9][0-9]{0,3}',version): return {'ok':False}
    if p['state']=='confirmed': return {'ok':True,'action':'none'}
    if time.time()>p['expires']:
        if p['state'] in ('pending','claimed'):
            p['state']='expired'; db.execute("UPDATE settings SET value=? WHERE key='reload_pending'",(json.dumps(p),))
            db.execute("INSERT OR IGNORE INTO jobs (id,target,message,state) VALUES (?,?,?,'pending')",('reload-error-'+p['digest'],target,'Michi Reload: recarga no confirmada antes del plazo; no se repetirá automáticamente. Versión esperada: '+p['version']+'.'))
        return {'ok':False}
    if gui_busy() or paused(db,target) or db.execute("SELECT 1 FROM outgoing WHERE state IN ('pending','processing')").fetchone(): return {'ok':False}
    if db.execute("SELECT 1 FROM jobs WHERE id=? AND target=? AND state='submitted'",('update-installed-'+p['digest'],target)).fetchone() is None: return {'ok':False}
    if version==p['version']:
        if m['op']=='reloadConfirm' and m.get('contentVersion')==version:
            p['state']='confirmed'; db.execute("UPDATE settings SET value=? WHERE key='reload_pending'",(json.dumps(p),))
            db.execute("INSERT OR IGNORE INTO jobs (id,target,message,state) VALUES (?,?,?,'pending')",('reload-confirmed-'+p['digest'],target,'Michi Reload: extensión '+version+' y script del chat confirmados. Permisos de descarga revocados; falta prueba de ida y vuelta.'))
            return {'ok':True,'action':'confirmed'}
        return {'ok':True,'action':'confirm','version':p['version']}
    if p['state']!='pending' or int(version.rsplit('.',1)[1])>=int(p['version'].rsplit('.',1)[1]): return {'ok':False}
    if m['op']=='reloadClaim':
        p['state']='claimed'; db.execute("UPDATE settings SET value=? WHERE key='reload_pending'",(json.dumps(p),))
        return {'ok':True,'action':'reload','version':p['version']}
    return {'ok':True,'action':'claim','version':p['version']}


MICHI_RECOVER_RE = re.compile('<<<KIT-RECOVER-DOWNLOAD (op-[a-f0-9-]{36}) ([a-f0-9]{64})>>>')

MICHI31_REVISION_RE = re.compile(r'<<<KIT-REVISION-PREPARE ([1-9][0-9]{0,8}) ([a-f0-9]{40}) ([a-f0-9]{40}) ([a-f0-9]{64}) ([a-f0-9]{64})>>>')
MICHI31_RECONCILE_RE = re.compile(r'<<<KIT-REVISION-RECONCILE ([a-f0-9]{64})>>>')
MICHI31_REVISION_STATUS = '<<<KIT-REVISION-STATUS>>>'


def download_claim(db,target,m):
    if not target or canonical(m.get('url'))!=target or gui_busy() or paused(db,target): return {'ok':False}
    raw=m.get('payload'); match=DOWNLOAD_RE.fullmatch(raw) if isinstance(raw,str) else None
    id_=m.get('id')
    if not match or not isinstance(id_,str) or not re.fullmatch(r'op-[a-f0-9-]{36}',id_): return {'ok':False}
    row=db.execute("SELECT value FROM settings WHERE key='download_arm'").fetchone()
    try: arm=json.loads(row[0]); valid=arm['target']==target and time.time()<arm['expires']
    except (TypeError,ValueError,KeyError,IndexError): valid=False
    name,sha=match.groups()
    # A registered revision grants only the exact next generator hash and
    # consumes the existing cycle slot; an independent download arm cannot override it.
    if name.startswith('kit-local-pre2.36.') and db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='michi31_revisions'").fetchone():
        branch='kit-local/pre2.36.'+name.split('-')[2].split('.')[-1]
        plan=db.execute("SELECT generator,boot,cycle_expires,expires FROM michi31_revisions WHERE target=? AND branch=? AND state='planned' ORDER BY rowid DESC LIMIT 1",(target,branch)).fetchone()
        if plan:
            grant=cycle_claim(db,target,name)
            if not grant or sha!=plan[0] or boot_id()!=plan[1] or grant['expires']!=plan[2] or time.time()>=plan[3]: return {'ok':False,'error':'Generador de revisión distinto o permiso vencido'}
            valid=False
    cycle=None if valid else cycle_claim(db,target,name)
    if not valid and not cycle: return {'ok':False,'error':'Descarga no autorizada localmente'}
    if db.execute('SELECT 1 FROM download_attempt WHERE id=?',(id_,)).fetchone(): return {'ok':False}
    if os.path.lexists(Path.home()/'Downloads'/name): return {'ok':False,'error':'Archivo ya existente; no se sobrescribe'}
    if valid: db.execute("DELETE FROM settings WHERE key='download_arm'")
    else:
        cycle['remaining']-=1
        db.execute("UPDATE settings SET value=? WHERE key='download_cycle'",(json.dumps(cycle),))
    db.execute("INSERT INTO download_attempt VALUES (?,?,?,?,?,'pending')",(id_,target,name,sha,time.time()+90))
    return {'ok':True}


def canonical(url):
    if not isinstance(url, str): raise ValueError('URL inválida')
    u = urlsplit(url)
    if u.scheme != 'https' or u.netloc != 'chatgpt.com' or not re.fullmatch(r'/(?:g/[A-Za-z0-9_-]+/)?c/[A-Za-z0-9_-]{8,128}/?', u.path):
        raise ValueError('Abre una conversación existente de ChatGPT.')
    return 'https://chatgpt.com' + u.path.rstrip('/')

def db_open():
    os.umask(0o077)
    DATA.mkdir(parents=True, exist_ok=True, mode=0o700)
    db = sqlite3.connect(DATA / 'firefox-delivery.sqlite3', timeout=5)
    db.execute('CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT)')
    db.execute('CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, target TEXT, message TEXT, state TEXT, note TEXT DEFAULT "")')
    db.execute('CREATE TABLE IF NOT EXISTS images (id TEXT PRIMARY KEY, jpeg BLOB NOT NULL)')
    db.execute('CREATE TABLE IF NOT EXISTS image_approvals (id TEXT PRIMARY KEY, expires INTEGER NOT NULL)')
    db.execute('CREATE TABLE IF NOT EXISTS eyes_auto_jobs (id TEXT PRIMARY KEY, lease TEXT NOT NULL)')
    db.execute('CREATE TABLE IF NOT EXISTS outgoing (id TEXT PRIMARY KEY, target TEXT NOT NULL, payload TEXT NOT NULL, state TEXT NOT NULL, note TEXT DEFAULT "")')
    db.execute('CREATE TABLE IF NOT EXISTS dispatch_review (task TEXT PRIMARY KEY, agent TEXT, context TEXT, sha TEXT, scope TEXT, target TEXT, state TEXT, capture TEXT, captured REAL, identity TEXT)')
    db.execute('CREATE TABLE IF NOT EXISTS project_review_receipt (task TEXT,scope TEXT,receipt TEXT UNIQUE,PRIMARY KEY(task,scope))')
    db.execute('CREATE TABLE IF NOT EXISTS claim_boot (id TEXT PRIMARY KEY, boot TEXT NOT NULL)')
    db.execute("CREATE TABLE IF NOT EXISTS download_attempt (id TEXT PRIMARY KEY,target TEXT,name TEXT,sha TEXT,deadline REAL,state TEXT)")
    db.execute("CREATE TABLE IF NOT EXISTS michi26_watchdog_events (target TEXT,turn TEXT,lease TEXT,job TEXT UNIQUE,created REAL,PRIMARY KEY(target,turn))")
    db.execute('CREATE TABLE IF NOT EXISTS michi78_watchdog_chain (job TEXT PRIMARY KEY, depth INTEGER NOT NULL)')
    db.commit()
    return db

def boot_id():
    try: return Path('/proc/sys/kernel/random/boot_id').read_text().strip()
    except OSError: return ''

def doctor_active(db):
    row=db.execute("SELECT value FROM settings WHERE key='doctor_session'").fetchone()
    if not row: return False
    try:
        data=json.loads(row[0])
        boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip()
        return bool(boot and data.get('boot')==boot and (data.get('until_end') is True or data.get('day')==datetime.now().astimezone().date().isoformat()))
    except (OSError, ValueError, TypeError, AttributeError): return False

def gui_busy():
    try:
        with (DATA/'dialog.lock').open('a') as f:
            try: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError: return True
            return False
    except OSError: return True


# Images and poll notices are independent of ordered project messages.
AUX = "((id GLOB 'eyes-*' AND id NOT GLOB 'eyes-stop-[0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f]') OR id GLOB 'poll-error-*' OR id GLOB 'poll-recovered-*' OR id GLOB 'diag-error-*' OR id GLOB 'check-agent-*' OR id GLOB 'watchdog-*')"

# .36: these read-only metadata receipts are independent of ordered deliveries.
MICHI36_META_IDS = (('queue-report-',32),('queue-resolution-',64),('michi-query-',32))
MICHI36_META_SQL = "((" + " OR ".join("id GLOB '"+p+"[0-9a-f]"*n+"'" for p,n in MICHI36_META_IDS) + ") AND NOT EXISTS (SELECT 1 FROM images WHERE images.id=jobs.id))"

def paused(db, target):
    return bool(db.execute("SELECT 1 FROM jobs WHERE state='claimed' OR (target=? AND state IN ('uncertain','blocked') AND NOT "+AUX+" AND NOT "+MICHI36_META_SQL+") LIMIT 1", (target,)).fetchone())

def revoke_stale_eyes(db):
    lease=db.execute("SELECT value FROM settings WHERE key='eyes_auto_lease'").fetchone()
    try:
        meta=json.loads(db.execute("SELECT value FROM settings WHERE key='eyes_auto_meta'").fetchone()[0])
        pid=meta['pid']
        valid=(lease==(meta['lease'],) and meta['boot']==boot_id() and time.time()<meta['expires'] and type(pid) is int and pid>0 and Path('/proc/'+str(pid)+'/stat').read_text().rsplit(')',1)[1].split()[19]==meta['start'] and (meta['scope']=='test' or (doctor_active(db) and db.execute("SELECT value FROM settings WHERE key='doctor_session'").fetchone()==(meta['scope'],))))
    except (OSError,ValueError,TypeError,KeyError,IndexError): valid=False
    if not valid: db.execute("DELETE FROM settings WHERE key IN ('eyes_auto_lease','eyes_auto_meta')")
    db.execute("UPDATE jobs SET state='blocked',note='Autorización autónoma revocada; no reenviar sin revisión' WHERE state='pending' AND id IN (SELECT id FROM eyes_auto_jobs WHERE lease NOT IN (SELECT value FROM settings WHERE key='eyes_auto_lease'))")

def queue_lane(db,target):
    if db.execute("SELECT 1 FROM jobs WHERE state='claimed'").fetchone(): return None
    return db.execute("SELECT id FROM jobs WHERE target=? AND state='pending' AND (((id GLOB 'queue-report-*' OR id GLOB 'queue-resolution-*' OR id GLOB 'watchdog-status-*') AND NOT EXISTS (SELECT 1 FROM images WHERE images.id=jobs.id)) OR "+MICHI36_META_SQL+" OR id IN (SELECT job FROM michi26_watchdog_events WHERE target=jobs.target)) ORDER BY rowid LIMIT 1",(target,)).fetchone()


def next_job(db, target):
    revoke_stale_eyes(db)
    # Project results and multipart readings retain their relative order.
    # Approved captures precede old diagnostics. Nothing is deleted or retried blindly.
    # publication-error-op-* is a normal ordered publication result;
    # only diag-error-* remains gated by Doctor session/test policy.
    return db.execute("SELECT id FROM jobs WHERE target=? AND state='pending' AND (? OR id NOT GLOB 'diag-error-*' OR id GLOB 'diag-error-test-*') ORDER BY CASE WHEN NOT "+AUX+" THEN 0 WHEN (id GLOB 'eyes-*' AND id NOT GLOB 'eyes-stop-[0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f]') THEN 1 ELSE 2 END, rowid LIMIT 1", (target,doctor_active(db))).fetchone()

def capture_review(db,target):
    if not target or not doctor_active(db): return None
    revoke_stale_eyes(db)
    lease=db.execute("SELECT value FROM settings WHERE key='eyes_auto_meta'").fetchone()
    scope=db.execute("SELECT value FROM settings WHERE key='doctor_session'").fetchone()
    if not lease or not scope: return None
    try:
        if json.loads(lease[0]).get('scope')!=scope[0]: return None
    except (ValueError,TypeError): return None
    row=db.execute("SELECT task FROM dispatch_review WHERE scope=? AND target=? AND state='pending' AND EXISTS (SELECT 1 FROM jobs WHERE id=COALESCE((SELECT receipt FROM project_review_receipt WHERE task=dispatch_review.task AND scope=dispatch_review.scope),'review-'||dispatch_review.task) AND jobs.target=dispatch_review.target AND state='submitted') ORDER BY rowid LIMIT 1",(scope[0],target)).fetchone()
    return row[0] if row else None


def image_failure_stage(note):
    # Fixed vocabulary only. Never copy DOM content, paths, draft text or images.
    if not isinstance(note,str): return 'unknown'
    for prefix,stage in (
        ('Captura o editor inválidos','preflight'),('No se obtuvo foco','focus'),
        ('JPEG inválido','jpeg'),('ID ya visible','existing_id'),
        ('Ya hay un adjunto visible','existing_attachment'),
        ('Cambió el editor antes de adjuntar','pre_attach'),
        ('Cambió el selector','input_changed'),('Cambió el editor durante el adjunto','attach_editor_changed'),
        ('Sin evidencia tras selector JPEG compatible; estado=retained;','attachment_input_retained'),
        ('Sin evidencia tras selector JPEG compatible; estado=cleared;','attachment_input_cleared'),
        ('Sin evidencia tras selector JPEG compatible; estado=detached;','attachment_input_detached'),
        ('Sin evidencia tras pegado simulado','attachment_paste_not_seen'),
        ('Sin evidencia tras','attachment_not_seen'),('Cambió el adjunto','attachment_changed'),
        ('Borrador no confirmado','draft_not_confirmed'),
        ('Borrador manual o autorización caducada','approval_expired'),
        ('Adjunto preparado','upload_not_stable'),('Se pulsó Enviar una vez','receipt_not_confirmed'),
        ('Adjunto después de Enviar:','receipt_exception'),('Adjunto:','attachment_exception'),
        ('Conexión interrumpida','transport_interrupted')):
        if note.startswith(prefix): return stage
    return 'unknown'



# .26: diagnostic session separate from Doctor's agent authorization.
# Only a fixed browser-menu gesture can create this lease. Never shell or Git.
WD_REASONS=('ambiguous','body_unknown','turn_not_seen_live','no_activity','no_command','continuation','continuation_retry')

def michi26_lease(db,target):
    try:
        row=db.execute("SELECT value FROM settings WHERE key='watchdog_session'").fetchone()
        x=json.loads(row[0]); boot=boot_id()
        if not boot or x['boot']!=boot or x['target']!=target or not time.time()<x['expires'] or x['seconds'] not in (30,60): return None
        if x['mode']=='work':
            if not doctor_active(db) or db.execute("SELECT value FROM settings WHERE key='doctor_session'").fetchone()!=(x['scope'],): return None
        elif x['mode']!='development' or doctor_active(db): return None
        return x
    except (TypeError,ValueError,KeyError,IndexError): return None

def michi26_cleanup(db,target):
    x=michi26_lease(db,target); lease=x['lease'] if x else ''
    db.execute("UPDATE jobs SET state='cancelled',note='Sesión Watchdog vencida o revocada; evidencia conservada' WHERE state='pending' AND id IN (SELECT job FROM michi26_watchdog_events WHERE target<>? OR lease<>?)",(target or '',lease))
    db.execute("UPDATE jobs SET state='cancelled',note='Permiso de captura Watchdog vencido; evidencia conservada' WHERE state='pending' AND id IN (SELECT job FROM michi26_watchdog_events) AND id IN (SELECT id FROM images) AND id NOT IN (SELECT id FROM image_approvals WHERE expires>?)",(time.time(),))
    db.execute("DELETE FROM image_approvals WHERE id IN (SELECT job FROM michi26_watchdog_events WHERE target<>? OR lease<>?)",(target or '',lease))
    db.execute("DELETE FROM image_approvals WHERE id IN (SELECT job FROM michi26_watchdog_events JOIN jobs ON jobs.id=michi26_watchdog_events.job WHERE jobs.state='cancelled')")
    if not x:
        old_row=db.execute("SELECT value FROM settings WHERE key='watchdog_session'").fetchone()
        if old_row and target:
            try:
                old=json.loads(old_row[0])
                if old.get('target')==target:
                    now=time.time()
                    reason='expired' if now>=old.get('expires',0) else ('session_ended' if old.get('mode')=='work' else 'doctor_started' if old.get('mode')=='development' and doctor_active(db) else 'invalid')
                    ev={'event':'deactivated','reason':reason,'mode':old.get('mode'),'seconds':old.get('seconds',0),'source':old.get('source','local_menu'),'capture_allowed':False,'target':target,'lease':old.get('lease',''),'expires_at':datetime.fromtimestamp(old['expires']).astimezone().isoformat(timespec='seconds') if isinstance(old.get('expires'),(int,float)) else None,'at':now,'notified':False}
                    db.execute("INSERT OR REPLACE INTO settings VALUES ('watchdog_last_event',?)",(json.dumps(ev),))
            except (TypeError,ValueError,KeyError,OSError): pass
        db.execute("DELETE FROM settings WHERE key IN ('watchdog_session','watchdog_observe')")
    return x

def michi26_guard(db,target):
    # Known project operations, not a claim about every process on the computer.
    if gui_busy(): return 'busy'
    if db.execute("SELECT 1 FROM jobs WHERE state='claimed'").fetchone(): return 'busy'
    if db.execute("SELECT 1 FROM outgoing WHERE state IN ('pending','processing')").fetchone(): return 'busy'
    if db.execute("SELECT 1 FROM dispatch_review WHERE state IN ('pending','capturing','captured')").fetchone(): return 'busy'
    if db.execute("SELECT 1 FROM download_attempt WHERE state='pending'").fetchone(): return 'busy'
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='flow_launch'").fetchone() and db.execute("SELECT 1 FROM flow_launch WHERE state IN ('pending','launched','running')").fetchone(): return 'busy'
    if not paused(db,target) and db.execute("SELECT 1 FROM jobs WHERE target=? AND state='pending'",(target,)).fetchone(): return 'busy'
    # A paused queue is a fault, not an operation; diagnostic lane only.
    try:
        with (DATA/'auto-flow.lock').open('a') as f:
            try: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError: return 'busy'
        row=db.execute("SELECT value FROM settings WHERE key='watchdog_board'").fetchone()
        b=json.loads(row[0]); age=time.time()-b['at']
        if b['target']!=target or not 0<=age<=25 or b['boot']!=boot_id(): return 'unknown'
        if b['idle'] is not True: return 'busy'
    except (OSError,TypeError,ValueError,KeyError,IndexError): return 'unknown'
    return 'idle'

def michi26_watchdog(db,target,m):
    if not target or canonical(m.get('url'))!=target: return {'ok':False}
    op=m['op']; x=michi26_cleanup(db,target)
    if op=='watchdogStop':
        db.execute("DELETE FROM settings WHERE key='michi35_watchdog_handoff'")
        if x:
            ev={'event':'deactivated','reason':'local_cancel','mode':x.get('mode'),'seconds':x.get('seconds',0),'source':x.get('source','local_menu'),'capture_allowed':False,'target':target,'lease':x.get('lease',''),'expires_at':datetime.fromtimestamp(x['expires']).astimezone().isoformat(timespec='seconds') if isinstance(x.get('expires'),(int,float)) else None,'at':time.time(),'notified':False}
            db.execute("INSERT OR REPLACE INTO settings VALUES ('watchdog_last_event',?)",(json.dumps(ev),))
        db.execute("DELETE FROM settings WHERE key IN ('watchdog_session','watchdog_observe')")
        michi26_cleanup(db,target);return {'ok':True}
    if op=='watchdogStart':
        lease=m.get('lease'); seconds=m.get('seconds')
        if x or gui_busy() or not isinstance(lease,str) or not re.fullmatch(r'[a-f0-9-]{36}',lease) or seconds not in (30,60) or not boot_id(): return {'ok':False}
        scope=db.execute("SELECT value FROM settings WHERE key='doctor_session'").fetchone() if doctor_active(db) else None
        now=time.time()
        x={'target':target,'lease':lease,'seconds':seconds,'boot':boot_id(),'started_at':now,'expires':now+3600,'mode':'work' if scope else 'development','scope':scope[0] if scope else None,'source':'local_menu','capture_allowed':True}
        db.execute("DELETE FROM settings WHERE key='michi35_watchdog_handoff'")
        db.execute("INSERT OR REPLACE INTO settings VALUES ('watchdog_session',?)",(json.dumps(x),))
        return {'ok':True,'mode':x['mode']}
    turn=m.get('turn'); reason=m.get('reason')
    if not x or m.get('lease')!=x['lease'] or not isinstance(turn,str) or not re.fullmatch(r'[A-Za-z0-9_-]{8,128}',turn) or reason not in WD_REASONS: return {'ok':False}
    if db.execute('SELECT 1 FROM michi26_watchdog_events WHERE target=? AND turn=?',(target,turn)).fetchone(): return {'ok':True,'action':'already_reported'}
    # Continuation grants diagnostic text only. Parent is a previously
    # submitted alert of this lease, not an instruction or replay permission.
    continuing=reason in ('continuation','continuation_retry')
    depth=0; parent=m.get('parent'); used=0
    if continuing:
        if not (x.get('continuation') is True and x.get('source')=='kit' and x.get('mode')=='development' and x.get('capture_allowed') is False): return {'ok':False}
        used=x.get('continuation_used',0)
        if type(used) is not int or not 0<=used<12: return {'ok':True,'action':'continuation_budget_exhausted'}
        if reason=='continuation_retry':
            if not isinstance(parent,str) or not re.fullmatch(r'watchdog-[a-f0-9]{32}',parent): return {'ok':False}
            row=db.execute("SELECT c.depth FROM michi78_watchdog_chain c JOIN michi26_watchdog_events e ON e.job=c.job JOIN jobs j ON j.id=e.job WHERE e.job=? AND e.target=? AND e.lease=? AND j.target=? AND j.state='submitted'",(parent,target,x['lease'],target)).fetchone()
            if not row or type(row[0]) is not int or not 0<=row[0]<2: return {'ok':True,'action':'continuation_parent_unverified_or_exhausted'}
            depth=row[0]+1
        elif parent is not None: return {'ok':False}
    elif parent is not None: return {'ok':False}
    now=time.time(); guard=michi26_guard(db,target)
    if guard=='busy':
        db.execute("DELETE FROM settings WHERE key='watchdog_observe'")
        return {'ok':True,'action':'busy'}
    # Unknown board (e.g. a routine fetch) defers the alert, not a false idle claim.
    try: obs=json.loads(db.execute("SELECT value FROM settings WHERE key='watchdog_observe'").fetchone()[0])
    except (TypeError,ValueError,IndexError): obs={}
    if obs.get('turn')!=turn or obs.get('lease')!=x['lease'] or obs.get('reason')!=reason or obs.get('parent')!=parent or not 0<=now-obs.get('since',now)<=7200:
        obs={'turn':turn,'lease':x['lease'],'reason':reason,'since':now,'parent':parent}
        db.execute("INSERT OR REPLACE INTO settings VALUES ('watchdog_observe',?)",(json.dumps(obs),))
    ready=guard=='idle' and now-obs['since']>=x['seconds']
    if op=='watchdogObserve': return {'ok':True,'action':'emit' if ready else 'wait'}
    if op!='watchdogEmit' or not ready: return {'ok':False}
    capture_allowed=bool(x.get('capture_allowed',x.get('source','local_menu')=='local_menu'))
    raw=m.get('image'); image=None
    if not continuing and capture_allowed and reason not in ('ambiguous','body_unknown') and isinstance(raw,str) and len(raw)<=819200:
        try:
            b=base64.b64decode(raw,validate=True)
            if 4<=len(b)<=600*1024 and b[:2]==b'\xff\xd8' and b[-2:]==b'\xff\xd9': image=b
        except (ValueError,TypeError): pass
    digest=hashlib.sha256((target+'\0'+turn).encode()).hexdigest()
    job=('eyes-' if image else 'watchdog-')+digest[:32]
    stopped=paused(db,target)
    capture_note=('Captura de la pestaña vinculada autorizada. ' if image else ('Supervisión de metadatos sin permiso de captura visual; solo texto. ' if not capture_allowed else 'Captura no disponible o no verificable; solo texto. '))
    message=('Michi Watchdog: inactividad observada después de la última respuesta de Kit. '
             f'Umbral: {x["seconds"]} s. Sesión: {x["mode"]}. '
             'No se detectaron operaciones activas registradas; tablero libre según última consulta. '
             'Cola ordinaria: '+('en pausa; consultar informe de cola. ' if stopped else 'sin entregas pendientes. ')+
             'Diagnóstico DOM: '+reason+'. '+capture_note+
             'Aviso único por turno. No confirma que el comando anterior no se ejecutó; verifica el estado antes de repetir. No autoriza operaciones.')
    if continuing:
        x['continuation_used']=used+1
        db.execute("INSERT OR REPLACE INTO settings VALUES ('watchdog_session',?)",(json.dumps(x),))
        db.execute('INSERT INTO michi78_watchdog_chain VALUES (?,?)',(job,depth))
        message+=(' Continuidad activa: aviso '+str(used+1)+'/12, nivel '+str(depth+1)+'/3. '
                  'Comprueba el estado y emite la siguiente actuación segura pendiente; no repitas efectos inciertos. '
                  'Si acabaste o necesitas a JP, registra el motivo y detén Watchdog explícitamente.')
        if depth==2 or used==11: message+=' Último aviso permitido de esta cadena o autorización; no habrá bucle ilimitado.'
    db.execute('INSERT INTO michi26_watchdog_events VALUES (?,?,?,?,?)',(target,turn,x['lease'],job,now))
    db.execute("INSERT INTO jobs (id,target,message,state) VALUES (?,?,?,'pending')",(job,target,message))
    if image:
        db.execute('INSERT INTO images VALUES (?,?)',(job,image))
        db.execute('INSERT INTO image_approvals VALUES (?,?)',(job,int(min(x['expires'],now+120))))
    return {'ok':True,'emitted':True}


def michi31_pending(db, target, kind, ident):
    if not target or db.execute("SELECT value FROM settings WHERE key='target'").fetchone() != (target,):
        return False
    if kind == 'delivery':
        return bool(isinstance(ident, str) and 0 < len(ident) <= 180 and db.execute(
            "SELECT 1 FROM jobs WHERE target=? AND id=? AND state='pending'", (target, ident)).fetchone())
    if ident is not None:
        return False
    if kind == 'review':
        return bool(db.execute("SELECT 1 FROM jobs WHERE target=? AND state='uncertain' LIMIT 1", (target,)).fetchone())
    if kind == 'capture':
        return bool(db.execute("SELECT 1 FROM dispatch_review WHERE target=? AND state='pending' LIMIT 1", (target,)).fetchone())
    # Only the installed extension attests a verified completed DOM block that
    # needs focus. No text is passed. This is not authorization to execute it.
    return kind == 'outgoing'


def michi31_scope(db):
    if doctor_active(db):
        return ('doctor', db.execute("SELECT value FROM settings WHERE key='doctor_session'").fetchone()[0])
    row=db.execute("SELECT value FROM settings WHERE key='eyes_auto_lease'").fetchone()
    return ('eyes',row[0]) if row else ('passive',None)


def michi31_aux_job(ident):
    return ((ident.startswith('eyes-') and re.fullmatch(r'eyes-stop-[a-f0-9]{32}',ident) is None) or
            ident.startswith(('poll-error-','poll-recovered-','diag-error-','check-agent-','watchdog-')))


def michi31_activation_allowed(db,target,kind,ident,scope,editor_ready):
    if not michi31_pending(db,target,kind,ident) or tuple(scope or ())!=michi31_scope(db): return False
    if db.execute("SELECT value FROM settings WHERE key='auto_focus'").fetchone()==('0',): return False
    if db.execute("SELECT 1 FROM jobs WHERE state='claimed' LIMIT 1").fetchone(): return False
    if db.execute("SELECT 1 FROM outgoing WHERE target=? AND state IN ('pending','processing') LIMIT 1",(target,)).fetchone(): return False
    # The old passive fallback was restricted to pending text with a verified
    # empty editor. Completed DOM blocks also retain the primary browser path,
    # but only with a fresh focusProbe and no paused queue.
    if scope[0]=='passive':
        if editor_ready is not True or kind not in ('delivery','outgoing'): return False
        if any(not michi31_aux_job(row[0]) for row in db.execute("SELECT id FROM jobs WHERE target=? AND state IN ('uncertain','blocked')",(target,))): return False
        if kind=='delivery' and ((ident.startswith('eyes-') and re.fullmatch(r'eyes-stop-[a-f0-9]{32}',ident) is None) or db.execute('SELECT 1 FROM images WHERE id=?',(ident,)).fetchone()): return False
    return True


def michi31_desktop_probe(db, target, m):
    if not target or canonical(m.get('url')) != target:
        return {'ok': False, 'state': 'unknown'}
    if m['op'] == 'desktopClear':
        db.execute("DELETE FROM settings WHERE key IN ('michi31_desktop_request','michi31_desktop_result')")
        return {'ok': True}
    kind, ident = m.get('kind'), m.get('id')
    if gui_busy() or not michi31_pending(db, target, kind, ident):
        return {'ok': False, 'state': 'unknown'}
    if kind == 'delivery':
        # Preserve the host's actual lane and ordinary delivery ordering.
        row = queue_lane(db, target) if paused(db, target) else next_job(db, target)
        if row != (ident,): return {'ok': False, 'state': 'unknown'}
    if kind == 'outgoing' and paused(db, target): return {'ok': False, 'state': 'unknown'}
    now = time.time()
    state = 'unknown'
    cached = False
    try:
        result = json.loads(db.execute("SELECT value FROM settings WHERE key='michi31_desktop_result'").fetchone()[0])
        if (result['target'] == target and 0 <= now-result['at'] <= 5 and
                result['state'] in ('same','other','unknown')):
            state = result['state']; cached = True
    except (TypeError, ValueError, KeyError, IndexError):
        pass
    activate = m.get('activate') is True
    revoke_stale_eyes(db)
    scope=michi31_scope(db)
    editor_ready=m.get('editorReady') is True
    if activate and (state != 'same' or m.get('autoMode') is not (scope[0]!='passive') or not michi31_activation_allowed(db,target,kind,ident,scope,editor_ready)):
        return {'ok': False, 'state': state}
    if cached and not activate:
        return {'ok': True, 'state': state}
    # One bounded request slot, not a growing queue; do not replace a still
    # valid activation request with a read-only observation on the next tick.
    try:
        old = json.loads(db.execute("SELECT value FROM settings WHERE key='michi31_desktop_request'").fetchone()[0])
        if (old['target'] == target and old.get('activate') is True and
                0 <= now-old['at'] <= 4 and not activate):
            return {'ok': True, 'state': state}
    except (TypeError, ValueError, KeyError, IndexError):
        pass
    req = {'target': target, 'kind': kind, 'id': ident, 'at': now, 'activate': activate, 'scope': scope, 'editor_ready': editor_ready}
    db.execute("INSERT OR REPLACE INTO settings VALUES ('michi31_desktop_request',?)", (json.dumps(req),))
    return {'ok': True, 'state': state}



def michi46_observe(db,target,m):
    if not target or canonical(m.get('url'))!=target:return {'ok':False}
    if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='michi43_session'").fetchone():return {'ok':True,'stored':False}
    row=db.execute('SELECT id,target FROM michi43_session WHERE slot=1').fetchone()
    if not row or row[1]!=target:return {'ok':True,'stored':False}
    epoch=db.execute("SELECT value FROM settings WHERE key='michi40_binding_epoch'").fetchone()
    if not epoch or not re.fullmatch(r'[a-f0-9]{32}',epoch[0]):return {'ok':False}
    code,turns=m.get('code'),m.get('turns')
    if code not in ('legacy','ambiguous','generating','empty_response','incomplete','unarmed','armed','no_block','ready_block','multiple_blocks','submission_started','unarmed_block','invalid_block','not_ready') or type(turns) is not int or not 0<=turns<=2048:return {'ok':False}
    db.execute("CREATE TABLE IF NOT EXISTS michi46_probe (session TEXT PRIMARY KEY,epoch TEXT NOT NULL,code TEXT NOT NULL,turns INTEGER NOT NULL,at REAL NOT NULL)")
    now=time.time();prev=db.execute('SELECT epoch,at FROM michi46_probe WHERE session=?',(row[0],)).fetchone()
    if prev and prev[0]==epoch[0] and 0<=now-prev[1]<10:return {'ok':True,'stored':False}
    db.execute('INSERT OR REPLACE INTO michi46_probe VALUES (?,?,?,?,?)',(row[0],epoch[0],code,turns,now))
    return {'ok':True,'stored':True}


# Browser-only metadata handshake. Never transfer owner here; monitor rechecks all gates.
def michi47_browser(db,target,m):
    if not target or canonical(m.get('url'))!=target:return {'ok':False}
    if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='michi47_open'").fetchone():return {'ok':True,'active':False}
    r=db.execute("SELECT session,source,epoch,revision,sha,nonce,expires,state FROM michi47_open WHERE slot=1").fetchone()
    if not r or r[1]!=target or r[7] not in ('armed','claimed','candidate','failed') or time.time()>=r[6]:return {'ok':True,'active':False}
    session,source,epoch,revision,sha,nonce,expires,state=r
    if db.execute("SELECT value FROM settings WHERE key='michi40_binding_epoch'").fetchone()!=(epoch,) or db.execute('SELECT id,target,overflow FROM michi43_session WHERE slot=1').fetchone()!=(session,source,0):return {'ok':False}
    p=db.execute('SELECT epoch,revision,sha,nonce,expires,reason FROM michi46_plan WHERE session=?',(session,)).fetchone()
    if not p or p[:4]!=(epoch,revision,sha,nonce) or p[4]<=time.time():return {'ok':False}
    if db.execute('SELECT revision,sha FROM michi44_checkpoint WHERE slot=1 AND session=?',(session,)).fetchone()!=(revision,sha):return {'ok':False}
    op=m.get('op')
    probe_only=p[5]=='composer-probe'
    if op=='continuityOpenPoll':return {'ok':True,'active':True,'state':state,'nonce':nonce,'expires':expires,'probeOnly':probe_only}
    if m.get('nonce')!=nonce:return {'ok':False}
    if op=='continuityOpenResult':
        if state!='claimed':return {'ok':False}
        code=m.get('code')
        if code=='COMPOSER_DIAG':
            if not probe_only or 'dest' in m:return {'ok':False}
            diag=m.get('diagnostic')
            keys=('editors', 'exact', 'field', 'modern', 'markdown', 'textbox', 'textarea', 'disabled', 'fieldsets', 'field_root', 'layout_root', 'scoped', 'controls', 'attach', 'dictate', 'voice', 'send', 'send_enabled', 'selected', 'selected_disabled')
            if not isinstance(diag,dict) or set(diag)!=set(keys) or any(type(v) is not int or not 0<=v<=32 for v in diag.values()) or any(diag[k]>1 for k in ('selected','selected_disabled')):return {'ok':False}
            db.execute("UPDATE michi47_open SET state='failed',code=? WHERE slot=1",('COMPOSER_DIAG:'+json.dumps(diag,sort_keys=True,separators=(',',':')),))
        elif code=='VERIFIED':
            if probe_only:return {'ok':False}
            dest=canonical(m.get('dest'))
            pattern=r'https://chatgpt\.com/g/([A-Za-z0-9_-]+)/c/[A-Za-z0-9_-]{8,128}'
            a,b=re.fullmatch(pattern,source),re.fullmatch(pattern,dest)
            if not a or not b or a[1]!=b[1] or source==dest:return {'ok':False}
            db.execute("UPDATE michi47_open SET state='candidate',dest=?,code='VERIFIED' WHERE slot=1",(dest,))
        elif code in ('PROJECT_LINK_UNKNOWN', 'CREATE_UNCONFIRMED', 'BOOTSTRAP_UNCONFIRMED', 'DESTINATION_UNVERIFIED', 'SOURCE_CHANGED', 'FOCUS_LOST', 'PROJECT_ID_INVALID', 'SOURCE_BUSY', 'SOURCE_EDITOR', 'SOURCE_DRAFT', 'SOURCE_ATTACHMENTS', 'SOURCE_NOT_READY', 'LANDING_ROUTE_UNKNOWN', 'LANDING_HAS_TURNS', 'LANDING_BUSY', 'LANDING_EDITOR', 'LANDING_DRAFT', 'LANDING_ATTACHMENTS', 'LANDING_NOT_READY'):
            db.execute("UPDATE michi47_open SET state='failed',code=? WHERE slot=1",(code,))
        else:return {'ok':False}
        return {'ok':True}
    if op not in ('continuityOpenClaim','continuityOpenPermit') or state!=('armed' if op=='continuityOpenClaim' else 'claimed'):return {'ok':False}
    if gui_busy() or doctor_active(db) or paused(db,source):return {'ok':False}
    if db.execute("SELECT 1 FROM settings WHERE key IN ('eyes_auto_lease','download_cycle','download_arm','watchdog_session','michi35_watchdog_handoff')").fetchone():return {'ok':False}
    reload_row=db.execute("SELECT value FROM settings WHERE key='reload_pending'").fetchone()
    if reload_row:
        try:confirmed=json.loads(reload_row[0]).get('state')=='confirmed'
        except (ValueError,TypeError,AttributeError):confirmed=False
        if not confirmed:return {'ok':False}
    if db.execute("SELECT 1 FROM jobs WHERE target=? AND state IN ('pending','claimed','uncertain','blocked') LIMIT 1",(source,)).fetchone():return {'ok':False}
    if db.execute("SELECT 1 FROM outgoing WHERE state IN ('pending','processing') OR (target=? AND state='uncertain') LIMIT 1",(source,)).fetchone():return {'ok':False}
    if db.execute("SELECT 1 FROM dispatch_review WHERE state IN ('pending','capturing') LIMIT 1").fetchone():return {'ok':False}
    if db.execute("SELECT 1 FROM flow_launch WHERE state IN ('pending','launched','running') LIMIT 1").fetchone():return {'ok':False}
    if op=='continuityOpenClaim':db.execute("UPDATE michi47_open SET state='claimed' WHERE slot=1")
    return {'ok':True}

def handle(db, m):
    op = m.get('op')
    if op in ('continuityOpenPoll','continuityOpenClaim','continuityOpenPermit','continuityOpenResult') and not db.in_transaction:db.execute('BEGIN IMMEDIATE')
    if op=='continuityObserve' and not db.in_transaction:db.execute('BEGIN IMMEDIATE')
    if op in ('watchdogStart','watchdogStop','watchdogObserve','watchdogEmit') and not db.in_transaction:
        db.execute('BEGIN IMMEDIATE')
    if op in ('claim','finish','confirmSeen','bind','unbind','focusRequest','submitBlock','validatorError','captureReady','desktopProbe','desktopClear','downloadClaim','reloadPoll','reloadClaim','reloadConfirm') and not db.in_transaction:
        db.execute('BEGIN IMMEDIATE')
    target = db.execute("SELECT value FROM settings WHERE key='target'").fetchone()
    target = target[0] if target else None
    if op in ('watchdogStart','watchdogStop','watchdogObserve','watchdogEmit'): return michi26_watchdog(db,target,m)
    if op in ('continuityOpenPoll','continuityOpenClaim','continuityOpenPermit','continuityOpenResult'):return michi47_browser(db,target,m)
    if op=='continuityObserve':return michi46_observe(db,target,m)
    if op in ('desktopProbe','desktopClear'): return michi31_desktop_probe(db,target,m)
    if op == 'bind':
        db.execute("INSERT OR REPLACE INTO settings VALUES ('michi40_binding_epoch',?)",(os.urandom(16).hex(),))
        db.execute("UPDATE outgoing SET state='cancelled',payload='',note='Vinculación cambiada' WHERE state='pending'")
        url = canonical(m.get('url'))
        db.execute("DELETE FROM settings WHERE key IN ('watchdog_session','watchdog_observe','watchdog_board','watchdog_last_event','michi35_watchdog_handoff')")
        michi26_cleanup(db,target)
        db.execute("DELETE FROM settings WHERE key IN ('focus_request','download_arm','download_cycle','reload_pending','michi31_desktop_request','michi31_desktop_result','michi31_voice_episode')")
        db.execute("INSERT OR REPLACE INTO settings VALUES ('target',?)", (url,))
        return {'ok': True, 'target': url}
    if op == 'unbind':
        db.execute("DELETE FROM settings WHERE key='michi40_binding_epoch'")
        db.execute("DELETE FROM settings WHERE key IN ('watchdog_session','watchdog_observe','watchdog_board','watchdog_last_event','michi35_watchdog_handoff')")
        michi26_cleanup(db,target)
        db.execute("UPDATE outgoing SET state='cancelled',payload='',note='Chat desvinculado' WHERE state='pending'")
        db.execute("DELETE FROM settings WHERE key IN ('target','focus_request','download_arm','download_cycle','reload_pending','michi31_desktop_request','michi31_desktop_result','michi31_voice_episode')")
        return {'ok': True}
    if op in ('reloadPoll','reloadClaim','reloadConfirm'):
        return reload_handshake(db,target,m)
    if op == 'downloadClaim':
        return download_claim(db,target,m)
    if op == 'validatorError':
        if not target or canonical(m.get('url'))!=target: raise ValueError('Chat distinto')
        ident,turn,code=m.get('id'),m.get('responseId'),m.get('code')
        if not isinstance(ident,str) or not re.fullmatch(r'op-[a-f0-9-]{36}',ident) or not isinstance(turn,str) or not re.fullmatch(r'[A-Za-z0-9_-]{8,128}',turn) or code not in ('AMBIGUOUS_BLOCK','INVALID_BASE','MISSING_FIN','BLOCK_FRAGMENTED','INVALID_PARAMETERS','INVALID_COMMAND','MISSING_DELIMITERS'): raise ValueError('Diagnóstico inválido')
        db.execute('CREATE TABLE IF NOT EXISTS validator_alerts (id TEXT PRIMARY KEY,target TEXT NOT NULL,state TEXT NOT NULL)')
        key='validator-error-'+hashlib.sha256((target+'\0'+turn).encode()).hexdigest()
        message='Michi Validator: instrucción bloqueada. Código: '+code+'. No se ejecutó la instrucción. Regenera un único bloque completo; verifica parámetros y delimitadores. No autoriza operaciones.'
        # Stable per completed response, even if the browser is reloaded.
        old=db.execute('SELECT target FROM validator_alerts WHERE id=?',(key,)).fetchone()
        if old and old!=(target,): raise ValueError('Destino distinto')
        if not old:
            db.execute('INSERT INTO validator_alerts VALUES (?,?,\'pending\')',(key,target))
            db.execute('INSERT OR IGNORE INTO jobs (id,target,message,state) VALUES (?,?,?,\'pending\')',(key,target,message))
        return {'ok':True}
    if op == 'submitBlock':
        if not target or canonical(m.get('url'))!=target: raise ValueError('Chat distinto')
        id_,raw=m.get('id'),m.get('payload')
        if not isinstance(id_,str) or not re.fullmatch(r'op-[a-f0-9-]{36}',id_) or not isinstance(raw,str) or not 0<len(raw.encode())<=2*1024*1024 or '\x00' in raw: raise ValueError('Solicitud inválida')
        if not (re.fullmatch(r'<<<KIT-CONTINUITY-OPEN [a-f0-9]{32} [a-f0-9]{32}>>>',raw) or re.fullmatch(r'<<<KIT-CONTINUITY-PREPARE [a-f0-9]{32} [a-f0-9]{64} (preventive|context-reported|composer-probe)>>>',raw) or raw=='<<<KIT-CONTINUITY-WATCH>>>' or re.fullmatch(r'<<<KIT-CONTINUITY-CHECKPOINT (\{[^\r\n]{1,8192}\})>>>',raw) or re.fullmatch(r'<<<KIT-CONTINUITY-RESTORE [a-f0-9]{32} [a-f0-9]{64}>>>',raw) or raw in ('<<<KIT-CONTINUITY-START>>>','<<<KIT-CONTINUITY-STATUS>>>') or re.fullmatch(r'<<<KIT-CONTINUITY-END [a-f0-9]{32} [a-f0-9]{40}>>>',raw) or re.fullmatch(r'<<<KIT-PR-RECOVERY-RECONCILE ([a-f0-9]{32})>>>',raw) or raw=='<<<KIT-PR-RECOVERY-STATUS>>>' or re.fullmatch(r'<<<KIT-PR-RECOVER ([1-9][0-9]{0,8}) ([a-f0-9]{40}) ([a-f0-9]{40}) ([a-f0-9]{64}) ([a-f0-9]{32})>>>',raw) or re.fullmatch(r'<<<KIT-EXEC-DIAG (?:unit:kit-local|unit:pipewire|unit:pipewire-pulse|unit:wireplumber|unit:xdg-desktop-portal|unit:xdg-desktop-portal-kde|unit:plasma-kwin_wayland|pkg:firefox|pkg:kwin|pkg:plasma-workspace|pkg:pipewire|pkg:pipewire-pulse|pkg:wireplumber|pkg:xdg-desktop-portal|pkg:xdg-desktop-portal-kde|pkg:gst-plugin-pipewire|pkg:python|pkg:python-dbus|pkg:python-gobject|pkg:gstreamer|pkg:bubblewrap|pkg:systemd|pkg:git|pkg:github-cli|pkg:nodejs|pkg:konsole|disk:kit)(?:,(?:unit:kit-local|unit:pipewire|unit:pipewire-pulse|unit:wireplumber|unit:xdg-desktop-portal|unit:xdg-desktop-portal-kde|unit:plasma-kwin_wayland|pkg:firefox|pkg:kwin|pkg:plasma-workspace|pkg:pipewire|pkg:pipewire-pulse|pkg:wireplumber|pkg:xdg-desktop-portal|pkg:xdg-desktop-portal-kde|pkg:gst-plugin-pipewire|pkg:python|pkg:python-dbus|pkg:python-gobject|pkg:gstreamer|pkg:bubblewrap|pkg:systemd|pkg:git|pkg:github-cli|pkg:nodejs|pkg:konsole|disk:kit)){0,3}>>>',raw) or re.fullmatch(r'<<<KIT-AUDIO-START (pipewire|pipewire-pulse|wireplumber) [a-f0-9]{32}>>>',raw) or re.fullmatch(r'<<<KIT-LOCAL-FIX-MODE (native-host|manifest|content|background) [a-f0-9]{32}>>>',raw) or re.fullmatch(r'<<<KIT-EXEC-LAB [a-f0-9]{40} [a-f0-9]{32} [A-Za-z0-9_-]{2,4096}>>>',raw) or raw in REMOTE_COMMANDS or raw==MICHI31_REVISION_STATUS or MICHI31_REVISION_RE.fullmatch(raw) or MICHI31_RECONCILE_RE.fullmatch(raw) or raw=='<<<KIT-EXEC-STATUS>>>' or re.fullmatch(r'<<<KIT-EXEC-PLAN PR-RECOVER [a-f0-9]{40}>>>',raw) or re.fullmatch(r'<<<KIT-EXEC-APPLY [a-f0-9]{64}>>>',raw) or raw == "<<<KIT-DOWNLOAD-ARM>>>" or raw == "<<<KIT-WATCHDOG-STOP>>>" or WATCHDOG_START_RE.fullmatch(raw) or UPDATE_RE.fullmatch(raw) or QUEUE_RESOLVE_RE.fullmatch(raw) or MICHI_MERGE_RE.fullmatch(raw) or AGENT_PR_REVIEW_RE.fullmatch(raw) or AGENT_PR_MERGE_RE.fullmatch(raw) or RECOVER_FLOW_RE.fullmatch(raw) or MICHI_RECOVER_RE.fullmatch(raw) or DISPATCH_READY_RE.fullmatch(raw) or raw.startswith('<<<COMMIT kit: ') or raw.startswith('<<<KIT-READ>>>\n')): raise ValueError('Operación no admitida')
        old=db.execute('SELECT target,payload,state FROM outgoing WHERE id=?',(id_,)).fetchone()
        if old:
            if old[0]!=target or (old[1] and old[1]!=raw): raise ValueError('ID reutilizado')
            return {'ok':True,'state':old[2]}
        if db.execute("SELECT 1 FROM outgoing WHERE target=? AND state IN ('pending','processing')",(target,)).fetchone(): return {'ok':False,'error':'Una solicitud anterior sigue en curso'}
        db.execute("INSERT INTO outgoing VALUES (?,?,?,'pending','Recibida de Firefox')",(id_,target,raw))
        return {'ok':True,'state':'pending'}
    if op == 'captureReady':
        if not target or canonical(m.get('url'))!=target or gui_busy() or paused(db,target): return {'ok':False}
        task=capture_review(db,target)
        if not task or m.get('task')!=task: return {'ok':False}
        db.execute("INSERT OR REPLACE INTO settings VALUES ('dispatch_capture_ready',?)",(json.dumps({'task':task,'target':target,'at':time.time()}),))
        return {'ok':True}
    if op == 'focusRequest':
        if not target or canonical(m.get('url'))!=target or gui_busy(): return {'ok':False}
        revoke_stale_eyes(db)
        active=doctor_active(db) or bool(db.execute("SELECT value FROM settings WHERE key='eyes_auto_lease'").fetchone())
        if db.execute("SELECT value FROM settings WHERE key='auto_focus'").fetchone()==('0',): return {'ok':False}
        passive=m.get('passive') is True
        id_=m.get('id')
        if passive:
            if paused(db,target) or not isinstance(id_,str) or (id_.startswith('eyes-') and re.fullmatch(r'eyes-stop-[a-f0-9]{32}',id_) is None) or next_job(db,target)!=(id_,) or db.execute("SELECT 1 FROM images WHERE id=?",(id_,)).fetchone(): return {'ok':False}
        elif not active: return {'ok':False}
        db.execute("INSERT OR REPLACE INTO settings VALUES ('focus_request',?)",(json.dumps({'target':target,'at':time.time(),'passive':passive,'id':id_}),))
        return {'ok':True}
    if op == 'peek':
        boot=boot_id()
        if boot:
            db.execute("UPDATE jobs SET state='uncertain',note='Reinicio detectado durante entrega; no se reenvía automáticamente' WHERE state='claimed' AND id IN (SELECT id FROM claim_boot WHERE boot<>?)",(boot,))
        if not target: return {'ok': True, 'target': None}
        wd=michi26_cleanup(db,target)
        download_poll(db,target)
        stopped = paused(db, target)
        lane = queue_lane(db,target) if stopped else None
        row = lane if stopped else next_job(db,target)
        review = [{'id':r[0],'message':r[1],'image':bool((r[0].startswith('eyes-') and re.fullmatch(r'eyes-stop-[a-f0-9]{32}',r[0]) is None) or db.execute('SELECT 1 FROM images WHERE id=?',(r[0],)).fetchone())} for r in db.execute("SELECT id,message FROM jobs WHERE target=? AND state='uncertain' ORDER BY CASE WHEN (id GLOB 'eyes-*' AND id NOT GLOB 'eyes-stop-[0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f]') THEN 1 ELSE 0 END,rowid DESC LIMIT 12",(target,))]
        held = db.execute("SELECT count(*) FROM jobs WHERE target=? AND state IN ('uncertain','blocked')",(target,)).fetchone()[0]
        return {'ok': True, 'target': target, 'paused':stopped, 'queueLane':bool(lane), 'watchdogLease':wd['lease'] if wd else None, 'watchdogMode':wd['mode'] if wd else None, 'watchdogSource':wd.get('source','local_menu') if wd else None, 'watchdogContinuation':bool(wd and wd.get('continuation') is True and wd.get('source')=='kit' and wd.get('mode')=='development' and wd.get('capture_allowed') is False), 'watchdogCaptureAllowed':bool(wd.get('capture_allowed',wd.get('source','local_menu')=='local_menu')) if wd else False, 'queueReviewAllowed':not bool(db.execute("SELECT 1 FROM jobs WHERE state='claimed'").fetchone()), 'review':review, 'held':held, 'captureReview':capture_review(db,target), 'pendingDeliveries':db.execute("SELECT count(*) FROM jobs WHERE target=? AND state='pending'",(target,)).fetchone()[0], 'outgoing':db.execute("SELECT count(*) FROM outgoing WHERE target=? AND state IN ('pending','processing')",(target,)).fetchone()[0], 'id': row[0] if row else None, 'guiBusy': gui_busy(), 'autoMode':doctor_active(db) or bool(db.execute("SELECT value FROM settings WHERE key='eyes_auto_lease'").fetchone()), 'autoFocus': db.execute("SELECT value FROM settings WHERE key='auto_focus'").fetchone() != ('0',)}
    if op == 'confirmSeen':
        if canonical(m.get('url')) != target: raise ValueError('Chat distinto del vinculado')
        ids=m.get('ids')
        if not isinstance(ids,list) or len(ids)>40 or not all(isinstance(i,str) and re.fullmatch(r'[A-Za-z0-9_-]{1,180}',i) for i in ids): raise ValueError('IDs inválidos')
        count=0
        for id_ in ids:
            count+=db.execute("UPDATE jobs SET state='submitted',note='ID confirmado en mensaje de usuario del chat vinculado' WHERE target=? AND id=? AND state='uncertain' AND (id NOT GLOB 'eyes-*' OR id GLOB 'eyes-stop-[0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f]') AND NOT EXISTS (SELECT 1 FROM images WHERE images.id=jobs.id)",(target,id_)).rowcount
        image_ids=m.get('imageIds',[])
        if not isinstance(image_ids,list) or len(image_ids)>12 or not all(isinstance(i,str) and re.fullmatch(r'eyes-[a-f0-9]{32}',i) for i in image_ids): raise ValueError('IDs de imagen inválidos')
        for id_ in image_ids:
            if db.execute("UPDATE jobs SET state='submitted',note='Imagen y texto confirmados en chat vinculado' WHERE target=? AND id=? AND state='uncertain'",(target,id_)).rowcount:
                count+=1
                db.execute('DELETE FROM images WHERE id=?',(id_,))
                db.execute("UPDATE jobs SET state='cancelled',note='Imagen reconciliada' WHERE target=? AND id IN (?,?) AND state='pending'",(target,'diag-error-'+id_,'diag-error-test-'+id_))
        return {'ok':True,'count':count}
    if op == 'claim':
        url = canonical(m.get('url'))
        if url != target: raise ValueError('Chat distinto del vinculado')
        id_ = m.get('id')
        michi26_cleanup(db,url)
        stopped=paused(db,url)
        if gui_busy(): return {'ok':False,'error':'Hay un diálogo de Kit Local abierto'}
        first=queue_lane(db,url) if stopped else next_job(db,url)
        if stopped and (not first or first[0]!=id_): raise ValueError('Cola en pausa')
        if not first or first[0]!=id_: raise ValueError('Orden de entrega inválido')
        image = db.execute('SELECT jpeg FROM images WHERE id=?',(id_,)).fetchone()
        if image and (m.get('imageDraft') is not True or len(image[0]) > 600*1024):
            return {'ok':False,'error':'Recarga la extensión compatible con Michi Eyes'}
        if (id_.startswith('eyes-') and re.fullmatch(r'eyes-stop-[a-f0-9]{32}',id_) is None) and not image: return {'ok':False,'error':'Captura no disponible'}
        updated = db.execute("UPDATE jobs SET state='claimed' WHERE id=? AND target=? AND state='pending'", (id_, url)).rowcount
        if not updated: return {'ok': False, 'error': 'Entrega ya reclamada o inexistente'}
        msg = db.execute('SELECT message FROM jobs WHERE id=?',(id_,)).fetchone()[0]
        response={'ok':True,'id':id_,'message':msg}
        boot=boot_id()
        if boot: db.execute('INSERT OR REPLACE INTO claim_boot VALUES (?,?)',(id_,boot))
        if image:
            response['image']=base64.b64encode(image[0]).decode('ascii')
            approval=db.execute('SELECT expires FROM image_approvals WHERE id=?',(id_,)).fetchone()
            response['autoUntil']=approval[0]*1000 if approval and approval[0]>time.time() else 0
            if db.execute('SELECT 1 FROM eyes_auto_jobs WHERE id=?',(id_,)).fetchone():
                meta=json.loads(db.execute("SELECT value FROM settings WHERE key='eyes_auto_meta'").fetchone()[0])
                response['autoUntil']=min(response['autoUntil'],int(meta['expires']*1000))
            db.execute('DELETE FROM image_approvals WHERE id=?',(id_,))
        return response
    if op == 'finish':
        state = m.get('state')
        if state not in ('submitted','uncertain','blocked'): raise ValueError('Estado inválido')
        n = db.execute("UPDATE jobs SET state=?, note=? WHERE id=? AND state='claimed'", (state, str(m.get('note',''))[:200], m.get('id'))).rowcount
        if n: db.execute('DELETE FROM claim_boot WHERE id=?',(m.get('id'),))
        if n and state=='submitted': db.execute('DELETE FROM images WHERE id=?',(m.get('id'),))
        # Report image delivery failure independently; never treat a manual draft as a failed send.
        id_=m.get('id'); note=str(m.get('note',''))
        if n and state in ('blocked','uncertain') and isinstance(id_,str) and re.fullmatch(r'eyes-[a-f0-9]{32}',id_) and not db.execute('SELECT 1 FROM michi26_watchdog_events WHERE job=?',(id_,)).fetchone():
            if not note.startswith('Borrador manual o autorización caducada'):
                row=db.execute('SELECT target FROM jobs WHERE id=?',(id_,)).fetchone()
                if row and row[0]==target:
                    msg=('Kit Local: diagnóstico de entrega de imagen. Código: IMAGE_DELIVERY_UNCONFIRMED. '
                         'Captura: '+id_+'. Estado: '+state+'. Etapa: '+image_failure_stage(note)+'. No se confirma la entrega. '
                         'Revisar el borrador y la cola; no repetir un envío incierto. No autoriza operaciones.')
                    db.execute("INSERT OR IGNORE INTO jobs (id,target,message,state) VALUES (?,?,?,'pending')",(('diag-error-' if doctor_active(db) else 'diag-error-test-')+id_,target,msg))
        return {'ok': bool(n)}
    raise ValueError('Operación no permitida')

def main():
    hdr = sys.stdin.buffer.read(4)
    if len(hdr) != 4: return
    size = struct.unpack('=I', hdr)[0]
    if size > 4*1024*1024: return
    try:
        raw = sys.stdin.buffer.read(size)
        if len(raw) != size: raise ValueError('Mensaje incompleto')
        with closing(db_open()) as db, db: response = handle(db, json.loads(raw))
    except (ValueError, TypeError, AttributeError, sqlite3.Error):
        response = {'ok': False, 'error': 'Solicitud rechazada por el puente local'}
    payload = json.dumps(response, ensure_ascii=False).encode('utf-8')
    sys.stdout.buffer.write(struct.pack('=I', len(payload)) + payload)
    sys.stdout.buffer.flush()

if __name__ == '__main__': main()
