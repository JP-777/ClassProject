'use strict';
const host = 'classproject_kit_local';
const native = m => browser.runtime.sendNativeMessage(host, m);
let running = false;
const reloadInjected = new Set();
let lastFocus = 0;
let michi31DesktopPending = false;
function canonical(value) {
  try { const u = new URL(value); if (u.origin === 'https://chatgpt.com' && /^\/(?:g\/[A-Za-z0-9_-]+\/)?c\/[A-Za-z0-9_-]{8,128}\/?$/.test(u.pathname)) return u.origin + u.pathname.replace(/\/$/, ''); } catch (_) {}
  return null;
}
// .27: show authoritative host lease only when the browser still owns it,
// or for Kit-activated metadata-only Watchdog leases (captureAllowed === false).
function michi27Sync(status) {
  if (michi26Session) {
    if (!status?.ok || status.target!==michi26Session.url || status.watchdogLease!==michi26Session.lease) {
      michi26Session=null;
      if (!status?.ok || !status.target || !status.watchdogLease || status.watchdogSource!=='kit' || status.watchdogCaptureAllowed!==false) return true;
    } else {
      return false;
    }
  }
  if (status?.ok && status.target && status.watchdogLease && status.watchdogSource==='kit' && status.watchdogCaptureAllowed===false) {
    michi26Session={lease:status.watchdogLease,url:status.target,tab:null,startTime:Date.now(),source:'kit',captureAllowed:false,mode:status.watchdogMode||'development',continuation:status.watchdogContinuation===true};
    return false;
  }
  return false;
}
function michi27Badge(text,title) {
  if (!michi26Session) return {text,title};
  return {text:text==='!'?'WD!':text==='...'?'WD…':'WD',title:'Michi Watchdog activo · '+title+' ['+text+']'};
}
async function michi27QueueRequest(status,url) {
  if(!status?.ok||status.target!==url||!status.queueReviewAllowed||status.guiBusy) return {ok:false,error:'Informe: hay una entrega o diálogo en curso'};
  return native({op:'submitBlock',url,id:'op-'+crypto.randomUUID(),payload:'<<<KIT-DELIVERY-STATUS>>>'});
}

async function badge(text, title, color='#375A86') {
  ({text,title}=michi27Badge(text,title));
  await browser.browserAction.setBadgeText({text});
  await browser.browserAction.setBadgeBackgroundColor({color});
  await browser.browserAction.setTitle({title});
}
browser.browserAction.onClicked.addListener(async tab => {
  try {
    const url = canonical(tab.url);
    if (!url) { await badge('!', 'Abre el chat de Kit antes de vincular', '#A33'); return; }
    const old = await native({op:'peek'}); michi27Sync(old);
    if (old.target === url) { await native({op:'unbind'}); michi26Session=null; await badge('OFF','Kit Local desvinculado'); return; }
    const result = await native({op:'bind',url});
    if (!result.ok) throw Error('Vinculación rechazada'); michi26Session=null;
    await badge('ON','Chat de Kit vinculado. Pulsa de nuevo en este chat para desvincular.');
  } catch (_) { await badge('!', 'No se pudo vincular: comprueba el host de Kit Local', '#A33'); }
});

