'use strict';
const host = 'classproject_kit_local';
const native = m => browser.runtime.sendNativeMessage(host, m);
let running = false;
const reloadInjected = new Set();
let lastFocus = 0;
function canonical(value) {
  try { const u = new URL(value); if (u.origin === 'https://chatgpt.com' && /^\/(?:g\/[A-Za-z0-9_-]+\/)?c\/[A-Za-z0-9_-]{8,128}\/?$/.test(u.pathname)) return u.origin + u.pathname.replace(/\/$/, ''); } catch (_) {}
  return null;
}
async function badge(text, title, color='#375A86') {
  await browser.browserAction.setBadgeText({text});
  await browser.browserAction.setBadgeBackgroundColor({color});
  await browser.browserAction.setTitle({title});
}
browser.browserAction.onClicked.addListener(async tab => {
  try {
    const url = canonical(tab.url);
    if (!url) { await badge('!', 'Abre el chat de Kit antes de vincular', '#A33'); return; }
    const old = await native({op:'peek'});
    if (old.target === url) { await native({op:'unbind'}); await badge('OFF','Kit Local desvinculado'); return; }
    const result = await native({op:'bind',url});
    if (!result.ok) throw Error('Vinculación rechazada');
    await badge('ON','Chat de Kit vinculado. Pulsa de nuevo en este chat para desvincular.');
  } catch (_) { await badge('!', 'No se pudo vincular: comprueba el host de Kit Local', '#A33'); }
});
async function tick() {
  if (running) return; running = true;
  let job = null;
  try {
    let status = await native({op:'peek'});
    if (!status.ok || !status.target) return;
    const tabs = (await browser.tabs.query({url:'https://chatgpt.com/*'})).filter(t => canonical(t.url) === status.target);
    if (tabs.length !== 1) { if (!status.id) return; await badge('...', 'Entrega pendiente: abre una sola pestaña del chat vinculado'); return; }
    const tab = tabs[0];
    const win = await browser.windows.get(tab.windowId);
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
      if (!status.id && !probe?.needsFocus && !reconcilePending) return;
      const idleSeconds=status.autoMode ? 15 : 30;
      if (!status.autoFocus || status.guiBusy || Date.now()-lastFocus < 15000 || await browser.idle.queryState(idleSeconds) !== 'idle') {
        await badge('...', 'Pendiente: esperando '+idleSeconds+' s de inactividad y sin diálogo local'); return;
      }
      const fresh=await native({op:'peek'});
      if (fresh.target!==status.target || fresh.id!==status.id || fresh.guiBusy || !fresh.autoFocus || !!fresh.autoMode!==!!status.autoMode || await browser.idle.queryState(idleSeconds)!=='idle') return;
      if (fresh.paused && !fresh.review?.length) return;
      if (!fresh.id && !fresh.review?.length && !fresh.captureReview) {
        const again=await browser.tabs.sendMessage(tab.id,{op:'autoScan',target:fresh.target,allowCopy:true,probeOnly:true});
        if (!again?.needsFocus) return;
      }
      lastFocus=Date.now();
      await browser.tabs.update(tab.id,{active:true});
      try { await browser.windows.update(tab.windowId,{focused:true}); } catch (_) {}
      const verified=await browser.windows.get(tab.windowId);
      if (!verified.focused && (fresh.autoMode || fresh.id) && await browser.idle.queryState(idleSeconds)==='idle') {
        // Only one browser window; the monitor limits handoff to registered Konsole.
        const normal=await browser.windows.getAll({windowTypes:['normal']});
        if (normal.length!==1 || normal[0].id!==tab.windowId) {
          await badge('...', 'KWin: retorno omitido; deja una única ventana normal de Firefox'); return;
        }
        const current=await native({op:'peek'});
        if (current.target===fresh.target && current.id===fresh.id && !!current.autoMode===!!fresh.autoMode && current.autoFocus && !current.guiBusy && (current.autoMode || !current.paused) && await browser.idle.queryState(idleSeconds)==='idle') {
          // Outside Doctor, only a specific pending text delivery can request focus.
          if (!current.autoMode) {
            const ready=await browser.tabs.sendMessage(tab.id,{op:'focusProbe',target:current.target});
            if (!ready?.ok || await browser.idle.queryState(idleSeconds)!=='idle') {await badge('...', 'KWin: '+(ready?.reason||'editor no verificable o actividad reciente')); return;}
          }
          const r=await native({op:'focusRequest',url:fresh.target,id:current.id||null,passive:!current.autoMode});
          if (r.ok) {await badge('...', 'KWin: retorno al chat solicitado; esperando foco real'); return;}
          await badge('...', 'KWin: solicitud de retorno rechazada por el host'); return;
        }
      }
      await badge('...', verified.focused ? 'Firefox activado; se verificará el foco del editor' : 'El escritorio no concedió foco a Firefox; se reintentará si sigue inactivo');
      return;
    }
    if (status.guiBusy) return;
    if (status.review?.length) {
      try {
        const evidence=await browser.tabs.sendMessage(tab.id,{op:'reconcile',target:status.target,review:status.review});
        const ids=(evidence?.ids||[]).filter(id=>status.review.some(j=>j.id===id));
        const imageIds=(evidence?.imageIds||[]).filter(id=>status.review.some(j=>j.id===id && j.image));
        if (ids.length || imageIds.length) {await native({op:'confirmSeen',url:status.target,ids,imageIds}); status=await native({op:'peek'}); if (!status.ok || status.target!==canonical(tab.url) || status.guiBusy) return;}
      } catch (_) { /* Unproven deliveries stay unresolved. */ }
    }
    if (status.paused) {
      if (!status.queueReviewAllowed) {await badge('!', 'Entrega en tránsito; no se altera la cola','#A33');return;}
      try {
        const scan=await browser.tabs.sendMessage(tab.id,{op:'autoScan',target:status.target,allowCopy:true,nativeQueue:true});
        const raw=scan?.outgoing?.payload;
        if (typeof raw==='string' && (raw==='<<<KIT-DELIVERY-STATUS>>>' || /^<<<KIT-DELIVERY-RESOLVE queue-report-[a-f0-9]{32} [A-Za-z0-9_-]{1,180} (submitted|cancelled|retry)>>>$/.test(raw))) {
          const result=await native({op:'submitBlock',url:status.target,...scan.outgoing});
          if (result.ok) await browser.tabs.sendMessage(tab.id,{op:'autoAck',target:status.target,id:scan.outgoing.id});
          return;
        }
      } catch (_) {}
      if (!status.queueLane || !status.id) {await badge('!', 'Cola en pausa; solo informe o resolución de Kit','#A33');return;}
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
    if (!status.id || status.guiBusy) return;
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
