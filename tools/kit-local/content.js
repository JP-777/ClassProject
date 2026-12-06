'use strict';
const canonical = () => location.origin + location.pathname.replace(/\/$/, '');
const sleep = ms => new Promise(r => setTimeout(r,ms));
const norm = s => s.replace(/\s+/g,' ').trim();
function visible(e) {
  if (!e || !e.getClientRects().length || e.closest('[hidden], [aria-hidden="true"], [inert]')) return false;
  const style = getComputedStyle(e);
  return style.visibility !== 'hidden' && style.visibility !== 'collapse' && style.display !== 'none';
}
// The composer may contain both a hidden textarea and an editable surface.
const editorSelector = 'textarea, [contenteditable="true"], [contenteditable="plaintext-only"], [role="textbox"]';
const exactSelector = '#prompt-textarea, [data-testid="prompt-textarea"]';
const scopeSelector = 'form, #composer, #thread-bottom, [data-testid="composer"], [data-testid="composer-container"], [class*="ComposerLayoutRoot-"]';
const modernSelector = '.ProseMirror[role="textbox"][contenteditable="true"][aria-label="Ask ChatGPT"], .ProseMirror[role="textbox"][contenteditable="true"][aria-label="Pregunta a ChatGPT"]';
const label = b => (b.getAttribute('aria-label') || '').trim();
const sendLabel = /^(send|send prompt|send message|enviar|enviar mensaje|enviar pregunta|enviar prompt)$/i;
const stopLabel = /^(stop|stop generating|stop generation|stop response|stop streaming|detener|detener respuesta|detener generación|detener la generación)$/i;
const voiceLabel = /^(start voice|iniciar voz|iniciar modo de voz)$/i;
// November 2026: semantic composer attributes, not generated CSS classes.
const fieldEditorSelector = '.ProseMirror[data-composer-markdown][role="textbox"][contenteditable="true"][aria-label="Ask ChatGPT"], .ProseMirror[data-composer-markdown][role="textbox"][contenteditable="true"][aria-label="Pregunta a ChatGPT"]';
const attachLabel = /^(add files and more|adjuntar archivos y más|añadir archivos y más|agregar archivos y más)$/i;
const dictateLabel = /^(dictate|dictar)$/i;
// .50: narrowly scoped fallback for the observed project landing composer.
// Never use it for an ordinary conversation or an arbitrary textbox.
function michi50LandingRoute() {
  return /^https:\/\/chatgpt\.com\/g\/[A-Za-z0-9_-]+\/project$/.test(canonical());
}
function michi50Enabled(b) {
  return !b.disabled && !b.closest('[aria-disabled="true"], [inert], fieldset[disabled]');
}
function michi50Root(p) {
  if (!michi50LandingRoute() || !p?.matches('[data-composer-markdown][role="textbox"]') || !p.isContentEditable || !p.hasAttribute('contenteditable') || p instanceof HTMLTextAreaElement || editorDisabled(p)) return null;
  const all=distinctEditors([...document.querySelectorAll(editorSelector)]);
  if (all.length!==1 || all[0]!==p) return null;
  const root=p.closest('fieldset');
  if (!visible(root) || root.querySelector('[data-message-author-role], [class*="DilResponseRoot-"]')) return null;
  const editors=distinctEditors([...root.querySelectorAll(editorSelector)]);
  if (editors.length!==1 || editors[0]!==p) return null;
  const buttons=[...root.querySelectorAll('button,[role="button"]')].filter(visible);
  const attach=buttons.filter(b=>attachLabel.test(label(b)));
  const dictate=buttons.filter(b=>dictateLabel.test(label(b)));
  const voice=buttons.filter(b=>voiceLabel.test(label(b)));
  const send=buttons.filter(b=>sendLabel.test(label(b))||b.getAttribute('data-testid')==='send-button');
  if (attach.length!==1 || dictate.length>1 || voice.length>1 || send.length>1) return null;
  // Dictation/voice may disappear when the app replaces them with Send.
  if (dictate.length!==1 && send.length!==1) return null;
  return root;
}
function michi50Idle(p,root) {
  const buttons=[...root.querySelectorAll('button,[role="button"]')].filter(visible);
  const voice=buttons.filter(b=>voiceLabel.test(label(b)));
  const dictate=buttons.filter(b=>dictateLabel.test(label(b)));
  const attach=buttons.filter(b=>attachLabel.test(label(b)));
  return voice.length===1 && michi50Enabled(voice[0]) && dictate.length===1 && michi50Enabled(dictate[0]) && attach.length===1 && michi50Enabled(attach[0]) && !buttons.some(b=>(sendLabel.test(label(b))||b.getAttribute('data-testid')==='send-button') && michi50Enabled(b));
}
function fieldRoot(p) {
  if (michi50LandingRoute() && p?.matches('[data-composer-markdown][role="textbox"]')) return michi50Root(p);
  if (!p?.matches(fieldEditorSelector)) return null;
  const root=p.closest('fieldset');
  if (!visible(root)) return null;
  const editors=distinctEditors([...root.querySelectorAll(editorSelector)]);
  if (editors.length!==1 || editors[0]!==p) return null;
  const buttons=[...root.querySelectorAll('button,[role="button"]')].filter(visible);
  if (buttons.filter(b=>attachLabel.test(label(b))).length!==1 || buttons.filter(b=>dictateLabel.test(label(b))).length!==1) return null;
  return root;
}
function modernRoot(p) { return p?.closest('[class*="ComposerLayoutRoot-"]') || fieldRoot(p); }
function editorDisabled(p) { return !!(p.disabled || p.readOnly || p.closest('[aria-disabled="true"], [inert], fieldset[disabled]')); }
function controlsIn(p) { const root = fieldRoot(p) || p?.closest(scopeSelector); return root ? [...root.querySelectorAll('button,[role="button"]')].filter(visible) : []; }
function modernIdle(p) {
  if (michi50LandingRoute() && p?.matches('[data-composer-markdown][role="textbox"]')) {const root=michi50Root(p);return !!root && michi50Idle(p,root);}
  const buttons=controlsIn(p);
  if (fieldRoot(p)) return buttons.filter(b=>voiceLabel.test(label(b)) && !b.disabled && b.getAttribute('aria-disabled')!=='true').length===1 && !buttons.some(b=>sendLabel.test(label(b)) && !b.disabled && b.getAttribute('aria-disabled')!=='true');
  return !modernRoot(p) || buttons.some(b => voiceLabel.test(label(b)) || (sendLabel.test(label(b)) && (b.disabled || b.getAttribute('aria-disabled') === 'true')));
}
function hasAttachments(p) { return !!p && (draftPreviews(p).length>0 || imageScopes(p).some(root=>[...root.querySelectorAll('input[type="file"]')].some(e=>e.files?.length>0)) || imageScopes(p).some(root=>[...root.querySelectorAll('button,[role="button"]')].filter(visible).some(b => /^(remove|delete|cancel|quitar|eliminar|cancelar)\b.*(file|attachment|image|upload|archivo|adjunto|imagen|carga)/i.test(label(b))))); }
function sendButtons(p) {
  if (michi50LandingRoute() && p?.matches('[data-composer-markdown][role="textbox"]')) {
    const root=michi50Root(p);
    if (!root) return [];
    const send=[...root.querySelectorAll('button,[role="button"]')].filter(b=>visible(b)&&(b.getAttribute('data-testid')==='send-button'||sendLabel.test(label(b))));
    return send.length===1 && michi50Enabled(send[0]) ? send : [];
  }
  return controlsIn(p).filter(b => !b.disabled && b.getAttribute('aria-disabled') !== 'true' && (b.getAttribute('data-testid') === 'send-button' || sendLabel.test(label(b)))); }