// .26: explicit browser gesture, one exact bound tab, no all_urls permission.
let michi26Session=null;
let michi26CaptureEpoch=0;
browser.tabs.onActivated.addListener(()=>{michi26CaptureEpoch++;});
browser.windows.onFocusChanged.addListener(()=>{michi26CaptureEpoch++;});
browser.tabs.onUpdated.addListener((id,change)=>{if(change.url||change.status==='loading') michi26CaptureEpoch++;});
const wdMenus=[['michi26-start30','Iniciar sesión desarrollo/diagnóstico (30 s, captura del chat, 60 min)'],['michi26-start60','Iniciar sesión desarrollo/diagnóstico (60 s, captura del chat, 60 min)'],['michi26-stop','Finalizar sesión desarrollo/diagnóstico'],['michi26-queue','Solicitar informe de cola (vía independiente)']];
browser.menus.removeAll().then(()=>{for(const [id,title] of wdMenus) browser.menus.create({id,title,contexts:['browser_action']});}).catch(()=>{});
browser.menus.onClicked.addListener(async(info,tab)=>{
  try {
    const url=canonical(tab?.url),status=await native({op:'peek'});michi27Sync(status);
    if(!url||url!==status.target||!tab.active||!(await browser.windows.get(tab.windowId)).focused) return;
    const same=(await browser.tabs.query({url:'https://chatgpt.com/*'})).filter(t=>canonical(t.url)===url);
    if(same.length!==1||same[0].id!==tab.id) return;
    if(info.menuItemId==='michi26-queue') {
      const r=await michi27QueueRequest(status,url);
      await badge(r.ok?'CP':'!',r.ok?'Informe de cola solicitado por JP':'Informe no aceptado');return;
    }
    if(info.menuItemId==='michi26-stop') {
      const r=await native({op:'watchdogStop',url});if(r.ok){michi26Session=null;await badge('RDY','Michi Watchdog: sesión finalizada');}else await badge('!','Cierre Watchdog no confirmado','#A33');return;
    }
    if(!['michi26-start30','michi26-start60'].includes(info.menuItemId)) return;
    const lease=crypto.randomUUID(),seconds=info.menuItemId==='michi26-start60'?60:30,startTime=Date.now();
    const r=await native({op:'watchdogStart',url,lease,seconds});
    if(r.ok) {michi26Session={lease,url,tab:tab.id,startTime,source:'local_menu',captureAllowed:true};await badge('WD','Michi Watchdog: sesión autorizada ('+seconds+' s)');}
    else await badge('!','Michi Watchdog: sesión no iniciada; comprueba si ya hay una activa','#A33');
  } catch (_) {await badge('!','Michi Watchdog: operación local no confirmada','#A33');}
});
// .70: a Kit-issued development lease may observe metadata without focus.
// This branch cannot capture, activate, insert or send anything to the chat.
async function michi70MetadataWatchdog(status,tab,session) {
  const valid=s=>s?.ok && s.target===session.url && s.watchdogLease===session.lease && s.watchdogSource==='kit' && s.watchdogCaptureAllowed===false && s.watchdogMode==='development' && !!s.watchdogContinuation===!!session.continuation && !s.guiBusy && michi26Session===session;
  const unique=async()=>{const ts=(await browser.tabs.query({url:'https://chatgpt.com/*'})).filter(t=>canonical(t.url)===session.url);return ts.length===1&&ts[0].id===tab.id&&canonical((await browser.tabs.get(tab.id)).url)===session.url;};
  if(!valid(status)||!await unique()) return false;
  const request={op:'watchdogProbe',target:session.url,metadataOnly:true,continuation:session.continuation===true,lease:session.lease,startedAt:session.startTime};
  const probe=await browser.tabs.sendMessage(tab.id,request);
  if(!probe||!Number.isFinite(probe.observedAt)||probe.observedAt<session.startTime) return false;
  const base={url:session.url,lease:session.lease,turn:probe.turn,reason:probe.reason,...(probe.parent?{parent:probe.parent}:{})};
  const r=await native({op:'watchdogObserve',...base});
  if(r?.action!=='emit') return false;
  if(!await unique()) return false;
  const again=await browser.tabs.sendMessage(tab.id,request);
  if(!again||again.turn!==probe.turn||again.reason!==probe.reason||again.parent!==probe.parent||again.observedAt!==probe.observedAt||!valid(await native({op:'peek'}))||!await unique()) return false;
  const done=await native({op:'watchdogEmit',...base,image:null});
  if(done?.ok&&done.emitted){await badge('WD','Michi Watchdog: aviso de metadatos registrado');return true;}
  return false;
}

async function michi26Watchdog(status,tab) {
  const session=michi26Session;
  if(!session||session.url!==status.target||status.guiBusy) return false;
  if(session.source!=='kit'&&session.tab!==tab.id) return false;
  try {
    if(session.source==='kit' && session.captureAllowed===false && session.mode==='development') return await michi70MetadataWatchdog(status,tab,session);
    const probe=await browser.tabs.sendMessage(tab.id,{op:'watchdogProbe',target:status.target});
    if(!probe||!Number.isFinite(probe.observedAt)||probe.observedAt<session.startTime) return false;
    const base={url:status.target,lease:session.lease,turn:probe.turn,reason:probe.reason};
    const r=await native({op:'watchdogObserve',...base});
    if(r?.action!=='emit') return false;
    let image=null;
    // activeTab is granted by the local menu click, never requested from the chat.
    const before=await browser.tabs.get(tab.id);
    const unique=(await browser.tabs.query({url:'https://chatgpt.com/*'})).filter(t=>canonical(t.url)===status.target);
    if(unique.length!==1||unique[0].id!==tab.id||canonical(before.url)!==status.target||!before.active||!(await browser.windows.get(tab.windowId)).focused) return false;
    const captureEpoch=michi26CaptureEpoch;
    const allowImage=session.source!=='kit'&&session.captureAllowed!==false&&probe.image;
    if(allowImage) {
      try {
        const data=await browser.tabs.captureVisibleTab(tab.windowId,{format:'jpeg',quality:55});
        if(typeof data==='string'&&data.startsWith('data:image/jpeg;base64,')&&data.length<819200) image=data.slice('data:image/jpeg;base64,'.length);
      } catch (_) { /* A revoked gesture or unavailable API gives text only. */ }
    }
    const after=await browser.tabs.get(tab.id), again=await browser.tabs.sendMessage(tab.id,{op:'watchdogProbe',target:status.target});
    const fresh=await native({op:'peek'});
    if(canonical(after.url)!==status.target||!after.active||!(await browser.windows.get(tab.windowId)).focused||!again||again.turn!==probe.turn||again.reason!==probe.reason||fresh.target!==status.target||fresh.guiBusy||michi26Session!==session) return false;
    if(!allowImage||!again.image||michi26CaptureEpoch!==captureEpoch) image=null;
    const done=await native({op:'watchdogEmit',...base,image});
    if(done.ok&&done.emitted) {await badge('WD','Michi Watchdog: aviso único registrado');return true;}
  } catch (_) { /* Never retry an ambiguous send. Host deduplicates by turn. */ }
  return false;
}

let michi46LastProbe=0;