const controlSelector = 'button[data-testid="send-button"], button[data-testid="stop-button"], button#composer-submit-button, button[data-testid="voice-mode-button"], button[data-testid="composer-speech-button"]';
function editable(p) {
  return visible(p) && (p.isContentEditable || p instanceof HTMLTextAreaElement);
}
function distinctEditors(elements) {
  const unique = [...new Set(elements)].filter(editable);
  // A nested editable element can represent the same editing surface.
  return unique.filter(p => !unique.some(q => q !== p && q.contains(p)));
}
function composerInfo() {
  if (michi50LandingRoute() && document.querySelector('[data-composer-markdown][role="textbox"]')) {
    const editors=distinctEditors([...document.querySelectorAll(editorSelector)]);
    if (editors.length!==1 || !michi50Root(editors[0])) return {p:null,reason:'Compositor inicial ambiguo o incompatible'};
    return {p:editors[0],reason:''};
  }
  const fields=distinctEditors([...document.querySelectorAll(fieldEditorSelector)]).filter(p=>p.closest('fieldset') && !p.closest('[class*="ComposerLayoutRoot-"]'));
  if (fields.length) {
    if (fields.length!==1 || distinctEditors([...document.querySelectorAll(editorSelector)]).length!==1) return {p:null,reason:'Compositor fieldset ambiguo; no se enviará'};
    return fieldRoot(fields[0]) ? {p:fields[0],reason:''} : {p:null,reason:'Compositor fieldset sin controles inequívocos'};
  }
  const exact = [...document.querySelectorAll(exactSelector)];
  const direct = distinctEditors(exact.flatMap(p => [p, ...p.querySelectorAll(editorSelector)]));
  if (direct.length === 1) return {p:direct[0], reason:''};
  if (direct.length > 1) return {p:null, reason:'Varios editores con identificador del compositor'};
  const modern = distinctEditors([...document.querySelectorAll(modernSelector)]).filter(p => modernRoot(p));
  if (modern.length === 1 && distinctEditors([...modernRoot(modern[0]).querySelectorAll(editorSelector)]).length === 1) return {p:modern[0],reason:''};
  if (modern.length) return {p:null,reason:'Compositor ProseMirror ambiguo; no se enviará'};
  // Only consider editing surfaces within the same recognized composer as a control.
  const controls = [...document.querySelectorAll(controlSelector)].filter(visible);
  const scopes = [...new Set(controls.flatMap(b => {
    const out = []; for (let e=b.parentElement;e;e=e.parentElement) if (e.matches(scopeSelector)) out.push(e); return out;
  }))];
  const candidates = distinctEditors(scopes.flatMap(s => [...s.querySelectorAll(editorSelector)]));
  if (candidates.length === 1) return {p:candidates[0],reason:''};
  if (candidates.length > 1) return {p:null,reason:'Varios editores visibles en el compositor; no se enviará'};
  const all = distinctEditors([...document.querySelectorAll(editorSelector)]);
  return {p:null,reason:`Editor no identificado (ID: ${exact.length}; controles: ${controls.length}; editables visibles: ${all.length})`};
}
function composer() { return composerInfo().p; }
const text = p => p instanceof HTMLTextAreaElement ? p.value : p.innerText;
function busy() { return [...document.querySelectorAll('[data-testid="stop-button"], button[aria-label], [role="button"][aria-label]')].some(b => visible(b) && (b.getAttribute('data-testid') === 'stop-button' || stopLabel.test(label(b)))); }
function focusedPage() { return document.visibilityState === 'visible' && document.hasFocus(); }
function focusedEditor(p) { return focusedPage() && document.activeElement === p; }
function readyState(target, requireFocus=true) {
  if (canonical() !== target) return {ok:false, reason:'La URL cambió'};
  if (requireFocus && !focusedPage()) return {ok:false, reason:'Vuelve al chat vinculado y deja Firefox en primer plano'};
  if (delivering) return {ok:false, reason:'Ya hay una entrega en curso'};
  const info = composerInfo();
  const p = info.p;
  if (!p) return {ok:false, reason:info.reason};
  if (busy()) return {ok:false, reason:'Botón Detener visible: respuesta en curso'};
  if (editorDisabled(p)) return {ok:false, reason:'Editor deshabilitado'};
  if (norm(text(p) || '')) return {ok:false, reason:'El editor contiene un borrador'};
  if (hasAttachments(p)) return {ok:false,reason:'El editor contiene adjuntos'};
  if (!modernIdle(p)) return {ok:false,reason:'ProseMirror encontrado; no se confirmó que el chat esté libre'};
  return {ok:true};
}
// The delivery owns the lock while inserting; readiness must not reject its own lock.
function ready(target) {
  const p = composer();
  return canonical() === target && focusedPage() && !!p && !busy() && !editorDisabled(p) && !norm(text(p) || '') && !hasAttachments(p) && modernIdle(p);
}
// The unique marker survives Markdown rendering and collapsed long messages.
// Match only a user turn, never an assistant reply or the composer.
function markerPrefix(value, marker) {
  const actual = norm(value || '');
  return actual === marker || actual.startsWith(marker + ' ');
}
// .57: use the same semantic user identity as live assistant observation.
// Never count assistant echoes; an ambiguous matching identity blocks a send.
// No new text equivalences: complete normalized text remains mandatory.
function michi57SemanticReceiptCount(message,marker,exact=false) {
  const roots=[...document.querySelectorAll(transcriptSelector)];
  if(!roots.length) return null;
  if(roots.length!==1 || !visible(roots[0])) return 2;
  const root=roots[0], want=norm(message);
  const prefix=e=>[e.innerText,e.textContent].some(v=>markerPrefix(v,marker));
  const full=e=>[e.innerText,e.textContent].some(v=>norm(v||'')===want) || michi59RenderedText(e,want) || michi61TrailingControl(e,want);
  const users=[...root.querySelectorAll(semanticUserSelector)];
  const matched=new Set(); let complete=0;
  for(const user of users) {
    if(!prefix(user) && !full(user)) continue;
    const turn=user.closest(semanticTurnSelector);
    const state=user.closest('[data-talvt-turn-state]');
    const key=turn?.getAttribute('data-turn-key');
    if(!turn || !state || !root.contains(turn) || !turn.contains(state) ||
       turn.parentElement.closest(semanticTurnSelector) || !idRE.test(key||'') ||
       user.getAttribute('data-chatgpt-search-message-ids')!==key ||
       turn.querySelectorAll(semanticUserSelector).length!==1 ||
       user.querySelector(semanticAssistantSelector+', [data-response-body]') ||
       user.closest(semanticAssistantSelector+', [data-response-body]') ||
       !visible(user) || matched.has(key)) return 2;
    matched.add(key);
    if(full(user)) complete++;
  }
  // A duplicate marker, including a partial duplicate, cannot certify receipt.
  if(matched.size>1) return matched.size;
  return exact?complete:matched.size;
}
// .59: recover only an exact full text from the identified semantic user unit.
// Preserve all text, except a native button whose complete text and label are
// a known expand/collapse control. No prefix-only or fuzzy receipt.
function michi59RenderedText(user,want) {
  if (!user?.childNodes?.length) return false;
  const expansion=/^(show more|show less|read more|read less|mostrar m[aá]s|mostrar menos|ver m[aá]s|ver menos|leer m[aá]s|leer menos)$/i;
  const block=new Set(['DIV','P','LI','UL','OL','PRE','BLOCKQUOTE','SECTION','ARTICLE','H1','H2','H3','H4','H5','H6']);
  let count=0, invalid=false; const plain=[], spaced=[];
  function visit(n,depth) {
    if (++count>20000 || depth>100) {invalid=true;return;}
    if(n.nodeType===3) {const v=n.nodeValue||'';plain.push(v);spaced.push(v);return;}
    if(n.nodeType!==1) {if(n.nodeType!==8) invalid=true;return;}
    const tag=n.tagName;
    if(tag==='BUTTON') {
      const body=norm(n.textContent||''), label=norm(n.getAttribute('aria-label')||'');
      if (expansion.test(body) && (!label || expansion.test(label)) && !n.querySelector('input,textarea,[contenteditable="true"],a')) return;
      invalid=true;return;
    }
    if(['INPUT','TEXTAREA','SELECT','IFRAME','SCRIPT','STYLE','IMG','VIDEO','AUDIO','OBJECT','EMBED','SVG','MATH'].includes(tag) || n.getAttribute('contenteditable')==='true') {invalid=true;return;}
    if(tag==='BR') {plain.push('\n');spaced.push('\n');return;}
    if(block.has(tag)) spaced.push('\n');
    for(const c of n.childNodes) {if(invalid) break;visit(c,depth+1);}
    if(block.has(tag)) spaced.push('\n');
  }
  for(const c of user.childNodes) {if(invalid) break;visit(c,0);}
  return !invalid && [plain,spaced].some(parts=>norm(parts.join(''))===want);
}
function matchingUserCount(message, marker, exact=false) {
  const semantic=michi57SemanticReceiptCount(message,marker,exact);
  if(semantic!==null) return semantic;
  const want = norm(message);
  const matchesText = value => norm(value || '') === want || (!exact && markerPrefix(value, marker));
  const explicit = [...document.querySelectorAll('[data-message-author-role="user"]')].filter(e => matchesText(e.textContent) || matchesText(e.innerText));
  if (explicit.length) return explicit.length;
  const editSelector = 'button[aria-label="Edit message"],button[aria-label="Editar mensaje"]';
  const matches = new Set();
  for (const edit of document.querySelectorAll(editSelector)) {
    // Modern paired turns: identify the unique user branch, excluding the response renderer.
    const stack=edit.closest('[class*="stack-"]');
    if (stack && stack.querySelectorAll(editSelector).length===1) {
      let branch=edit;
      while(branch.parentElement && branch.parentElement!==stack) branch=branch.parentElement;
      if (branch.parentElement===stack && !branch.querySelector('[class*="DilResponseRoot-"], [data-message-author-role="assistant"]') && (matchesText(branch.textContent)||matchesText(branch.innerText))) {matches.add(edit);continue;}
    }
    for (let e=edit.parentElement, i=0; e && i<12; e=e.parentElement,i++) {
      if (e.querySelectorAll(editSelector).length !== 1 || e.querySelector(modernSelector) || e.matches(scopeSelector) || e.querySelector(assistantActions) || e.querySelector('[class*="DilResponseRoot-"], [data-message-author-role="assistant"]')) break;
      if ([...e.querySelectorAll('div,p,article,section,span')].some(n => !n.contains(edit) && visible(n) && !n.closest('[data-message-author-role="assistant"], [class*="DilResponseRoot-"]') && (matchesText(n.innerText || '')||matchesText(n.textContent || '')))) { matches.add(edit); break; }
    }
  }
  return matches.size;
}
function reconcile(m) {
  if (canonical()!==m.target || !focusedPage() || delivering || !Array.isArray(m.review)) return {ids:[],imageIds:[]};
  const jobs=m.review.slice(0,12).filter(j=>j && typeof j.id==='string' && /^[A-Za-z0-9_-]{1,180}$/.test(j.id) && typeof j.message==='string');
  return {ids:jobs.filter(j=>j.image!==true && (!j.id.startsWith('eyes-') || /^eyes-stop-[a-f0-9]{32}$/.test(j.id)) && michi54ReceivedText('KITLOCAL-ID: '+j.id+'\n\n'+j.message,'KITLOCAL-ID: '+j.id)).map(j=>j.id),imageIds:jobs.filter(j=>j.image===true && /^eyes-[a-f0-9]{32}$/.test(j.id) && imageReceipt('KITLOCAL-ID: '+j.id+'\n\n'+j.message,j.id+'.jpg')).map(j=>j.id)};
}
let delivering = false;
// .42: wait for a stable, unique send control without relaxing any guard.
// The caller owns the delivery lock. Never paste again, refocus, or click here.
function michi42_sendGuard(m,p,marker) {
  if (canonical()!==m.target || !focusedEditor(p) || p!==composer() || busy() || editorDisabled(p) || hasAttachments(p)) return 'context';
  if (norm(text(p)||'')!==norm(m.message)) return 'draft';
  if (matchingUserCount(m.message,marker)!==0) return 'marker';
  return '';
}
async function michi42_waitSend(m,p,marker) {
  let last=null;
  for (let i=0;i<50;i++) {
    const reason=michi42_sendGuard(m,p,marker);
    if (reason) return {reason};
    const buttons=sendButtons(p);
    const candidate=buttons.length===1?buttons[0]:null;
    if (candidate && candidate===last) return {button:candidate};
    last=candidate;
    if (i<49) await sleep(120);
  }
  return {reason:'control'};
}
// .54: a prefix is not a receipt. Require unique complete normalized text.
// Preserve uncertainty for partial rendering, duplicated IDs, or ambiguous DOM.
function michi54ReceivedText(message, marker) {
  if(matchingUserCount(message,marker)!==1) return false;
  if(matchingUserCount(message,marker,true)===1) return true;
  const wire=michi73ReadWire(message,marker);
  return wire!==message && matchingUserCount(wire,marker,true)===1;
}
// .73: literal transport for new read deliveries only. The persisted payload
// is unchanged; the two accepted representations differ only by our fence.
function michi73ReadWire(message,marker) {
  if(!/^KITLOCAL-ID: read-[a-f0-9]{32}(?:-p[0-9]{4})?$/.test(marker) || typeof message!=='string' || !message.startsWith(marker+'\n\n')) return message;
  const body=message.slice(marker.length+2), id=marker.slice('KITLOCAL-ID: '.length);
  const part=/-p[0-9]{4}$/.test(id);
  if(part) {
    if(!body.startsWith('KIT LOCAL · Entrega '+id.slice(0,-6)+' · Parte ') || !body.includes('\n<<<PARTE>>>\n') || !body.endsWith('\n<<<FIN-PARTE>>>')) return message;
  } else if(!body.startsWith('<<<KIT-READ-RESULT>>>\n') || !body.trimEnd().endsWith('\n<<<END-KIT-READ-RESULT>>>')) return message;
  // .74: the real chat confirmed backtick fences but not tilde fences.
  // Keep all original characters and choose a strictly longer backtick run.
  let longest=2;
  for(const run of body.matchAll(/`+/g)) longest=Math.max(longest,run[0].length);
  const fence='`'.repeat(longest+1);
  return marker+'\n\n'+fence+'\n'+body+(body.endsWith('\n')?'':'\n')+fence;
}
// .58: bounded receipt diagnostics only; never grant receipt or permission.
// .64: bounded comparison metadata for operation-status and read receipts only.
function michi60Difference(want,actual) {
  let p=0,q=0;
  while(p<Math.min(want.length,actual.length)&&want[p]===actual[p]) p++;
  while(q<Math.min(want.length,actual.length)-p&&want[want.length-1-q]===actual[actual.length-1-q]) q++;
  const kind=c=>c===undefined?'e':/\s/u.test(c)?'s':/[\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]/u.test(c)?'z':/[A-Za-z0-9]/.test(c)?'a':/[\x21-\x7e]/.test(c)?'p':'u';
  return [actual.length,p,q,kind(want[p])+kind(actual[p])].join(':');
}
// .61: accept only an exact payload after removing one independently identified
// trailing UI expansion control. Never strip arbitrary suffix text.
function michi61ExpansionLabel(s) {
  const v=norm(s||'').toLowerCase();
  if (/^(show more|show less|read more|read less|see more|see less|view more|view less|mostrar m[aá]s|mostrar menos|ver m[aá]s|ver menos|leer m[aá]s|leer menos)$/.test(v)) return v;
  return '';
}
function michi61TrailingControl(user,want,checkVisible=visible) {
  if (!user?.querySelectorAll || !user?.cloneNode) return false;
  const actual=norm(user.textContent||'');
  if (!actual.startsWith(want) || actual===want) return false;
  const label=michi61ExpansionLabel(actual.slice(want.length));
  if (!label) return false;
  const selector='button,[role="button"]';
  const controls=[...user.querySelectorAll(selector)];
  if (controls.length>100) return false;
  const matching=controls.filter(n=>checkVisible(n) && michi61ExpansionLabel(n.textContent)===label &&
    (!n.getAttribute('aria-label') || michi61ExpansionLabel(n.getAttribute('aria-label'))===label) &&
    !n.querySelector('input,textarea,select,a,[contenteditable="true"],button,[role="button"]'));
  if(matching.length!==1) return false;
  // No nonempty text may follow the control anywhere within the user unit.
  for(let n=matching[0];n!==user;n=n.parentNode) {
    if(!n || !n.parentNode) return false;
    for(let p=n.nextSibling;p;p=p.nextSibling) if(norm(p.textContent||'')) return false;
  }
  const clone=user.cloneNode(true), copies=[...clone.querySelectorAll(selector)];
  if(copies.length!==controls.length) return false;
  const copy=copies[controls.indexOf(matching[0])];
  if(!copy || michi61ExpansionLabel(copy.textContent)!==label) return false;
  copy.remove();
  return norm(clone.textContent||'')===want;
}
function michi61TailMetadata(user,want) {
  if(!user?.querySelectorAll) return '';
  const actual=norm(user.textContent||'');
  if(!actual.startsWith(want) || actual===want) return '';
  const label=michi61ExpansionLabel(actual.slice(want.length));
  if(!label) return ' c=unknown';
  const controls=[...user.querySelectorAll('button,[role="button"]')];
  const found=controls.filter(n=>michi61ExpansionLabel(n.textContent)===label);
  return ' c='+(!found.length?'label-only':found.length>1?'ambiguous':found[0].tagName==='BUTTON'?'native':'role');
}
function michi60ReceiptDetail(message,marker) {
  // Never inspect unrelated jobs, never transmit any text or character value.
  if(!/^KITLOCAL-ID: (?:op-status-[a-f0-9]{32}|read-[a-f0-9]{32}(?:-p[0-9]{4})?)$/.test(marker)) return '';
  try {
    const roots=[...document.querySelectorAll(transcriptSelector)];
    if(roots.length!==1 || !visible(roots[0])) return '';
    const users=[...roots[0].querySelectorAll(semanticUserSelector)].filter(u=>visible(u)&&[u.innerText,u.textContent].some(v=>markerPrefix(v,marker)));
    if(users.length!==1) return '';
    const want=norm(message), u=users[0];
    const a=norm(u.innerText||''), b=norm(u.textContent||'');
    if(Math.max(want.length,a.length,b.length)>99999) return '';
    return ' w='+want.length+' i='+michi60Difference(want,a)+' t='+michi60Difference(want,b)+michi61TailMetadata(u,want);
  } catch (_) {return '';}
}
function michi58ReceiptDiagnostic(message,marker) {
  try {
    const roots=[...document.querySelectorAll(transcriptSelector)];
    const mode=roots.length===0?'legacy':roots.length===1?'semantic':'ambiguous';
    const bucket=n=>n===0?'0':n===1?'1':'many';
    const prefix=bucket(matchingUserCount(message,marker));
    const exact=bucket(matchingUserCount(message,marker,true));
    const p=composer();
    const editor=!p?'missing':norm(text(p)||'')?'occupied':'empty';
    return 'RECEIPT58 mode='+mode+' prefix='+prefix+' exact='+exact+' editor='+editor+(mode==='semantic'&&prefix==='1'&&exact==='0'&&/^KITLOCAL-ID: (?:op-status-[a-f0-9]{32}|read-[a-f0-9]{32}(?:-p[0-9]{4})?)$/.test(marker)?michi60ReceiptDetail(message,marker):'');
  } catch (_) {return 'RECEIPT58 diagnostic-error';}
}
async function deliver(m) {
  if (delivering || !ready(m.target) || typeof m.message !== 'string' || !m.message || m.message.length > 30000) return {state:'blocked',note:'Editor no disponible, ocupado o mensaje demasiado largo'};
  if (typeof m.id !== 'string' || !/^[A-Za-z0-9_-]{1,180}$/.test(m.id)) return {state:'blocked',note:'ID de entrega inválido; no se envió'};
  const marker = 'KITLOCAL-ID: ' + m.id;
  // Do not alter the persistent payload or the read/commit delimiters inside it.
  m = {...m, message: marker + '\n\n' + m.message};
  const wire=michi73ReadWire(m.message,marker);
  if(wire.length>30000) return {state:'blocked',note:'Lectura literal supera el límite; no se envió'};
  const outgoing={...m,message:wire};
  delivering = true;
  let clicked=false;
  try {
    const p = composer();
    const previous = matchingUserCount(m.message, marker);
    if (previous===1 && michi54ReceivedText(m.message,marker)) return {state:'submitted',note:'Mensaje e ID ya visibles en mensaje de usuario; no se repitió'};
    if (previous>0) return {state:'uncertain',note:'ID ya presente sin confirmación inequívoca del texto; no se repitió'};
    // Firefox needs a genuinely focused document. Never raise a different window,
    // overwrite a draft, or synthesize a trusted user gesture.
    p.focus({preventScroll:true});
    await sleep(120);
    if (!ready(m.target) || p !== composer() || !focusedEditor(p)) return {state:'blocked',note:'El editor no obtuvo el foco real; no se insertó texto'};
    if (p instanceof HTMLTextAreaElement) {
      p.setSelectionRange(0,0);
    } else {
      const selection = document.getSelection();
      if (!selection) return {state:'blocked',note:'No hay selección disponible'};
      const range = document.createRange();
      range.selectNodeContents(p);
      range.collapse(true);
      selection.removeAllRanges();
      selection.addRange(range);
    }
    if (!ready(m.target) || p !== composer() || !focusedEditor(p)) return {state:'blocked',note:'Cambió el foco antes de insertar; no se insertó texto'};
    const method = 'insertText';
    const inserted = document.execCommand('insertText',false,wire);
    // The return value of execCommand is not proof of insertion. Inspect the actual text.
    for (let i=0;i<15;i++) {
      if (canonical() !== m.target || !focusedEditor(p) || busy() || p !== composer() || hasAttachments(p)) return {state:'uncertain',note:'Cambió el editor durante la inserción; no se enviará'};
      const actual = norm(text(p) || '');
      if (actual === norm(wire)) break;
      if (actual) return {state:'uncertain',note:'Texto distinto tras '+method+'; revisa el borrador'};
      await sleep(100);
    }
    if (norm(text(p) || '') !== norm(wire)) return {state:'uncertain',note:'insertText retornó '+inserted+' sin insertar el texto; no se pulsó Enviar'};
    const result=await michi42_waitSend(outgoing,p,marker);
    const button=result.button;
    const reason=result.reason || michi42_sendGuard(outgoing,p,marker);
    const controls=reason?[]:sendButtons(p);
    if (reason || !button || controls.length!==1 || controls[0]!==button) return {state:'uncertain',note:'PRECLICK '+(reason||'control')+': no se pulsó Enviar; comprobar borrador y cola'};
    clicked=true; // Set before click: exceptions after this point are ambiguous.
    button.click();
    for (let i=0;i<160;i++) {
      await sleep(250);
      if (canonical() !== m.target) return {state:'uncertain',note:'Cambió el chat después del clic'};
      if (michi54ReceivedText(m.message,marker) && (!composer() || !norm(text(composer()) || ''))) return {state:'submitted',note:'Nuevo mensaje de usuario único con ID y texto completo verificados'};
    }
    return {state:'uncertain',note:michi58ReceiptDiagnostic(m.message,marker)+'; no repetir'};
  } catch (_) { return {state:'uncertain',note:clicked?'POSTCLICK error: envío no confirmado; no repetir automáticamente':'PRECLICK error: no se pulsó Enviar; comprobar borrador y cola'}; }
  finally { delivering = false; }
}

// Autocopy is deliberately restricted to a new, complete assistant turn.
const autoTests = new Set(["<<<KIT-DIAG-WATCHDOG>>>", "<<<KIT-DIAG-PORTAL>>>", "<<<KIT-DOWNLOAD-CYCLE-START>>>", "<<<KIT-DOWNLOAD-CYCLE-STOP>>>", "<<<KIT-DIAG-RELOAD>>>", "<<<KIT-TEST>>>", "<<<KIT-AUTOCOPY-TEST>>>", "<<<KIT-AUTOCOPY-TEST-2>>>", "<<<KIT-AUTOCOPY-TEST-3>>>", "<<<KIT-SESSION>>>", "<<<KIT-SESSION-SIMULATION>>>", "<<<KIT-SESSION-SIMULATION-2>>>", "<<<KIT-SEND-TEST>>>", "<<<KIT-ROUNDTRIP-TEST>>>", "<<<KIT-DELIVERY-STATUS>>>", "<<<KIT-COPY-RESULT>>>", "<<<KIT-RESUME-PENDING>>>", "<<<KIT-HISTORY>>>", "<<<KIT-SOUND-TEST>>>", "<<<KIT-SOUND-SETTINGS>>>", "<<<KIT-EYES-CAPTURE>>>", "<<<KIT-EYES-CAPTURE-TEST>>>", "<<<KIT-DIAGNOSTIC-CAPTURE>>>", "<<<KIT-CHECK-AGENT>>>", "<<<KIT-EYES-AUTONOMOUS>>>", "<<<KIT-EYES-AUTONOMOUS-TEST>>>", "<<<KIT-EYES-AUTONOMOUS-STOP>>>", "<<<KIT-SESSION-END>>>", "<<<KIT-OP-STATUS>>>", "<<<KIT-DIAG-MERGE>>>", "<<<KIT-DIAG-FLOW>>>", "<<<KIT-DIAG-DOWNLOAD>>>", "<<<KIT-DIAG-UPDATE>>>", "<<<KIT-DIAG-FOCUS>>>", "<<<KIT-DIAG-LOCAL>>>", "<<<KIT-DIAG-TEST>>>"]);
const dispatchReadyRE = /<<<KIT-DISPATCH-READY K-E[0-9]{3,8} eyes-[a-f0-9]{32}>>>/;
const userActions = '[data-message-author-role="user"],button[aria-label="Edit message"],button[aria-label="Editar mensaje"]';
const assistantActions = 'button[aria-label="Read aloud"],button[aria-label="Leer en voz alta"]';
const before = (a,b) => !!(a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING);
function codeText(e) {
  const raw=(e.textContent || '').replace(/\r\n/g,'\n').replace(/^(?:[ \t]*\n)+|(?:\n[ \t]*)+$/g,'').replace(/^[ \t]+(?=<<<)/,'');
  return autoTests.has(raw.trim()) ? raw.trim() : raw;
}
function allCodes() {
  // The current Firefox UI renders code in DIV containers, not always PRE.
  return [...document.querySelectorAll('pre code, [class*="CodeBlock-"] code[class*="CodeContent-"], [data-code-block="true"] [data-code-block-source="true"] code')].filter(visible);
}
// Experimental attachment download: only the live semantic assistant response.
const downloadRE=/^<<<KIT-DOWNLOAD (kit-local-pre2\.36\.79-generar\.py|michi-download-test-[a-f0-9]{8}\.txt) ([a-f0-9]{64})>>>$/;
function attachmentDownloadControl(body,name) {
  if (!body) return null;
  const leaves=[...body.querySelectorAll('span,div,p')].filter(e=>visible(e)&&e.children.length===0&&(e.textContent||'').trim()===name&&!e.closest('pre,code,[data-code-block="true"]'));
  const found=new Set();
  for (const leaf of leaves) {
    for(let e=leaf.parentElement,i=0;e&&e!==body&&i<5;e=e.parentElement,i++) {
      if (e.querySelector('pre,code,[data-code-block="true"]')) break;
      const buttons=[...e.querySelectorAll('button,a[download],[role="button"]')].filter(b=>visible(b)&&!b.disabled&&b.getAttribute('aria-disabled')!=='true'&&/^(?:download|descargar)(?: (?:file|archivo))?$/i.test((b.getAttribute('aria-label')||b.getAttribute('title')||'').trim()));
      if (buttons.length===1) {found.add(buttons[0]);break;}
      if (buttons.length>1) return null;
    }
  }
  return found.size===1?[...found][0]:null;
}
function downloadClick(m) {
  const s=semanticSnapshot(), match=downloadRE.exec(m.payload||'');
  if (!match||!s?.valid||!s.complete||s.responseId!==m.responseId||!readyState(m.target).ok||!focusedPage()||busy()||delivering||canonical()!==m.target) return {ok:false};
  if (s.codes.map(codeText).filter(isAutoBlock).join('\u0000')!==m.payload) return {ok:false};
  const button=attachmentDownloadControl(s.body,match[1]);
  if (!button||!button.isConnected) return {ok:false};
  button.click(); return {ok:true}; // click requested, never proof of a saved file
}

function michi21Assessment(codes, bodyText='') {
  const raw=codes;
  const reserved=x=>/^<<<(?:KIT-|COMMIT(?:\s|$)|BASE(?:\s|$)|ARCHIVO(?:\s|$)|MOVER(?:\s|$)|EDIT(?:\s|$)|INSERTAR(?:\s|$)|ANCLA(?:\s|$)|CONTENIDO(?:\s|$))/.test(x);
  const bareStatus=x=>x.trim()==='KIT-CONTINUITY-STATUS';
  const suspicious=raw.filter(x=>reserved(x.trim()) || bareStatus(x));
  const valid=raw.filter(isAutoBlock);
  if(valid.length>1 || (valid.length===1 && suspicious.some(x=>!isAutoBlock(x)))) return 'AMBIGUOUS_BLOCK';
  if(valid.length===1) return null;
  if ((raw.length===1 && bareStatus(raw[0])) || (raw.length===0 && bareStatus(String(bodyText)))) return 'MISSING_DELIMITERS';
  const marker=suspicious.find(x=>reserved(x.trim())) || (String(bodyText).split('\n').find(x=>reserved(x.trim()))||'').trim();
  if(!marker) return null;
  if(marker.trimStart().startsWith('<<<COMMIT')) {
    if(!/^<<<BASE [a-f0-9]{40}$/m.test(marker)) return 'INVALID_BASE';
    if(!/^>>>FIN\s*$/m.test(marker)) return 'MISSING_FIN';
    return 'BLOCK_FRAGMENTED';
  }
  if(marker.startsWith('<<<KIT-READ')) return 'INVALID_PARAMETERS';
  return 'INVALID_COMMAND';
}
function michi21Alert(a,m,s,code) {
  if(!code) return null;
  const signature=s.responseId+'\u0000validator\u0000'+code;
  if(a.submission && a.submission.signature!==signature) {a.armed=false;return {status:'!',note:'Validator: solicitud previa ambigua; no se ejecuta'};}
  if(a.candidate!==signature) {a.candidate=signature;a.at=Date.now();return {waiting:true,status:'...',note:'Validator: verificando anomalía'};}
  if(Date.now()-a.at<2200) return {waiting:true};
  if(m.probeOnly||!focusedPage()) return {needsFocus:true,status:'...',note:'Validator: anomalía pendiente de comunicar'};
  const again=semanticSnapshot();
  if(!m.nativeQueue||!again?.valid||!again.complete||again.key!==s.key||again.responseId!==s.responseId||!again.body||!readyState(m.target).ok||michi21Assessment(again.codes.map(codeText),again.body.innerText)!==code) return {};
  if(!a.submission) a.submission={signature,id:'op-'+crypto.randomUUID()};
  return {validatorError:{id:a.submission.id,responseId:s.responseId,code},waiting:true};
}

function isAutoBlock(s) {
  if (/^<<<KIT-CONTINUITY-OPEN [a-f0-9]{32} [a-f0-9]{32}>>>$/.test(s)) return true;
  if (/^<<<KIT-CONTINUITY-PREPARE [a-f0-9]{32} [a-f0-9]{64} (preventive|context-reported|composer-probe)>>>$/.test(s)) return true;
  if (s==='<<<KIT-CONTINUITY-WATCH>>>') return true;
  if (/^<<<KIT-CONTINUITY-CHECKPOINT \{[^\r\n]{1,8192}\}>>>$/.test(s) || /^<<<KIT-CONTINUITY-RESTORE [a-f0-9]{32} [a-f0-9]{64}>>>$/.test(s)) return true;
  if (s==='<<<KIT-CONTINUITY-START>>>' || s==='<<<KIT-CONTINUITY-STATUS>>>' || /^<<<KIT-CONTINUITY-END [a-f0-9]{32} [a-f0-9]{40}>>>$/.test(s)) return true;
  if (/^<<<KIT-PR-RECOVERY-RECONCILE ([a-f0-9]{32})>>>$/.test(s)) return true;
  if (s==='<<<KIT-PR-RECOVERY-STATUS>>>' || /^<<<KIT-PR-RECOVER ([1-9][0-9]{0,8}) ([a-f0-9]{40}) ([a-f0-9]{40}) ([a-f0-9]{64}) ([a-f0-9]{32})>>>$/.test(s)) return true;
  if (/^<<<KIT-EXEC-DIAG (?:unit:kit-local|unit:pipewire|unit:pipewire-pulse|unit:wireplumber|unit:xdg-desktop-portal|unit:xdg-desktop-portal-kde|unit:plasma-kwin_wayland|pkg:firefox|pkg:kwin|pkg:plasma-workspace|pkg:pipewire|pkg:pipewire-pulse|pkg:wireplumber|pkg:xdg-desktop-portal|pkg:xdg-desktop-portal-kde|pkg:gst-plugin-pipewire|pkg:python|pkg:python-dbus|pkg:python-gobject|pkg:gstreamer|pkg:bubblewrap|pkg:systemd|pkg:git|pkg:github-cli|pkg:nodejs|pkg:konsole|disk:kit)(?:,(?:unit:kit-local|unit:pipewire|unit:pipewire-pulse|unit:wireplumber|unit:xdg-desktop-portal|unit:xdg-desktop-portal-kde|unit:plasma-kwin_wayland|pkg:firefox|pkg:kwin|pkg:plasma-workspace|pkg:pipewire|pkg:pipewire-pulse|pkg:wireplumber|pkg:xdg-desktop-portal|pkg:xdg-desktop-portal-kde|pkg:gst-plugin-pipewire|pkg:python|pkg:python-dbus|pkg:python-gobject|pkg:gstreamer|pkg:bubblewrap|pkg:systemd|pkg:git|pkg:github-cli|pkg:nodejs|pkg:konsole|disk:kit)){0,3}>>>$/.test(s)) return true;
  if (/^<<<KIT-AUDIO-START (pipewire|pipewire-pulse|wireplumber) [a-f0-9]{32}>>>$/.test(s)) return true;
  if (/^<<<KIT-LOCAL-FIX-MODE (native-host|manifest|content|background) [a-f0-9]{32}>>>$/.test(s)) return true;
  if (/^<<<KIT-EXEC-LAB [a-f0-9]{40} [a-f0-9]{32} [A-Za-z0-9_-]{2,4096}>>>$/.test(s)) return true;
  if (s==='<<<KIT-REVISION-STATUS>>>' || /^<<<KIT-REVISION-PREPARE [1-9][0-9]{0,8} [a-f0-9]{40} [a-f0-9]{40} [a-f0-9]{64} [a-f0-9]{64}>>>$/.test(s) || /^<<<KIT-REVISION-RECONCILE [a-f0-9]{64}>>>$/.test(s)) return true;
  if (s==='<<<KIT-EXEC-STATUS>>>' || /^<<<KIT-EXEC-PLAN PR-RECOVER [a-f0-9]{40}>>>$/.test(s) || /^<<<KIT-EXEC-APPLY [a-f0-9]{64}>>>$/.test(s)) return true;
  if (/^<<<KIT-RECOVER-DOWNLOAD op-[a-f0-9-]{36} [a-f0-9]{64}>>>$/.test(s)) return true;
  if (/^<<<KIT-MERGE [1-9][0-9]{0,8} [a-f0-9]{40} [a-f0-9]{40} [a-f0-9]{64}>>>$/.test(s)) return true;
  if (/^<<<KIT-AGENT-PR-REVIEW [1-9][0-9]{0,8} [a-f0-9]{40} [a-f0-9]{40}>>>$/.test(s)) return true;
  if (/^<<<KIT-AGENT-PR-MERGE [1-9][0-9]{0,8} [a-f0-9]{40} [a-f0-9]{40} [a-f0-9]{64}>>>$/.test(s)) return true;
  if (/^<<<KIT-RECOVER-FLOW (?:update-[a-f0-9]{64}|build-op-[a-f0-9-]{36}) [a-f0-9]{32}>>>$/.test(s)) return true;
  if (/^<<<KIT-WATCHDOG-START (desarrollo|desarrollo-continuo|trabajo) (30|60)>>>$/.test(s) || s==='<<<KIT-WATCHDOG-STOP>>>') return true;
  if (s==='<<<KIT-DOWNLOAD-ARM>>>') return true;
  if (/^<<<KIT-DELIVERY-RESOLVE queue-report-[a-f0-9]{32} [A-Za-z0-9_-]{1,180} (submitted|cancelled|retry)>>>$/.test(s)) return true;
  if (downloadRE.test(s)) return true;
  if (/^<<<KIT-UPDATE 0\.3\.0-pre2\.36\.[1-9][0-9]{0,3} [a-f0-9]{40} [a-f0-9]{64}>>>$/.test(s)) return true;
  if (autoTests.has(s) || dispatchReadyRE.test(s) && s.match(dispatchReadyRE)[0]===s) return true;
  if (s.length > 2000000 || s.includes('\u0000')) return false;
  const lines=s.split('\n');
  if (lines[0]==='<<<KIT-READ>>>') {
    if (new TextEncoder().encode(s).length>16384 || lines.length<3 || lines.length>22 || lines.at(-1)!=='<<<END-KIT-READ>>>') return false;
    const paths=lines.slice(1,-1);
    return new Set(paths).size===paths.length && paths.every(p=>/^docs\/(?:[A-Za-z0-9_.-]+\/)*[A-Za-z0-9_.-]+\.md(?:#L[1-9][0-9]*-L[1-9][0-9]*)?$/.test(p) && !p.split('#')[0].split('/').some(x=>x==='.' || x==='..' || x==='.git'));
  }
  if (!/^<<<COMMIT kit: \S.*$/.test(lines[0]) || !/^<<<BASE [0-9a-f]{40}$/.test(lines[1] || '')) return false;
  const validDocPath=p=>/^docs\/(?:[A-Za-z0-9_.-]+\/)*[A-Za-z0-9_.-]+\.md$/.test(p) && !p.split('/').some(x=>x==='.' || x==='..' || x==='.git');
  let mode='none', count=0, inserts=0, anchorLines=0, anchorNonEmpty=false, contentNonEmpty=false;
  let editHeader=true;
  const targets=new Set(), editTargets=new Set(), editKeys=new Set(), moved=new Set(), movedDestinations=new Set(), insertTargets=new Set();
  for (const line of lines.slice(2)) {
    if(editHeader && /^<<<EDIT (docs\/[A-Za-z0-9_./-]+\.md) [0-9]{1,6} [0-9]{1,6} [a-f0-9]{64} [a-f0-9]{64}>>>$/.test(line)) {
      const m=/^<<<EDIT (docs\/[A-Za-z0-9_./-]+\.md) /.exec(line);
      if (!m || !validDocPath(m[1]) || editKeys.has(line)) return false;
      editKeys.add(line); editTargets.add(m[1]);
      continue;
    }
    editHeader=false;
    if (mode==='file') {
      if (line.trimEnd()==='>>>FIN') { mode='none'; count++; }
      else if (/^<<<(?:COMMIT|BASE|ARCHIVO|MOVER|INSERTAR) /.test(line)) return false;
    } else if (mode==='insert_wait_anchor') {
      if (line!=='<<<ANCLA') return false;
      mode='insert_anchor'; anchorLines=0; anchorNonEmpty=false;
    } else if (mode==='insert_anchor') {
      if (line.trimEnd()==='>>>FIN-ANCLA') {
        if (anchorLines<1 || anchorLines>50 || !anchorNonEmpty) return false;
        mode='insert_wait_content';
      } else if (/^<<<(?:COMMIT|BASE|ARCHIVO|MOVER|EDIT|INSERTAR) /.test(line) || line==='<<<ANCLA' || line==='<<<CONTENIDO' || line.trimEnd()==='>>>FIN') return false;
      else { anchorLines++; if (line.trim()) anchorNonEmpty=true; }
    } else if (mode==='insert_wait_content') {
      if (line!=='<<<CONTENIDO') return false;
      mode='insert_content'; contentNonEmpty=false;
    } else if (mode==='insert_content') {
      if (line.trimEnd()==='>>>FIN') {
        if (!contentNonEmpty) return false;
        mode='none'; count++; inserts++;
        if (inserts>20) return false;
      } else if (/^<<<(?:COMMIT|BASE|ARCHIVO|MOVER|EDIT|INSERTAR) /.test(line) || line==='<<<ANCLA' || line==='<<<CONTENIDO' || line.trimEnd()==='>>>FIN-ANCLA') return false;
      else if (line.trim()) contentNonEmpty=true;
    } else if (/^<<<ARCHIVO (docs\/[A-Za-z0-9_./-]+\.md)$/.test(line)) {
      const m=/^<<<ARCHIVO (docs\/[A-Za-z0-9_./-]+\.md)$/.exec(line);
      if (!m || !validDocPath(m[1]) || targets.has(m[1]) || (moved.has(m[1]) && !movedDestinations.has(m[1]))) return false;
      targets.add(m[1]);
      mode='file';
    } else if (/^<<<INSERTAR (docs\/[A-Za-z0-9_./-]+\.md) [a-f0-9]{64} (?:ANTES|DESPUES)$/.test(line)) {
      const m=/^<<<INSERTAR (docs\/[A-Za-z0-9_./-]+\.md) /.exec(line);
      if (!m || !validDocPath(m[1]) || targets.has(m[1]) || moved.has(m[1])) return false;
      targets.add(m[1]); insertTargets.add(m[1]);
      mode='insert_wait_anchor';
    } else if (/^<<<MOVER docs\/comunicaciones\/privado\/encargos\/activos\/[^/\s]+\.md docs\/comunicaciones\/privado\/encargos\/terminados\/\d{4}-(?:0[1-9]|1[0-2])\/[^/\s]+\.md$/.test(line)) {
      const [,src,dst]=line.split(' ');
      if(!validDocPath(src)||!validDocPath(dst)||src.split('/').at(-1)!==dst.split('/').at(-1)||moved.has(src)||moved.has(dst)||targets.has(src)||insertTargets.has(dst)) return false;
      moved.add(src); moved.add(dst); movedDestinations.add(dst); count++;
    }
    else if (line.trim()) return false;
  }
  return mode==='none' && count>0 && [...editTargets].every(p=>targets.has(p));
}
function lastUser() { return [...document.querySelectorAll(userActions)].filter(visible).at(-1) || null; }
function latestAssistantCodes(user) {
  if (!user) return [];
  const turns=[...document.querySelectorAll('[data-message-author-role="assistant"]')].filter(visible);
  const last=turns.at(-1);
  if (last && before(user,last) && !last.contains(user)) return allCodes().filter(c=>last.contains(c));
  const action=[...document.querySelectorAll(assistantActions)].filter(visible).at(-1);
  if (!action || !before(user,action)) return [];
  // Modern paired turn observed in Firefox: a stack holds the user and
  // assistant content in separate branches; its parent holds Read aloud.
  const stack=user.closest('[class*="stack-"]');
  if (stack) {
    const scope=stack.parentElement;
    if (!scope || !scope.contains(action) || stack.contains(action) ||
        scope.querySelectorAll(assistantActions).length!==1 ||
        scope.querySelector(modernSelector)) return [];
    const branchOf=n=>{let e=n; while(e && e.parentElement!==stack) e=e.parentElement; return e;};
    const userBranch=branchOf(user);
    if (!userBranch || [...scope.querySelectorAll(userActions)].some(n=>!userBranch.contains(n) && n!==userBranch)) return [];
    return allCodes().filter(c=>{
      if (!stack.contains(c) || !before(user,c) || !before(c,action)) return false;
      const branch=branchOf(c);
      if (!branch || branch===userBranch || branch.querySelector(userActions)) return false;
      const renderer=c.closest('[class*="DilResponseRoot-"]');
      return !!renderer && branch.contains(renderer) && !renderer.querySelector(userActions);
    });
  }
  // Legacy layout: assistant content and controls live in their own container.
  let codes=[];
  for (let e=action.parentElement,i=0; e && i<18; e=e.parentElement,i++) {
    if (e.contains(user) || e.querySelector(userActions) || e.querySelector(modernSelector) || e.querySelectorAll(assistantActions).length!==1) break;
    codes=allCodes().filter(c=>e.contains(c) && before(user,c) && before(c,action) && (c.closest('pre') || (c.closest('[class*="DilResponseRoot-"]') && e.contains(c.closest('[class*="DilResponseRoot-"]')))));
  }
  return codes;
}
// Semantic transcript introduced in November 2026. A mounted historical turn
// is not evidence of a new request: observe a live, forward turn transition.
const transcriptSelector='[data-rail-chat-transcript="true"][data-thread-find-target="conversation"]';
const semanticTurnSelector='[data-turn-key]';
const semanticUserSelector='[data-chatgpt-search-unit-key$=":user"]';
const semanticAssistantSelector='[data-chatgpt-assistant-response][data-chatgpt-search-unit-key$=":assistant"]';
const idRE=/^[A-Za-z0-9_-]{8,128}$/;
function semanticSnapshot() {
  const roots=[...document.querySelectorAll(transcriptSelector)];
  if (!roots.length) return null; // legacy layout
  const bad={valid:false};
  if (roots.length!==1 || !visible(roots[0])) return bad;
  const root=roots[0];
  const turns=[...root.querySelectorAll(semanticTurnSelector)].filter(t=>visible(t) && !t.parentElement.closest(semanticTurnSelector));
  const keys=turns.map(t=>t.getAttribute('data-turn-key'));
  if (!turns.length || !keys.every(k=>idRE.test(k||'')) || new Set(keys).size!==keys.length) return bad;
  const turn=turns.at(-1), key=keys.at(-1);
  const states=[...turn.querySelectorAll('[data-talvt-turn-state]')].filter(visible);
  const users=[...turn.querySelectorAll(semanticUserSelector)].filter(visible);
  if (states.length!==1 || users.length!==1 || !states[0].contains(users[0])) return bad;
  const state=states[0], user=users[0];
  const userKey=user.getAttribute('data-chatgpt-search-message-ids');
  if (userKey!==key || user.querySelector(semanticAssistantSelector+', [data-response-body]')) return bad;
  const status=state.getAttribute('data-talvt-turn-state');
  const complete=status==='complete';
  const responses=[...state.querySelectorAll(semanticAssistantSelector)].filter(visible);
  const read=[...state.querySelectorAll(assistantActions)].filter(visible);
  const bodies=responses.flatMap(r=>[...r.querySelectorAll('[data-response-body]')].filter(visible));
  // The response and user are disjoint branches of the same turn; require a
  // unique completed body and matching semantic message identity.
  let body=null, responseId=null, codes=[];
  if (complete && responses.length===1 && bodies.length===1 && read.length===1) {
    const r=responses[0], b=bodies[0], id=b.getAttribute('data-response-body');
    const ids=(r.getAttribute('data-chatgpt-search-message-ids')||'').split(/\s+/).filter(Boolean);
    const unit=user.getAttribute('data-chatgpt-search-unit-key');
    const assistantUnit=r.getAttribute('data-chatgpt-search-unit-key');
    const prefix=unit.replace(/:\d+:user$/, '');
    if (prefix!==unit && assistantUnit.replace(/:\d+:assistant$/, '')===prefix && idRE.test(id||'') && ids.includes(id) && !user.contains(r) && !r.contains(user) && before(user,r) && before(b,read[0]) && !r.querySelector(semanticUserSelector)) {
      body=b; responseId=id;
      codes=allCodes().filter(c=>{
        const block=c.closest('[data-code-block="true"]'), source=c.closest('[data-code-block-source="true"]');
        const dil=c.closest('[data-dil-response]');
        return body.contains(c) && !!block && !!source && block.contains(source) && body.contains(block) && source.querySelectorAll('code').length===1 && (!dil || (body.contains(dil) && dil.getAttribute('data-dil-message-id')===id));
      });
    }
  }
  // A new user turn can temporarily report complete before its response starts.
  // Do not confuse an absent response with an ambiguous or hidden existing one.
  const emptyResponse=!state.querySelector(semanticAssistantSelector+', [data-response-body], '+assistantActions);
  return {valid:true,key,keys,turn,root,complete,status,emptyResponse,body,responseId,codes};
}

// .26: observe live transitions locally, not just every background tick.
// On mount/navigation the current turn is a baseline, never authorization.
let michi26Track=null;
function michi26Observe() {
  const url=canonical(), s=semanticSnapshot();
  if (!michi26Track || michi26Track.url!==url) {
    michi26Track={url,key:s?.valid?s.key:null,known:new Set(s?.valid?s.keys:[]),fresh:null,freshAt:0,live:null};
    return;
  }
  const t=michi26Track;
  if (!s?.valid) return;
  if (s.key!==t.key) {
    const forward=t.key!==null && s.keys.indexOf(t.key)>=0 && s.keys.indexOf(t.key)<s.keys.length-1;
    const fresh=forward && !t.known.has(s.key);
    t.key=s.key;t.fresh=fresh?s.key:null;t.freshAt=fresh?Date.now():0;t.live=null;
  }
  for(const k of s.keys) t.known.add(k);
  if(t.fresh===s.key && (s.status==='in_progress'||s.status==='streaming') && busy()) t.live=s.key;
}
function michi26Live(s) {
  return michi26Track?.url===canonical() && michi26Track.live===s.key && michi26Track.fresh===s.key;
}
function michi26Probe(m) {
  const metadataOnly=m.metadataOnly===true;
  if (canonical()!==m.target || delivering || busy() || (!metadataOnly && !focusedPage())) return null;
  const t=michi26Track,s=semanticSnapshot();
  // .78: explicit opt-in metadata continuation observes the current completed
  // turn even after reload. This is NOT evidence for autoScan or execution.
  if (metadataOnly && m.continuation===true) {
    if (!s?.valid || !s.complete || !s.body || !readyState(m.target,false).ok || typeof m.lease!=='string' || !Number.isFinite(m.startedAt)) return null;
    const users=[...s.turn.querySelectorAll(semanticUserSelector)].filter(visible);
    if (users.length!==1) return null;
    const u=norm(users[0].innerText||users[0].textContent||'');
    const parent=/^KITLOCAL-ID:\s*(watchdog-[a-f0-9]{32})(?:\s|$)/.exec(u)?.[1]||null;
    const key=JSON.stringify([m.target,m.lease,m.startedAt,s.key,s.responseId||'',parent]);
    let obs=michi26Probe.continuationObservation;
    if (!obs || obs.key!==key) obs=michi26Probe.continuationObservation={key,at:Date.now()};
    return {turn:s.key,reason:parent?'continuation_retry':'continuation',parent,image:false,observedAt:obs.at};
  }
  if (!t || t.url!==m.target || !t.fresh || !readyState(m.target,!metadataOnly).ok) return null;
  if (!s?.valid) return {turn:t.fresh,reason:'ambiguous',image:false,observedAt:t.freshAt};
  if (s.key!==t.fresh || !s.complete) return null;
  const users=[...s.turn.querySelectorAll(semanticUserSelector)].filter(visible);
  if(users.length!==1) return null;
  const u=norm(users[0].innerText||users[0].textContent||'');
  // The watchdog's own response is terminal for this alert chain.
  if (/^KITLOCAL-ID:\s*watchdog-/.test(u) || /(?:^|\n)Michi Watchdog:/.test(users[0].innerText||'') || /Michi Watchdog: inactividad/.test(u)) return null;
  if (!s.body) return {turn:s.key,reason:'body_unknown',image:false,observedAt:t.freshAt};
  const candidates=s.codes.map(codeText).filter(isAutoBlock);
  // Do not alert on passive receipts answered without a new operation.
  if (/^KITLOCAL-ID:/.test(u) && !candidates.length && !michi21Assessment(s.codes.map(codeText),s.body.innerText) && !(metadataOnly && /DESARROLLO EN CURSO/i.test(s.body.innerText||''))) return null;
  return {turn:s.key,reason:michi26Live(s)?(candidates.length?'no_activity':'no_command'):'turn_not_seen_live',image:!metadataOnly,observedAt:t.freshAt};
}
// Observe without issuing operations, retaining a live proof only in this document.
const michi26Observer=new MutationObserver(records=>{
  if(records.some(r=>r.type==='childList'||r.attributeName==='data-talvt-turn-state'||r.attributeName==='data-turn-key'||r.attributeName==='aria-label'||r.attributeName==='data-testid')) michi26Observe();
});
michi26Observe();
michi26Observer.observe(document.documentElement,{subtree:true,childList:true,attributes:true,attributeFilter:['data-talvt-turn-state','data-turn-key','aria-label','data-testid']});

let semanticAuto=null;
async function semanticScan(m,s) {
  if (!semanticAuto || semanticAuto.target!==m.target) {
    semanticAuto={target:m.target,key:s.valid?s.key:null,known:new Set(s.valid?s.keys:[]),armed:false,liveCandidate:false,candidate:null,at:0,submission:null};
    return {status:s.valid?'RDY':'?',note:s.valid?'Autocopiado semántico preparado: espera un turno nuevo':'Autocopiado: transcript ambiguo'};
  }
  const a=semanticAuto;
  if (!s.valid) { a.candidate=null; a.at=0; return {status:'?',note:'Autocopiado: límites del turno no inequívocos'}; }
  const generating=busy();
  const inProgress=s.status==='in_progress' || s.status==='streaming';
  const starting=s.complete && s.emptyResponse && generating;
  if (s.key!==a.key) {
    const forward=a.key!==null && s.keys.indexOf(a.key)>=0 && s.keys.indexOf(a.key)<s.keys.length-1;
    const fresh=!a.known.has(s.key);
    // Require a genuinely live turn, not just a newly mounted complete turn.
    // Observed real UI: complete/no response/Stop -> in_progress/Stop -> complete/body.
    // The first phase is provisional, never sufficient to arm or submit a block.
    a.armed=false; a.liveCandidate=forward && fresh && (inProgress || starting || michi26Live(s));
    a.waitReason=!forward?'sin continuidad del turno anterior':!fresh?'turno ya observado':!a.liveCandidate?'turno no observado durante inicio o generación':'';
    a.key=s.key; a.candidate=null; a.at=0; a.submission=null;
  }
  for (const k of s.keys) a.known.add(k);
  if (a.liveCandidate && ((inProgress && generating) || michi26Live(s))) a.armed=true;
  if (s.complete && !starting) a.liveCandidate=false;
  if (!a.armed) return a.liveCandidate ? {status:'...',note:'Autocopiado: turno nuevo provisional; esperando generación confirmada'} : {status:'RDY',note:'Autocopiado semántico: espera un turno nuevo observado en curso'+(a.waitReason?' ('+a.waitReason+')':'')};
  const readiness=readyState(m.target,false);
  if (!s.complete || !s.body || !m.allowCopy || delivering || generating || !readiness.ok) {
    a.candidate=null; a.at=0; return {status:'...',note:'Autocopiado: '+(!s.complete?'generación en curso':!s.body?'respuesta final sin cuerpo inequívoco':!m.allowCopy?'copia no autorizada':!readiness.ok?readiness.reason:'esperando chat libre')};
  }
  const code=michi21Assessment(s.codes.map(codeText),s.body.innerText);
  if(code) return michi21Alert(a,m,s,code);
  const candidates=s.codes.map(codeText).filter(isAutoBlock);
  if (candidates.length!==1) {a.candidate=null;a.at=0;return {status:'...',note:'Autocopiado: '+(candidates.length?'varios bloques válidos; no se copiará':'sin bloque válido en la última respuesta')};}
  const value=candidates[0], signature=s.responseId+'\u0000'+value;
  if (a.submission && a.submission.signature!==signature) {a.armed=false;return {status:'!',note:'Autocopiado: cambió el bloque tras iniciar una solicitud; revisión manual'};}
  if (a.candidate!==signature) {a.candidate=signature;a.at=Date.now();return {waiting:true,status:'...',note:'Autocopiado: verificando estabilidad del bloque'};}
  if (Date.now()-a.at<2200) return {waiting:true};
  if (m.probeOnly || !focusedPage()) return {needsFocus:true,status:'...',note:'Bloque nuevo listo; esperando foco real de Firefox'};
  const again=semanticSnapshot();
  if (!readyState(m.target).ok || !again?.valid || again.key!==s.key || !again.complete || again.responseId!==s.responseId || again.codes.map(codeText).filter(isAutoBlock).join('\u0000')!==value) return {};
  if (downloadRE.test(value)) {
    a.armed=false; // at most one proposal for a live turn; no blind retry
    if (!m.nativeQueue || !attachmentDownloadControl(again.body,downloadRE.exec(value)[1])) return {status:'!',note:'Descarga: control de adjunto no inequívoco; usa descarga manual'};
    return {downloadCandidate:{id:'op-'+crypto.randomUUID(),payload:value,responseId:again.responseId}};
  }
  if (m.nativeQueue) {
    if (!a.submission) a.submission={signature,id:'op-'+crypto.randomUUID()};
    return {outgoing:{id:a.submission.id,payload:value},waiting:true};
  }
  try {await navigator.clipboard.writeText(value);a.armed=false;a.candidate=null;return {copied:true};}
  catch (_) {a.at=Date.now();return {error:'Firefox no permitió escribir; se reintentará solo con foco y el mismo bloque'};}
}
let autoState=null;
async function autoScan(m) {
  if (canonical()!==m.target) return {};
  const semantic=semanticSnapshot();
  if (semantic!==null || semanticAuto?.target===m.target) return semanticScan(m,semantic||{valid:false});
  const user=lastUser();
  if (!autoState || autoState.target!==m.target) {
    autoState={target:m.target,user,seen:new Set(allCodes().map(codeText)),armed:false,candidate:null,at:0};
    return {status:user?'RDY':'?',note:user?'Autocopiado preparado: espera un mensaje nuevo':'No se identificó el último mensaje del usuario'}; // Never act on conversation history when loaded/reloaded.
  }
  const a=autoState;
  // A new actual user turn (including a result delivered by Kit Local) arms one scan.
  // The busy indicator alone is insufficient: opening an old streaming turn must not arm it.
  if (user && user!==a.user) {
    a.user=user; a.armed=true; a.candidate=null; a.at=0;
  }
  if (!a.armed) return {};
  if (!m.allowCopy || delivering || busy() || !readyState(m.target,false).ok) {
    a.candidate=null; a.at=0; return {status:'...',note:'Autocopiado: esperando chat libre y editor vacío'};
  }
  const latest=latestAssistantCodes(user).map(codeText);
  if(michi21Assessment(latest)) {a.armed=false;return {status:'!',note:'Validator: bloque inválido; transcript semántico necesario para diagnóstico automático'};}
  const candidates=latest.filter(isAutoBlock);
  if (candidates.length!==1 || (candidates[0]?.startsWith('<<<COMMIT kit: ') && a.seen.has(candidates[0]))) {
    a.candidate=null; a.at=0;
    return {status:'...',note:candidates.length===0?'Autocopiado: sin bloque válido; códigos visibles '+allCodes().length+', de última respuesta '+latestAssistantCodes(user).length:candidates.length>1?'Autocopiado: varios bloques válidos; no se copiará':'Autocopiado: bloque ya visto; no se repetirá'};
  }
  const value=candidates[0];
  if (a.candidate!==value) { a.candidate=value; a.at=Date.now(); a.opId=null; return {waiting:true,status:'...',note:'Autocopiado: verificando estabilidad del bloque'}; }
  if (Date.now()-a.at<2200) return {waiting:true};
  // Background observation is read-only. Never copy or act without real focus.
  if (m.probeOnly || !focusedPage()) return {needsFocus:true,status:'...',note:'Bloque nuevo listo; esperando foco real de Firefox'};
  // Recheck focus, URL, exact block and no draft immediately before writing.
  if (!readyState(m.target).ok || lastUser()!==user || latestAssistantCodes(user).map(codeText).filter(isAutoBlock).join('\u0000')!==value) return {};
  if (downloadRE.test(value)) {a.armed=false;return {status:'!',note:'Descarga requiere transcript semántico verificado'};}
  if (m.nativeQueue) { if (!a.opId) a.opId='op-'+crypto.randomUUID(); return {outgoing:{id:a.opId,payload:value},waiting:true}; }
  try { await navigator.clipboard.writeText(value); a.armed=false; a.candidate=null; if (value.startsWith('<<<COMMIT kit: ')) a.seen.add(value); return {copied:true}; }
  catch (_) { a.at=Date.now(); return {error:'Firefox no permitió escribir; se reintentará solo con foco y el mismo bloque'}; }
}


// Read-only observation: fixed codes, no text, URLs, IDs or authorizations.
function michi46Probe(m) {
  if (canonical()!==m.target) return {ok:false};
  const s=semanticSnapshot();
  if (s===null) return {ok:true,code:'legacy',turns:0};
  if (!s.valid) return {ok:true,code:'ambiguous',turns:0};
  const turns=Math.min(2048,s.keys.length);
  let code='incomplete';
  if (busy() || s.status==='in_progress' || s.status==='streaming') code='generating';
  else if (s.emptyResponse) code='empty_response';
  else if (s.complete && s.body) {
    const a=semanticAuto;
    const raw=s.codes.map(codeText);
    const candidates=raw.filter(isAutoBlock);
    const same=a && a.target===m.target && a.key===s.key;
    // Diagnostic only: a visible block is not evidence of an unexecuted command.
    if (same && a.submission) code='submission_started';
    else if (candidates.length>1) code='multiple_blocks';
    else if (michi21Assessment(raw,s.body.innerText)) code='invalid_block';
    else if (!readyState(m.target).ok || delivering) code='not_ready';
    else if (!same || !a.armed) code=candidates.length===1?'unarmed_block':'unarmed';
    else if (candidates.length===0) code='no_block';
    else if (a.candidate) code='ready_block';
    else code='armed';
  }
  return {ok:true,code,turns};
}


// .47: only a visible same-project landing link, no private API or history scan.
function michi47Project(source) {
  const m=/^https:\/\/chatgpt\.com\/g\/([A-Za-z0-9_-]+)\/c\/[A-Za-z0-9_-]{8,128}$/.exec(source||'');
  return m ? 'https://chatgpt.com/g/'+m[1]+'/project' : null;
}
function michi47Landing() {
  return location.origin+location.pathname.replace(/\/$/,'');
}
function michi47Text(nonce) {
  return 'KITLOCAL-HANDOFF: '+nonce+'\n\nEste mensaje inicia una conversación de continuidad de Kit dentro del mismo proyecto. Responde únicamente «Continuidad preparada». No emitas bloques de operación ni ejecutes historial. El contexto verificado llegará después.';
}
// .48: derive only from the exact linked, canonical project conversation.
// The project landing page and new conversation are independently verified.
function michi47Link(m) {
  if (canonical()!==m.target) return {ok:false,code:'SOURCE_CHANGED'};
  const project=michi47Project(m.target);
  if (!project) return {ok:false,code:'PROJECT_ID_INVALID'};
  if (!focusedPage()) return {ok:false,code:'FOCUS_LOST'};
  if (busy() || delivering) return {ok:false,code:'SOURCE_BUSY'};
  const p=composer();
  if (!p || editorDisabled(p)) return {ok:false,code:'SOURCE_EDITOR'};
  if (norm(text(p)||'')) return {ok:false,code:'SOURCE_DRAFT'};
  if (hasAttachments(p)) return {ok:false,code:'SOURCE_ATTACHMENTS'};
  if (!readyState(m.target).ok) return {ok:false,code:'SOURCE_NOT_READY'};
  return {ok:true,project};
}
// .49: fixed structural counts only. No input value, text, HTML, labels,
// screenshots, URLs or arbitrary DOM attributes are returned.
function michi49Composer(m) {
  if (m.project!==michi47Project(m.source) || michi47Landing()!==m.project || !focusedPage()) return {ok:false};
  if (document.querySelector(semanticTurnSelector+', [data-message-author-role="user"], [data-message-author-role="assistant"]') || lastUser() || delivering || busy()) return {ok:false};
  const q=s=>[...document.querySelectorAll(s)];
  const n=a=>Math.min(32,a.length);
  const editors=distinctEditors(q(editorSelector));
  const controls=q(controlSelector).filter(visible);
  const roots=[...new Set(editors.map(p=>p.closest('fieldset, form, #composer, #thread-bottom, [data-testid="composer"], [data-testid="composer-container"], [class*="ComposerLayoutRoot-"]')).filter(Boolean))];
  const buttons=[...new Set(roots.flatMap(r=>[...r.querySelectorAll('button,[role="button"]')]))].filter(visible);
  const send=buttons.filter(b=>sendLabel.test(label(b))||b.getAttribute('data-testid')==='send-button');
  const p=composerInfo().p;
  return {ok:true,diagnostic:{editors:n(editors),exact:n(distinctEditors(q(exactSelector).flatMap(p=>[p,...p.querySelectorAll(editorSelector)]))),field:n(distinctEditors(q(fieldEditorSelector))),modern:n(distinctEditors(q(modernSelector))),markdown:n(editors.filter(p=>p.hasAttribute('data-composer-markdown'))),textbox:n(editors.filter(p=>p.getAttribute('role')==='textbox')),textarea:n(editors.filter(p=>p instanceof HTMLTextAreaElement)),disabled:n(editors.filter(editorDisabled)),fieldsets:n(editors.filter(p=>p.closest('fieldset'))),field_root:n(editors.filter(p=>fieldRoot(p))),layout_root:n(editors.filter(p=>p.closest('[class*="ComposerLayoutRoot-"]'))),scoped:n(editors.filter(p=>p.closest(scopeSelector))),controls:n(controls),attach:n(buttons.filter(b=>attachLabel.test(label(b)))),dictate:n(buttons.filter(b=>dictateLabel.test(label(b)))),voice:n(buttons.filter(b=>voiceLabel.test(label(b)))),send:n(send),send_enabled:n(send.filter(b=>!b.disabled&&b.getAttribute('aria-disabled')!=='true')),selected:p?1:0,selected_disabled:p&&editorDisabled(p)?1:0}};
}
function michi48LandingProbe(m) {
  if (m.project!==michi47Project(m.source) || michi47Landing()!==m.project) return {ok:false,code:'LANDING_ROUTE_UNKNOWN'};
  if (!focusedPage()) return {ok:false,code:'FOCUS_LOST'};
  if (document.querySelector(semanticTurnSelector+', [data-message-author-role="user"], [data-message-author-role="assistant"]') || lastUser()) return {ok:false,code:'LANDING_HAS_TURNS'};
  if (delivering || busy()) return {ok:false,code:'LANDING_BUSY'};
  const p=composer();
  if (!p || editorDisabled(p)) return {ok:false,code:'LANDING_EDITOR'};
  if (norm(text(p)||'')) return {ok:false,code:'LANDING_DRAFT'};
  if (hasAttachments(p)) return {ok:false,code:'LANDING_ATTACHMENTS'};
  if (!michi47Empty(m.project,p) || !modernIdle(p)) return {ok:false,code:'LANDING_NOT_READY'};
  return {ok:true};
}
function michi47Empty(project,p) {
  return michi47Landing()===project && focusedPage() && !delivering && !busy() && p && p===composer() && !editorDisabled(p) && !hasAttachments(p) && !document.querySelector(semanticTurnSelector+', [data-message-author-role="user"], [data-message-author-role="assistant"]') && !lastUser();
}
let michi47Sent=false;
async function michi47Bootstrap(m) {
  const project=michi47Project(m.source), p=composer();
  const landingRoot=michi50Root(p);
  if (!project || m.project!==project || !/^[a-f0-9]{32}$/.test(m.nonce||'') || michi47Sent || !michi47Empty(project,p) || (landingRoot && michi50Root(p)!==landingRoot) || norm(text(p)||'') || !modernIdle(p)) return {ok:false};
  // One attempt per content-script instance; background host claim is durable.
  michi47Sent=true;
  const message=michi47Text(m.nonce);
  try {
    p.focus({preventScroll:true});await sleep(120);
    if (!michi47Empty(project,p) || (landingRoot && michi50Root(p)!==landingRoot) || !focusedEditor(p) || norm(text(p)||''))return {ok:false};
    if (p instanceof HTMLTextAreaElement) p.setSelectionRange(0,0);
    else {const s=document.getSelection();if(!s)return {ok:false};const range=document.createRange();range.selectNodeContents(p);range.collapse(true);s.removeAllRanges();s.addRange(range);}
    if (!michi47Empty(project,p) || (landingRoot && michi50Root(p)!==landingRoot) || !focusedEditor(p) || norm(text(p)||''))return {ok:false};
    document.execCommand('insertText',false,message);
    let last=null;
    for(let i=0;i<50;i++) {
      if(!michi47Empty(project,p) || (landingRoot && michi50Root(p)!==landingRoot) || !focusedEditor(p))return {ok:false};
      if(norm(text(p)||'')!==norm(message)){if(norm(text(p)||''))return {ok:false};await sleep(120);continue;}
      const buttons=sendButtons(p), b=buttons.length===1?buttons[0]:null;
      if(b && b===last){b.click();return {ok:true};}
      last=b;await sleep(120);
    }
  }catch(_){}
  return {ok:false};
}
function michi47Verify(m) {
  const dest=canonical(), project=michi47Project(m.source);
  if (!project || !dest || dest===m.source || michi47Project(dest)!==project || !focusedPage() || !/^[a-f0-9]{32}$/.test(m.nonce||''))return {ok:false};
  const s=semanticSnapshot(), message=michi47Text(m.nonce), marker='KITLOCAL-HANDOFF: '+m.nonce;
  // Exactly one new semantic turn, one exact matching user, completed assistant,
  // empty composer. A new URL alone (or an echoed marker) proves nothing.
  if(!s?.valid || s.keys.length!==1 || !s.complete || !s.body || matchingUserCount(message,marker)!==1 || matchingUserCount(message,marker,true)!==1 || !readyState(dest).ok)return {ok:false};
  return {ok:true,dest};
}

browser.runtime.onMessage.addListener((m,sender)=>{
  if (sender.id !== browser.runtime.id) return;
  if (m.op === 'reloadVersion') return Promise.resolve({...readyState(m.target),version:'0.3.36.78'});
  if (m.op === 'continuityProjectLink') return Promise.resolve(michi47Link(m));
  if (m.op === 'continuityComposerProbe') return Promise.resolve(michi49Composer(m));
  if (m.op === 'continuityLandingReady') return Promise.resolve(michi48LandingProbe(m));
  if (m.op === 'continuityBootstrap') return michi47Bootstrap(m);
  if (m.op === 'continuityVerify') return Promise.resolve(michi47Verify(m));
  if (m.op === 'continuityProbe') return Promise.resolve(michi46Probe(m));
  if (m.op === 'watchdogProbe') return Promise.resolve(michi26Probe(m));
  if (m.op === 'autoScan') return autoScan(m);
  if (m.op === 'downloadClick') return Promise.resolve(downloadClick(m));
  if (m.op === 'autoAck') { if (semanticAuto?.target===m.target && semanticAuto.submission?.id===m.id) {semanticAuto.armed=false;semanticAuto.candidate=null;semanticAuto.submission=null;} if (autoState?.target===m.target && autoState.opId===m.id) { if (autoState.candidate?.startsWith('<<<COMMIT kit: ')) autoState.seen.add(autoState.candidate); autoState.armed=false; autoState.candidate=null; autoState.opId=null; } return Promise.resolve({ok:true}); }
  if (m.op === 'reconcile') return Promise.resolve(reconcile(m));
  if (m.op === 'ready') return Promise.resolve(readyState(m.target));
  if (m.op === 'focusProbe') return Promise.resolve(readyState(m.target,false));
  if (m.op === 'deliver') return deliver(m);
  if (m.op === 'deliverImage') return deliverImage(m);
});


// Restrict attachment discovery to the recognized composer, not the page.
function imageScopes(p) {
  const field=fieldRoot(p);
  const scopes=field?[field]:[];
  for (let e=p.parentElement;e;e=e.parentElement) {
    if (!e.matches(scopeSelector) || e.id==='thread-bottom') continue;
    if (e.querySelector('[data-message-author-role], [class*="DilResponseRoot-"]')) continue;
    const editors=distinctEditors([...e.querySelectorAll(editorSelector)]);
    if (editors.length===1 && editors[0]===p && !scopes.includes(e)) scopes.push(e);
  }
  return scopes;
}
// File inputs can coexist in a composer (camera, documents, images).
// Rank by actual JPEG compatibility, not visibility (upload inputs are often hidden).
function jpegInputRank(e) {
  if (e.disabled || e.matches(':disabled') || e.closest('[inert], [aria-disabled="true"]') || e.hasAttribute('capture') || e.webkitdirectory || e.hasAttribute('webkitdirectory')) return 0;
  const tokens=(e.getAttribute('accept')||'').toLowerCase().split(',').map(s=>s.trim()).filter(Boolean);
  if (!tokens.length || tokens.includes('*/*') || tokens.includes('*')) return 1;
  const jpeg=tokens.some(t=>['image/jpeg','image/jpg','image/*','.jpeg','.jpg','.jpe'].includes(t));
  if (!jpeg) return 0;
  // A dedicated image control outranks a multipurpose document/image control.
  return tokens.every(t=>t.startsWith('image/') || /^\.(jpe?g|jpe|png|webp|gif|bmp|avif|heic|heif|tiff?|svg|ico)$/.test(t))?3:2;
}
function imageInputChoice(p) {
  const scopes=imageScopes(p);
  const inputs=[...new Set(scopes.flatMap(e=>[...e.querySelectorAll('input[type="file"]')]))];
  const ranked=inputs.map(e=>({e,rank:jpegInputRank(e)})).filter(x=>x.rank>0);
  if (!ranked.length) return {input:null, reason:'sin selector compatible', count:inputs.length};
  const best=Math.max(...ranked.map(x=>x.rank));
  const candidates=ranked.filter(x=>x.rank===best).map(x=>x.e);
  // A tie is deliberately not resolved by DOM order. Use a paste event targeted
  // at the already verified editor instead, without modifying any file input.
  if (candidates.length!==1) return {input:null,reason:'selectores compatibles ambiguos',count:inputs.length};
  return {input:candidates[0],reason:'selector compatible único de máxima prioridad',count:inputs.length};
}
function draftPreviews(p) {
  const scopes=imageScopes(p);
  const remove=/^(remove|delete|quitar|eliminar)\b.*(file|attachment|image|archivo|adjunto|imagen)/i;
  return [...new Set(scopes.flatMap(root=>[...root.querySelectorAll('img')]))].filter(e=>{
    if(p.contains(e)||!visible(e)||e.getBoundingClientRect().width<24||e.getBoundingClientRect().height<24) return false;
    const src=e.getAttribute('src')||'';
    if(/^(blob:|data:image\/)/.test(src)) return true;
    // Remote thumbnails only with an unambiguous attachment card: never a generic image.
    if(!/^https?:\/\//.test(src)) return false;
    for(let a=e.parentElement,i=0;a&&i<4&&!scopes.includes(a)&&!a.contains(p);a=a.parentElement,i++) {
      if(a.querySelectorAll('img').length!==1) continue;
      const controls=[...a.querySelectorAll('button,[role="button"]')].filter(visible);
      if(controls.filter(b=>remove.test(label(b)||b.getAttribute('title')||'')).length===1) return true;
    }
    return false;
  });
}
function imageAttachmentSeen(p, name, prior=[]) {
  // A recognized attachment/removal control or an exact filename in visible
  // attachment metadata is evidence of a draft, NOT proof of upload or receipt.
  if (draftPreviews(p).some(e=>!prior.includes(e))) return true;
  return imageScopes(p).some(root=>[...root.querySelectorAll('button,[role="button"],img,[title],[aria-label]')].filter(visible).some(e=>{
    if (p.contains(e)) return false;
    const labels=[e.getAttribute('aria-label'),e.getAttribute('title'),e.getAttribute('alt')].filter(Boolean);
    return labels.some(x=>x===name || x.endsWith(' '+name) || /^(remove|delete|quitar|eliminar)\b.*(file|attachment|image|archivo|adjunto|imagen)/i.test(x));
  }));
}
// Only click Send with a fresh per-image approval. Try the image first; leave the editor text empty unless
// the attachment UI provides evidence. A failed attempt is never retried blindly.
function imageReceipt(message, name) {
  const exact=e=>norm(e.innerText||'')===norm(message)||norm(e.textContent||'')===norm(message);
  const excluded='[data-message-author-role="assistant"], [class*="DilResponseRoot-"]';
  const roots=new Set([...document.querySelectorAll('[data-message-author-role="user"]')].filter(e=>exact(e) && !e.closest(excluded) && !e.querySelector(excluded+', [contenteditable="true"]')));
  const edits='button[aria-label="Edit message"],button[aria-label="Editar mensaje"]';
  for (const edit of document.querySelectorAll(edits)) {
    if (edit.closest(excluded)) continue;
    // In the current UI the attachment is a sibling of the text/edit group.
    // Stay inside an exact, identified user group; never climb into a whole turn.
    for (let e=edit.parentElement,i=0; e && i<12; e=e.parentElement,i++) {
      if (e.querySelectorAll(edits).length!==1 || e.querySelector('[data-message-author-role="assistant"], [class*="DilResponseRoot-"], [contenteditable="true"]')) break;
      if (e.matches('[class~="group/user-message"]') && exact(e)) roots.add(e);
    }
    const stack=edit.closest('[class*="stack-"]');
    if (!stack || stack.querySelectorAll(edits).length!==1) continue;
    let branch=edit; while(branch.parentElement && branch.parentElement!==stack) branch=branch.parentElement;
    if (branch.parentElement===stack && !branch.querySelector('[class*="DilResponseRoot-"], [data-message-author-role="assistant"]') && exact(branch)) roots.add(branch);
  }
  // Multiple disjoint matching groups are ambiguous, even across UI variants.
  if ([...roots].some(a=>[...roots].some(b=>a!==b && !a.contains(b) && !b.contains(a)))) return false;
  const images=new Set(), plausible=new Set();
  for (const root of roots) for (const img of root.querySelectorAll('img')) {
    const r=img.getBoundingClientRect(),alt=img.getAttribute('alt')||'',title=img.getAttribute('title')||'';
    if (!visible(img)||r.width<48||r.height<48||!img.complete||img.naturalWidth<48||img.naturalHeight<48||/avatar|profile|perfil/i.test(alt+' '+title)) continue;
    plausible.add(img);
    if (alt===name||title===name||/^(uploaded image|user uploaded image|user attachment|adjunto del usuario|archivo adjunto del usuario|imagen cargada|imagen adjunta|image|imagen)?$/i.test(alt)) images.add(img);
  }
  return roots.size>0 && plausible.size===1 && images.size===1 && matchingUserCount(message,message.split('\n')[0],true)===1;
}
function uploadInProgress(p) {
  return imageScopes(p).some(root=>[...root.querySelectorAll('[role="progressbar"], [aria-busy="true"], progress')].some(visible));
}
function canAutoImage(m, p, message, name, prior) {
  return Number.isFinite(m.autoUntil) && Date.now()<m.autoUntil && canonical()===m.target && focusedEditor(p) && p===composer() && !busy() && norm(text(p)||'')===norm(message) && imageAttachmentSeen(p,name,prior) && draftPreviews(p).length===1 && !uploadInProgress(p) && sendButtons(p).length===1;
}
async function deliverImage(m) {
  let clicked=false;
  if (delivering || !ready(m.target) || typeof m.image !== 'string' || m.image.length>819200 || !/^eyes-[a-f0-9]{32}$/.test(m.id) || typeof m.message!=='string' || m.message.length>1000) return {state:'blocked',note:'Captura o editor inválidos; no se insertó nada'};
  delivering=true;
  try {
    const message='KITLOCAL-ID: '+m.id+'\n\n'+m.message;
    if (matchingUserCount(message,'KITLOCAL-ID: '+m.id)>0) return {state:'uncertain',note:'ID ya visible; revisa imagen recibida, no se repite'};
    const p=composer(); p.focus({preventScroll:true}); await sleep(120);
    if (!ready(m.target) || p!==composer() || !focusedEditor(p)) return {state:'blocked',note:'No se obtuvo foco; no se insertó nada'};
    const raw=Uint8Array.from(atob(m.image),c=>c.charCodeAt(0));
    if (raw.length<4 || raw[0]!==255 || raw[1]!==216 || raw.at(-2)!==255 || raw.at(-1)!==217) return {state:'blocked',note:'JPEG inválido'};
    const file=new File([raw],m.id+'.jpg',{type:'image/jpeg'});
    const transfer=new DataTransfer(); transfer.items.add(file);
    const prior=draftPreviews(p);
    if (prior.length || imageAttachmentSeen(p,file.name,prior)) return {state:'blocked',note:'Ya hay un adjunto visible; no se insertó nada'};
    const choice=imageInputChoice(p);
    if (!ready(m.target) || p!==composer() || !focusedEditor(p)) return {state:'blocked',note:'Cambió el editor antes de adjuntar'};
    const method=choice.input?'selector JPEG compatible':'pegado simulado ('+choice.reason+')';
    if (choice.input) {
      const fresh=imageInputChoice(p);
      if (fresh.input!==choice.input || !choice.input.isConnected || choice.input.files?.length) return {state:'blocked',note:'Cambió el selector o ya contiene archivos; no se adjuntó nada'};
      choice.input.files=transfer.files;
      choice.input.dispatchEvent(new Event('change',{bubbles:true,composed:true}));
    } else p.dispatchEvent(new ClipboardEvent('paste',{clipboardData:transfer,bubbles:true,cancelable:true,composed:true}));
    let seen=false;
    for (let i=0;i<150;i++) {
      await sleep(200);
      if (canonical()!==m.target || !focusedPage() || p!==composer() || busy() || norm(text(p)||'')) return {state:'uncertain',note:'Cambió el editor durante el adjunto; no se insertó texto ni se envió'};
      if (imageAttachmentSeen(p,file.name,prior)) {seen=true;break;}
    }
    if (!seen) {
      const state=choice.input?(!choice.input.isConnected?'detached':choice.input.files?.length?'retained':'cleared'):'paste';
      return {state:'uncertain',note:'Sin evidencia tras '+method+'; estado='+state+'; '+choice.count+' selector(es). No se insertó texto ni se envió. Usa eyes-copy con el ID.'};
    }
    if (canonical()===m.target && focusedPage() && p===composer() && !busy() && !norm(text(p)||'') && imageAttachmentSeen(p,file.name,prior)) p.focus({preventScroll:true});
    if (canonical()!==m.target || !focusedEditor(p) || p!==composer() || busy() || norm(text(p)||'') || !imageAttachmentSeen(p,file.name,prior)) return {state:'uncertain',note:'Cambió el adjunto; no se insertó texto ni se envió'};
    document.execCommand('insertText',false,message);
    await sleep(150);
    if (canonical()!==m.target || p!==composer() || !focusedEditor(p) || norm(text(p)||'')!==norm(message) || !imageAttachmentSeen(p,file.name,prior)) return {state:'uncertain',note:'Borrador no confirmado; revisa texto y adjunto. No se pulsó Enviar.'};
    if (!Number.isFinite(m.autoUntil) || Date.now()>=m.autoUntil) return {state:'uncertain',note:'Borrador manual o autorización caducada; revisa el adjunto. No se pulsó Enviar.'};
    // Require a stable unique preview and enabled send control for 2 seconds.
    let stable=0, lastButton=null, lastPreview=null;
    for (let i=0;i<120;i++) {
      await sleep(250);
      if (canonical()!==m.target || !focusedEditor(p) || p!==composer() || busy() || norm(text(p)||'')!==norm(message) || Date.now()>=m.autoUntil) break;
      if (!canAutoImage(m,p,message,file.name,prior)) {stable=0;lastButton=null;lastPreview=null;continue;}
      const button=sendButtons(p)[0], preview=draftPreviews(p)[0];
      if (button!==lastButton || preview!==lastPreview) {stable=0;lastButton=button;lastPreview=preview;}
      if (++stable<8) continue;
      if (!canAutoImage(m,p,message,file.name,prior) || sendButtons(p)[0]!==button || draftPreviews(p)[0]!==preview) break;
      clicked=true; button.click();
      for (let j=0;j<160;j++) {
        await sleep(250);
        if (canonical()!==m.target) break;
        if (imageReceipt(message,file.name) && (!composer() || (!norm(text(composer())||'') && !hasAttachments(composer())))) return {state:'submitted',note:'Imagen y texto confirmados en mensaje de usuario'};
      }
      return {state:'uncertain',note:'Se pulsó Enviar una vez; no se confirmó imagen y texto. No repetir automáticamente.'};
    }
    return {state:'uncertain',note:'Adjunto preparado; no se verificó carga estable o autorización. Envío manual, no se pulsó Enviar.'};
  } catch (e) { const kind=['TypeError','SecurityError','NotAllowedError','InvalidStateError','NotSupportedError'].includes(e?.name)?e.name:'Error'; return {state:'uncertain',note:clicked?'Adjunto después de Enviar: '+kind+'. No repetir automáticamente.':'Adjunto: '+kind+'. Usa eyes-copy con el ID. No se pulsó Enviar.'}; }
  finally {delivering=false;}
}