// The native claim persists across extension reloads; no retry after ambiguity.
let michi47Attempt=null;
async function michi47OpenStep(status,tab,win) {
  let plan;
  try{plan=await native({op:'continuityOpenPoll',url:status.target});}catch(_){return false;}
  if(!plan?.active){michi47Attempt=null;return false;}
  if(plan.state==='candidate'||plan.state==='failed')return true;
  const source=status.target, nonce=plan.nonce;
  const report=async(code,dest,diagnostic)=>{try{await native({op:'continuityOpenResult',url:source,nonce,code,...(dest?{dest}:{}),...(diagnostic?{diagnostic}:{})});}catch(_){}michi47Attempt=null;};
  if(plan.state==='armed') {
    if(!tab.active||!win.focused||status.guiBusy||status.id||status.outgoing||status.paused)return true;
    const claim=await native({op:'continuityOpenClaim',url:source,nonce});
    if(!claim?.ok)return true;
    // Claim before any browser action; even a lost response must not create twice.
    try {
      const link=await browser.tabs.sendMessage(tab.id,{op:'continuityProjectLink',target:source});
      const project=source.replace(/\/c\/[A-Za-z0-9_-]{8,128}$/,'/project');
      if(!link?.ok||link.project!==project){await report(['PROJECT_ID_INVALID', 'SOURCE_BUSY', 'SOURCE_EDITOR', 'SOURCE_DRAFT', 'SOURCE_ATTACHMENTS', 'SOURCE_NOT_READY', 'SOURCE_CHANGED', 'FOCUS_LOST'].includes(link?.code)?link.code:'PROJECT_ID_INVALID');return true;}
      const old=(await browser.tabs.query({url:'https://chatgpt.com/*'})).map(t=>({id:t.id,url:canonical(t.url)}));
      const fresh=await browser.tabs.get(tab.id), w=await browser.windows.get(tab.windowId);
      const permit=await native({op:'continuityOpenPermit',url:source,nonce});
      if(!permit?.ok||!fresh.active||!w.focused||canonical(fresh.url)!==source){await report('SOURCE_CHANGED');return true;}
      const newTab=await browser.tabs.create({url:project,windowId:tab.windowId,active:true});
      if(old.some(t=>t.id===newTab.id)||newTab.windowId!==tab.windowId){await report('CREATE_UNCONFIRMED');return true;}
      michi47Attempt={nonce,source,sourceId:tab.id,id:newTab.id,windowId:tab.windowId,project,old:old.map(t=>t.url).filter(Boolean),stage:'landing',deadline:Math.min(plan.expires*1000,Date.now()+210000),created:Date.now()};
    }catch(_){await report('CREATE_UNCONFIRMED');}
    return true;
  }
  const a=michi47Attempt;
  if(!a||a.nonce!==nonce||a.source!==source)return true; // no re-creation after restart
  try {
    if(Date.now()>=a.deadline){await report(a.stage==='landing'?(a.lastLanding||'CREATE_UNCONFIRMED'):'DESTINATION_UNVERIFIED');return true;}
    const t=await browser.tabs.get(a.id), original=await browser.tabs.get(a.sourceId), w=await browser.windows.get(a.windowId);
    if(canonical(original.url)!==source||t.windowId!==a.windowId){await report('SOURCE_CHANGED');return true;}
    if(!t.active||!w.focused){await report('FOCUS_LOST');return true;}
    if(a.stage==='landing') {
      if(t.status!=='complete')return true;
      if(t.url?.replace(/\/$/,'')!==a.project){a.lastLanding='LANDING_ROUTE_UNKNOWN';return true;}
      if(plan.probeOnly===true){
        // Never run the bootstrap or verify branches in diagnostic mode.
        // Wait for two equal observations after landing has had time to render.
        if(Date.now()-a.created<5000)return true;
        let probe;
        try{probe=await browser.tabs.sendMessage(a.id,{op:'continuityComposerProbe',source,project:a.project});}catch(_){return true;}
        if(!probe?.ok||!probe.diagnostic)return true;
        const signature=JSON.stringify(probe.diagnostic);
        if(a.probeSignature!==signature){a.probeSignature=signature;return true;}
        const permit=await native({op:'continuityOpenPermit',url:source,nonce});
        const latest=await browser.tabs.get(a.id), currentWindow=await browser.windows.get(a.windowId);
        if(!permit?.ok||!latest.active||!currentWindow.focused||latest.url?.replace(/\/$/,'')!==a.project){await report('SOURCE_CHANGED');return true;}
        await report('COMPOSER_DIAG',null,probe.diagnostic);return true;
      }
      // Let document_idle load. A readiness probe never inserts or clicks.
      let ready;
      try{ready=await browser.tabs.sendMessage(a.id,{op:'continuityLandingReady',source,project:a.project});}catch(_){return true;}
      if(!ready?.ok){
        a.lastLanding=['LANDING_ROUTE_UNKNOWN', 'LANDING_HAS_TURNS', 'LANDING_BUSY', 'LANDING_EDITOR', 'LANDING_DRAFT', 'LANDING_ATTACHMENTS', 'LANDING_NOT_READY', 'FOCUS_LOST'].includes(ready?.code)?ready.code:'LANDING_NOT_READY';
        if(['LANDING_HAS_TURNS','LANDING_DRAFT','LANDING_ATTACHMENTS','FOCUS_LOST'].includes(a.lastLanding))await report(a.lastLanding);
        return true;
      }
      const permit=await native({op:'continuityOpenPermit',url:source,nonce});
      if(!permit?.ok){await report('SOURCE_CHANGED');return true;}
      a.stage='sent'; // before send; never retry even if its promise rejects
      try{const sent=await browser.tabs.sendMessage(a.id,{op:'continuityBootstrap',source,project:a.project,nonce});if(!sent?.ok){await report('BOOTSTRAP_UNCONFIRMED');return true;}}catch(_){/* navigation can disconnect the port; inspect evidence only */}
      return true;
    }
    if(plan.probeOnly===true){await report('DESTINATION_UNVERIFIED');return true;}
    const dest=canonical(t.url);
    if(!dest)return true;
    if(dest===source||a.old.includes(dest)||dest.replace(/\/c\/[A-Za-z0-9_-]{8,128}$/,'/project')!==a.project){await report('DESTINATION_UNVERIFIED');return true;}
    const matches=(await browser.tabs.query({url:'https://chatgpt.com/*'})).filter(t=>canonical(t.url)===dest);
    if(matches.length!==1||matches[0].id!==a.id){await report('DESTINATION_UNVERIFIED');return true;}
    let proof;
    try{proof=await browser.tabs.sendMessage(a.id,{op:'continuityVerify',source,nonce});}catch(_){return true;}
    if(!proof?.ok||proof.dest!==dest)return true;
    // Prime the history baseline without authorizing an existing block.
    await browser.tabs.sendMessage(a.id,{op:'autoScan',target:dest,allowCopy:false,probeOnly:true});
    const latest=await browser.tabs.get(a.id), latestWindow=await browser.windows.get(a.windowId);
    if(canonical(latest.url)!==dest||!latest.active||!latestWindow.focused){await report('DESTINATION_UNVERIFIED');return true;}
    const proof2=await browser.tabs.sendMessage(a.id,{op:'continuityVerify',source,nonce});
    if(proof2?.ok&&proof2.dest===dest)await report('VERIFIED',dest);
  }catch(_){await report('DESTINATION_UNVERIFIED');}
  return true;
}

async function tick() {
  if (running) return; running = true;
  let job = null;
  try {
    let status = await native({op:'peek'}); if(michi27Sync(status)) await badge(status.target?'RDY':'OFF','Michi Watchdog: autorización local terminada');
    if (!status.ok || !status.target) return;
    const tabs = (await browser.tabs.query({url:'https://chatgpt.com/*'})).filter(t => canonical(t.url) === status.target);
    if (tabs.length !== 1) { if (!status.id) return; await badge('...', 'Entrega pendiente: abre una sola pestaña del chat vinculado'); return; }
    const tab = tabs[0];
    const win = await browser.windows.get(tab.windowId);
    if(await michi47OpenStep(status,tab,win))return;
    // At most one metadata-only probe per 20 seconds; never alters autoScan.
    if (Date.now()-michi46LastProbe>=20000 && tab.active && win.focused && !status.guiBusy) {
      michi46LastProbe=Date.now();
      try {
        const probe=await browser.tabs.sendMessage(tab.id,{op:'continuityProbe',target:status.target});
        if (probe?.ok && canonical((await browser.tabs.get(tab.id)).url)===status.target) await native({op:'continuityObserve',url:status.target,code:probe.code,turns:probe.turns});
      } catch (_) { /* Observation never affects command authorization. */ }
    }
    // Reload only after a verified installation receipt and an empty, idle editor.
    // Native host owns the one-shot marker; no remote debugger or page refresh.
    const reloadVersion=browser.runtime.getManifest().version;
    let reloadPlan=await native({op:'reloadPoll',url:status.target,version:reloadVersion});
    if ((reloadPlan?.action==='claim' || reloadPlan?.action==='confirm') && !status.guiBusy && !status.paused && !status.id && tab.active && win.focused) {
      let probe=null;
      try { probe=await browser.tabs.sendMessage(tab.id,{op:'reloadVersion',target:status.target}); } catch (_) {
        if (reloadPlan.action==='confirm' && canonical((await browser.tabs.get(tab.id)).url)===status.target && !reloadInjected.has(tab.id)) {
          reloadInjected.add(tab.id);
          try { await browser.tabs.executeScript(tab.id,{file:'content.js',allFrames:false}); } catch (_) {}
          try { probe=await browser.tabs.sendMessage(tab.id,{op:'reloadVersion',target:status.target}); } catch (_) {}
        }
      }
      if (!probe?.ok || probe.version!==reloadVersion) return;
      if (reloadPlan.action==='claim') {
        const claim=await native({op:'reloadClaim',url:status.target,version:reloadVersion});
        if (claim?.action==='reload') browser.runtime.reload();
        return;
      }
      await native({op:'reloadConfirm',url:status.target,version:reloadVersion,contentVersion:probe.version});
      return;
    }
    if (!tab.active || !win.focused) {
      // A completed new assistant block also needs focus, even with an empty delivery queue.
      let probe = null;
      if (!status.id && !status.paused && !status.guiBusy) {
        try { probe=await browser.tabs.sendMessage(tab.id,{op:'autoScan',target:status.target,allowCopy:true,probeOnly:true}); } catch (_) {}
      }
      const reconcilePending=!!status.review?.length || !!status.captureReview;
      if (!status.id && !probe?.needsFocus && !reconcilePending) {
        if(michi26Session?.source==='kit' && michi26Session.captureAllowed===false && michi26Session.mode==='development' && await michi26Watchdog(status,tab)) return;
        if (michi31DesktopPending) {await native({op:'desktopClear',url:status.target});michi31DesktopPending=false;}
        return;
      }
      // .31: verify a single Firefox window and ask KWin about its desktop.
      // No browser.windows.update({focused:true}) across a desktop boundary.
      const normal=await browser.windows.getAll({windowTypes:['normal']});
      if (normal.length!==1 || normal[0].id!==tab.windowId) {
        await badge('...', 'Michi Voice: ventana de Firefox no inequívoca; vuelve al chat vinculado'); return;
      }
      const reason=status.id?'delivery':(status.review?.length?'review':(status.captureReview?'capture':'outgoing'));
      const deskRequest={op:'desktopProbe',url:status.target,kind:reason,id:status.id||null};
      if (status.guiBusy) return;
      michi31DesktopPending=true;
      const desk=await native(deskRequest);
      if (!desk.ok || desk.state!=='same') {
        await badge('...',desk.state==='other'?'Comunicaciones pendientes en el escritorio de Kit Local':'Comprobando escritorio virtual; no se fuerza el foco'); return;
      }
      const idleSeconds=status.autoMode ? 15 : 30;
      if (!status.autoFocus || status.guiBusy || Date.now()-lastFocus < 15000 || await browser.idle.queryState(idleSeconds) !== 'idle') {
        await badge('...', 'Pendiente: esperando '+idleSeconds+' s de inactividad y sin diálogo local'); return;
      }
      const fresh=await native({op:'peek'});
      if (fresh.target!==status.target || fresh.id!==status.id || fresh.guiBusy || !fresh.autoFocus || !!fresh.autoMode!==!!status.autoMode || await browser.idle.queryState(idleSeconds)!=='idle') return;
      if (fresh.paused && !fresh.review?.length && !(fresh.queueLane && fresh.id)) return;
      if (!fresh.id && !fresh.review?.length && !fresh.captureReview) {
        const again=await browser.tabs.sendMessage(tab.id,{op:'autoScan',target:fresh.target,allowCopy:true,probeOnly:true});
        if (!again?.needsFocus) return;
      }
      // Before any passive focus change, verify that the composer is empty,
      // idle and still belongs to the exact linked chat. No delivery authority
      // follows from this probe.
      if (!fresh.autoMode) {
        if (fresh.paused || (reason!=='delivery' && reason!=='outgoing')) return;
        const ready=await browser.tabs.sendMessage(tab.id,{op:'focusProbe',target:fresh.target});
        if (!ready?.ok || await browser.idle.queryState(idleSeconds)!=='idle') return;
      }
      const sameWork=(s)=>s.ok && s.target===fresh.target && s.id===fresh.id &&
        !!s.autoMode===!!fresh.autoMode && s.paused===fresh.paused &&
        s.captureReview===fresh.captureReview && JSON.stringify((s.review||[]).map(x=>x.id))===JSON.stringify((fresh.review||[]).map(x=>x.id)) &&
        s.autoFocus && !s.guiBusy;
      const latest=await browser.tabs.get(tab.id);
      const normals=await browser.windows.getAll({windowTypes:['normal']});
      const unique=(await browser.tabs.query({url:'https://chatgpt.com/*'})).filter(t=>canonical(t.url)===fresh.target);
      if (canonical(latest.url)!==fresh.target || latest.windowId!==tab.windowId || normals.length!==1 || normals[0].id!==tab.windowId || unique.length!==1 || unique[0].id!==tab.id || !sameWork(await native({op:'peek'}))) return;
      if (await browser.idle.queryState(idleSeconds)!=='idle') return;
      lastFocus=Date.now();
      await browser.tabs.update(tab.id,{active:true});
      const verified=await browser.windows.get(tab.windowId);
      if (!verified.focused) {
        if (reason==='outgoing') {
          const again=await browser.tabs.sendMessage(tab.id,{op:'autoScan',target:fresh.target,allowCopy:true,probeOnly:true});
          if (!again?.needsFocus) return;
        }
        let editorReady=false;
        if (!fresh.autoMode) {
          const ready=await browser.tabs.sendMessage(tab.id,{op:'focusProbe',target:fresh.target});
          if (!ready?.ok) return;
          editorReady=true;
        }
        const nowTab=await browser.tabs.get(tab.id);
        const nowWindows=await browser.windows.getAll({windowTypes:['normal']});
        if (canonical(nowTab.url)!==fresh.target || nowTab.windowId!==tab.windowId || !nowTab.active || nowWindows.length!==1 || nowWindows[0].id!==tab.windowId || !sameWork(await native({op:'peek'})) || await browser.idle.queryState(idleSeconds)!=='idle') return;
        const requested=await native({...deskRequest,activate:true,autoMode:!!fresh.autoMode,editorReady});
        await badge('...',requested.ok?'KWin: retorno al mismo escritorio solicitado; esperando foco real':'KWin: retorno no autorizado; esperando foco real');
      } else await badge('...', 'Firefox activado; se verificará el foco del editor');
      return;
    }
    if (michi31DesktopPending) {await native({op:'desktopClear',url:status.target});michi31DesktopPending=false;}
    if (status.guiBusy) return;
    if (status.review?.length) {
      try {
        const evidence=await browser.tabs.sendMessage(tab.id,{op:'reconcile',target:status.target,review:status.review});
        const ids=(evidence?.ids||[]).filter(id=>status.review.some(j=>j.id===id));
        const imageIds=(evidence?.imageIds||[]).filter(id=>status.review.some(j=>j.id===id && j.image));
        if (ids.length || imageIds.length) {await native({op:'confirmSeen',url:status.target,ids,imageIds}); status=await native({op:'peek'}); if(michi27Sync(status)) await badge(status.target?'RDY':'OFF','Michi Watchdog: autorización local terminada'); if (!status.ok || status.target!==canonical(tab.url) || status.guiBusy) return;}
      } catch (_) { /* Unproven deliveries stay unresolved. */ }
    }
    if (status.paused) {
      if (!status.queueReviewAllowed) {await badge('!', 'Entrega en tránsito; no se altera la cola','#A33');return;}
      try {
        const scan=await browser.tabs.sendMessage(tab.id,{op:'autoScan',target:status.target,allowCopy:true,nativeQueue:true});
        const raw=scan?.outgoing?.payload;
        if (typeof raw==='string' && (raw==='<<<KIT-DELIVERY-STATUS>>>' || raw==='<<<KIT-DIAG-WATCHDOG>>>' || raw==='<<<KIT-WATCHDOG-STOP>>>' || /^<<<KIT-WATCHDOG-START (desarrollo|desarrollo-continuo|trabajo) (30|60)>>>$/.test(raw) || /^<<<KIT-DELIVERY-RESOLVE queue-report-[a-f0-9]{32} [A-Za-z0-9_-]{1,180} (submitted|cancelled|retry)>>>$/.test(raw))) {
          const result=await native({op:'submitBlock',url:status.target,...scan.outgoing});
          if (result.ok) await browser.tabs.sendMessage(tab.id,{op:'autoAck',target:status.target,id:scan.outgoing.id});
          return;
        }
      } catch (_) {}
      if (!status.queueLane || !status.id) {if(await michi26Watchdog(status,tab)) return; await badge('!', 'Cola en pausa; solo informe o resolución de Kit','#A33');return;}
    }
    // Observe only the unique, focused, explicitly linked chat. Never copy while a delivery is queued.
    if (!status.paused) try {
      const scan = await browser.tabs.sendMessage(tab.id,{op:'autoScan',target:status.target,allowCopy:true,nativeQueue:true});
      if (scan?.validatorError) {
        const r=await native({op:'validatorError',url:status.target,...scan.validatorError});
        if(r.ok) await browser.tabs.sendMessage(tab.id,{op:'autoAck',target:status.target,id:scan.validatorError.id});
        await badge('!','Michi Validator: instrucción bloqueada','#A33');
        return;
      }
      if (scan?.downloadCandidate) {
        const candidate=scan.downloadCandidate;
        const fresh=await native({op:'peek'});
        if (!fresh.ok||fresh.target!==status.target||fresh.paused||fresh.guiBusy||fresh.id) return;
        const grant=await native({op:'downloadClaim',url:status.target,id:candidate.id,payload:candidate.payload});
        if (!grant.ok) {await badge('!',grant.error||'Descarga no autorizada','#A33');return;}
        const click=await browser.tabs.sendMessage(tab.id,{op:'downloadClick',target:status.target,...candidate});
        await badge(click?.ok?'...':'!',click?.ok?'Descarga solicitada; esperando verificación local':'Descarga no iniciada; no se repetirá');
        return;
      }
      if (scan?.outgoing) {
        const r=await native({op:'submitBlock',url:status.target,...scan.outgoing});
        if (r.ok) {await browser.tabs.sendMessage(tab.id,{op:'autoAck',target:status.target,id:scan.outgoing.id}); await badge('CP','Solicitud persistida: '+r.state,'#28754D');}
        else await badge('!',r.error||'Solicitud aún no aceptada','#A33');
        return;
      }
      if (scan?.waiting) return;
      if (scan?.copied) await badge('CP','Bloque nuevo de Kit copiado al portapapeles','#28754D');
      if (scan?.error) await badge('!','Autocopiado detenido: '+scan.error,'#A33');
      if (!status.id && scan?.status && !scan?.copied && !scan?.error) await badge(scan.status,(scan.note || 'Autocopiado')+' · Entregas aisladas: '+status.held+' · Solicitudes locales: '+(status.outgoing||0));
    } catch (_) { /* Preserve the previously validated delivery path. */ }
    if (!status.paused && !status.id && status.captureReview && !status.guiBusy) {
      const ready=await browser.tabs.sendMessage(tab.id,{op:'ready',target:status.target});
      if (ready?.ok && await browser.idle.queryState(15)==='idle') {
        const r=await native({op:'captureReady',url:status.target,task:status.captureReview});
        if (r.ok) await badge('...', 'Revisión visual: '+status.captureReview+'; captura autorizada en espera');
      }
      return;
    }
    if (!status.id || status.guiBusy) {await michi26Watchdog(status,tab);return;}
    const ready = await browser.tabs.sendMessage(tab.id,{op:'ready',target:status.target});
    if (!ready || !ready.ok) { await badge('...', 'Entrega pendiente ('+(status.pendingDeliveries??'?')+'): ' + (ready?.reason || 'Sin respuesta del editor')); return; }
    const claimed = await native({op:'claim',url:status.target,id:status.id,imageDraft:true});
    if (!claimed.ok) { if (claimed.error) await badge('!',claimed.error,'#A33'); return; }
    job = claimed.id;
    const result = await browser.tabs.sendMessage(tab.id,{op:claimed.image?'deliverImage':'deliver',target:status.target,id:claimed.id,message:claimed.message,image:claimed.image,autoUntil:claimed.autoUntil||0});
    const state = result && ['submitted','blocked','uncertain'].includes(result.state) ? result.state : 'uncertain';
    await native({op:'finish',id:job,state,note:result?.note || ''});
    job = null;
    await badge(state === 'submitted' ? 'OK' : '!', state === 'submitted' ? 'Mensaje enviado en la interfaz de ChatGPT' : 'Entrega no confirmada. Revisa el chat y el historial local.', state === 'submitted' ? '#28754D' : '#A33');
  } catch (_) {
    if (job) { try { await native({op:'finish',id:job,state:'uncertain',note:'Conexión interrumpida; no reenviar automáticamente'}); } catch (_) {} }
    await badge('!', 'Puente no disponible o envío sin confirmar', '#A33');
  } finally { running = false; }
}
setInterval(tick, 2500);
tick();
