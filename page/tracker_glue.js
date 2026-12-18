/* ---------------- EXCEL TRACKER (mini database) ---------------- */
const FS=typeof window.showOpenFilePicker==='function'&&typeof window.showSaveFilePicker==='function';
const XL_TYPES=[{description:'Excel tracker',accept:{'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet':['.xlsx']}}];
const TRK_NAME='AI Product Manager Mission Map Tracker.xlsx';
let trkLoaded=false,trkTab='dash',trkOpen=false,fileHandle=null,pendingHandle=null,saveTimer=null,lastSaved=null,trkError='',writing=false,dirty=false;
const idb=(()=>{let p;const open=()=>p||(p=new Promise((res,rej)=>{try{const r=indexedDB.open('cb-mission-map',1);r.onupgradeneeded=()=>r.result.createObjectStore('kv');r.onsuccess=()=>res(r.result);r.onerror=()=>rej(r.error)}catch(e){rej(e)}}));
  return{get:k=>open().then(db=>new Promise(res=>{const q=db.transaction('kv').objectStore('kv').get(k);q.onsuccess=()=>res(q.result);q.onerror=()=>res(null)})).catch(()=>null),
         set:(k,v)=>open().then(db=>new Promise(res=>{const tx=db.transaction('kv','readwrite');tx.objectStore('kv').put(v,k);tx.oncomplete=()=>res(true);tx.onerror=()=>res(false)})).catch(()=>false),
         del:k=>open().then(db=>new Promise(res=>{const tx=db.transaction('kv','readwrite');tx.objectStore('kv').delete(k);tx.oncomplete=()=>res(true)})).catch(()=>false)}})();

function blockTrack(b,pl){
  const start=addDays(S.prefs.start||todayISO(),b.s*7),end=addDays(S.prefs.start||todayISO(),(b.s+b.w)*7),now=new Date();
  let pct;
  if(b.kind==='fund'){const fs=pl.funds.filter(f=>f.gate===b.ref&&f.st!=='skip'&&f.st!=='optional');pct=fs.length?fs.filter(f=>done('f:'+f.id)).length/fs.length:1}
  else{const m=pl.ms.find(x=>x.code===b.ref),k=mKeys(m);pct=k.filter(done).length/k.length}
  const exp=Math.max(0,Math.min(1,(now-start)/Math.max(864e5,end-start)));
  let status='On track',cls='';
  if(pct>=1){status='Done';cls='green'}else if(now<start){status=pct>0?'Ahead':'Not started';cls=pct>0?'green':'grey'}else if(pct+.15<exp){status='Behind';cls='red'}
  return{pct,exp,status,cls,start,end};
}
function blockItems(b,pl){if(b.kind==='fund')return pl.funds.filter(f=>f.gate===b.ref&&f.st!=='skip'&&f.st!=='optional').map(f=>'f:'+f.id);return mKeys(pl.ms.find(x=>x.code===b.ref))}
function weekSeries(pl){
  const st=S.prefs.start||todayISO(),W=Math.max(1,Math.ceil(pl.weeks)),all=pl.blocks.flatMap(b=>blockItems(b,pl));
  const startD=addDays(st,0),out=[];
  const doneTimes=all.filter(done).map(k=>S.progress[k]);
  for(let n=1;n<=W;n++){
    const t=n;let planned=0;pl.blocks.forEach(b=>{const c=blockItems(b,pl).length;planned+=c*Math.max(0,Math.min(1,(t-b.s)/Math.max(.0001,b.w)))});
    const ws=addDays(st,(n-1)*7),we=addDays(st,n*7);
    const week=doneTimes.filter(x=>x>=ws.getTime()&&x<we.getTime()).length,cum=doneTimes.filter(x=>x<we.getTime()).length;
    out.push({n,start:ws,end:we,planned:Math.round(planned),week,cum});
  }
  return {weeks:out,total:all.length,doneCount:doneTimes.length,doneTimes,startD};
}
function taskText(m,k){const s=k.split(':')[1],i=+s.slice(1);return s[0]==='b'?m.bd[i]:s[0]==='s'?SHIP[i]:s[0]==='w'?SHOW[i]:PROVE[i]}
function trackerPayload(){
  const pl=buildPlan(),st=S.prefs.start||todayISO(),on=k=>S.progress[k]?new Date(S.progress[k]):null;
  return{version:CONFIG.version,prefs:S.prefs,profile:S.profile||{},skills:S.skills,
    skillNames:Object.fromEntries(Object.entries(SKILLS).map(([k,v])=>[k,v.name])),
    funds:pl.funds.map(f=>({id:f.id,name:f.name,gate:f.gate,hours:f.h,st:f.st,done:done('f:'+f.id),doneOn:on('f:'+f.id),link:f.links[0][1]})),
    missions:pl.ms.map(m=>({n:m.n,code:m.code,title:m.title,repo:CONFIG.repoBase+m.repo,items:mKeys(m).map(k=>({key:k,step:TRACKER.STEP[k.split(':')[1][0]],task:taskText(m,k),done:done(k),doneOn:on(k)}))})),
    weeks:weekSeries(pl).weeks.map(w=>({n:w.n,start:w.start,planned:w.planned,week:w.week,cum:w.cum})),
    blocks:pl.blocks.map(b=>{const tr=blockTrack(b,pl);return{label:b.label,start:tr.start,end:tr.end,hours:Math.round(b.h),kind:b.kind,ref:b.ref,pct:tr.pct}})};
}
async function makeBuffer(){if(typeof ExcelJS==='undefined')throw new Error('Excel engine missing');const wb=await TRACKER.build(ExcelJS,trackerPayload());return await wb.xlsx.writeBuffer()}
function applyTracker(d){
  if(d.map&&d.map!=='AI Product Manager')throw new Error('This tracker belongs to the '+d.map+' Mission Map');
  if(d.blank&&S.generated){toast('Starter tracker connected. Your plan is now saved into it.');return}
  for(const [k,v] of Object.entries(d.prefs))if(v!==''&&v!=null)S.prefs[k]=v;
  if(d.profile&&(d.profile.headline||d.profile.years!=null))S.profile=Object.assign({source:'your Excel tracker'},S.profile||{},d.profile);
  S.skills=Object.assign({},S.skills,d.skills);S.progress=d.progress;S.generated=true;trkLoaded=true;
  try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){}
  initPrefs();renderRates();renderMissions();renderPlan(true);
}
async function writeTracker(){
  if(!fileHandle)return;
  if(writing){dirty=true;return}
  writing=true;dirty=false;
  try{
    if(fileHandle.queryPermission&&(await fileHandle.queryPermission({mode:'readwrite'}))!=='granted'){
      if((await fileHandle.requestPermission({mode:'readwrite'}))!=='granted')throw new Error('Permission to save was not given');}
    const buf=await makeBuffer();const w=await fileHandle.createWritable();await w.write(buf);await w.close();
    lastSaved=new Date();trkError='';
  }catch(e){trkError=/lock|busy|modif|NoModification|InvalidState/i.test(e.name+e.message)?'Could not save. If the file is open in Excel, close it and click Save now.':(e.message||'Could not save the tracker.')}
  writing=false;renderTrk();if(dirty)writeTracker();
}
function scheduleWrite(){if(!fileHandle)return;clearTimeout(saveTimer);saveTimer=setTimeout(writeTracker,900)}
async function createTracker(){
  try{
    if(FS){const h=await showSaveFilePicker({suggestedName:TRK_NAME,types:XL_TYPES});fileHandle=h;pendingHandle=null;await idb.set('trk',h);await writeTracker();toast('Tracker created. Every tick now saves to Excel.')}
    else downloadTracker();
  }catch(e){if(e.name!=='AbortError')toast(e.message)}
  renderTrk();
}
async function openTracker(){
  if(!FS){$('#trkFile').click();return}
  try{const [h]=await showOpenFilePicker({types:XL_TYPES,multiple:false});await loadFrom(h)}catch(e){if(e.name!=='AbortError')toast(e.message)}
}
async function loadFrom(h){
  if(h.queryPermission&&(await h.queryPermission({mode:'readwrite'}))!=='granted'){if((await h.requestPermission({mode:'readwrite'}))!=='granted'){toast('Permission needed to use the tracker');return}}
  const f=await h.getFile();applyTracker(await TRACKER.read(ExcelJS,await f.arrayBuffer()));
  fileHandle=h;pendingHandle=null;await idb.set('trk',h);await writeTracker();toast('Connected to '+h.name);renderTrk();
}
async function downloadTracker(){
  try{const blob=new Blob([await makeBuffer()],{type:'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'});const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=TRK_NAME;document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},800);lastSaved=new Date();toast('Tracker downloaded');renderTrk()}
  catch(e){toast(e.message)}
}
async function disconnectTracker(){fileHandle=null;pendingHandle=null;await idb.del('trk');renderTrk();toast('Tracker disconnected. Your file is untouched.')}
$('#trkFile').onchange=async e=>{const f=e.target.files[0];if(!f)return;try{const d=await TRACKER.read(ExcelJS,await f.arrayBuffer());applyTracker(d);if(!(d.blank&&S.generated))toast('Progress loaded from '+f.name);else toast('Starter tracker opened. Tap Download updated tracker to save your plan into it.')}catch(err){toast(err.message||'Not a Mission Map tracker')}e.target.value='';renderTrk()};
function renderTrk(){
  const box=$('#trkBox');if(!box)return;
  const t=lastSaved?lastSaved.toLocaleTimeString('en-IN',{hour:'2-digit',minute:'2-digit'}):'';
  const on=!!fileHandle;let title,sub,btns;
  if(on){title='Connected to '+esc(fileHandle.name);sub='Every tick saves to Excel automatically'+(t?' · synced '+t:'');btns=`<button class="btn sm" data-trk="save">${ic('refresh-cw')}Sync now</button><button class="btn sm" data-trk="off">Disconnect</button>`}
  else if(pendingHandle){title='Reconnect '+esc(pendingHandle.name);sub='One click and your Excel tracker is live again.';btns=`<button class="btn sm xl" data-trk="re">${ic('file-spreadsheet')}Reconnect</button><button class="btn sm" data-trk="off">Forget</button>`}
  else if(FS){title='Connect your Excel tracker';sub='Pick the tracker file that came with this page. From then on, every tick saves into it.';btns=`<button class="btn sm xl" data-trk="open">${ic('file-spreadsheet')}Connect my tracker</button><button class="btn sm" data-trk="new">Create a new one</button>`}
  else{title='Your Excel tracker';sub='Open your tracker file to load progress, then download it again to save.'+(t?' · saved '+t:'');btns=`<button class="btn sm xl" data-trk="open">${ic('upload')}Open tracker</button><button class="btn sm" data-trk="down">${ic('download')}Download updated tracker</button>`}
  if(trkError)sub+=`<div style="color:#B0256A;margin-top:4px;font-weight:700">${esc(trkError)}</div>`;
  box.innerHTML=`<div class="conn ${on?'on':''}"><span class="cnode" title="Mission Map page">${ic('route')}</span><span class="wire"><i></i><i></i><i></i></span><span class="cnode xlnode" title="Excel tracker">${ic('file-spreadsheet')}</span></div>
   <div class="msg"><b>${title}</b><span>${sub}</span></div><div class="row">${btns}</div>`;
  wireTrk();renderTrkView();
  const chip=$('#trkChip');if(chip)chip.innerHTML=on?`<span class="chip teal">${ic('file-spreadsheet')}Excel synced${t?' '+t:''}</span>`:`<span class="chip grey">${ic('file-spreadsheet')}Excel not connected</span>`;
}
function wireTrk(){$$('[data-trk]').forEach(b=>b.onclick=async()=>{const a=b.dataset.trk;
  if(a==='new')createTracker();else if(a==='open')openTracker();else if(a==='down')downloadTracker();else if(a==='save')writeTracker();
  else if(a==='off')disconnectTracker();else if(a==='re'&&pendingHandle){try{await loadFrom(pendingHandle)}catch(e){toast(e.message)}}})}
async function initTracker(){wireTrk();if(FS){const h=await idb.get('trk');if(h&&h.getFile){pendingHandle=h;renderTrk()}}}

/* ---- Tracker on the page: edit everything here, Excel is where it is saved ---- */
let tvOpenB=new Set(),tvFilter='todo';
function tvData(){
  const pl=buildPlan(),wp=weekPlan(),wkOf={};wp.items.forEach(it=>{if(it.k&&wkOf[it.k]==null)wkOf[it.k]=it.wk});
  const fund=Object.fromEntries(pl.funds.map(f=>['f:'+f.id,f]));
  const label=(k,m)=>fund[k]?fund[k].name:taskText(m,k);
  const groups=pl.blocks.map(b=>{const m=b.kind==='fund'?null:pl.ms.find(x=>x.code===b.ref),keys=blockItems(b,pl);
    return {id:b.kind+':'+b.ref,label:b.label,h:Math.round(b.h),tr:blockTrack(b,pl),
      tasks:keys.map(k=>({k,name:label(k,m),h:fund[k]?fund[k].h:null,wk:wkOf[k]}))}});
  const dsa=pl.funds.filter(f=>f.gate==='dsa'&&f.st!=='skip');
  if(dsa.length){const ks=dsa.map(f=>'f:'+f.id),d=ks.filter(done).length,a=addDays(S.prefs.start||todayISO(),0),e=addDays(S.prefs.start||todayISO(),dsa.length*7);
    groups.push({id:'dsa',label:'Weekly DSA practice',h:Math.round(dsa.reduce((x,f)=>x+f.h,0)),tr:{start:a,end:e,pct:d/ks.length,status:d===ks.length?'Done':'Weekly'},
      tasks:dsa.map(f=>({k:'f:'+f.id,name:f.name,h:f.h,wk:f.wk}))})}
  return {pl,groups,tasks:groups.flatMap(g=>g.tasks.map(t=>Object.assign({g:g.label},t)))};
}
function tvChanged(){save();renderPlan(false);renderTrk()}
function renderTrkView(){
  const el=$('#trkView');if(!el)return;el.classList.remove('hide');
  const keep={};$$('#trkView .tvs').forEach((x,i)=>keep[i]=x.scrollTop);
  const {pl,groups,tasks}=tvData(),allK=tasks.map(t=>t.k),nd=allK.filter(done).length,all=allK.length?Math.round(nd/allK.length*100):0;
  const now=new Date(),ws=weekSeries(pl).weeks.map(w=>{const a=new Date(w.start),b=new Date(a.getTime()+7*864e5);
    return Object.assign({},w,{a,planned:Math.round(w.planned+tasks.filter(t=>t.g==='Weekly DSA practice'&&t.wk<=w.n).length),
      week:allK.filter(k=>S.progress[k]&&new Date(S.progress[k])>=a&&new Date(S.progress[k])<b).length})});
  let c=0;ws.forEach(w=>{c+=w.week;w.cum=c});
  const curW=ws.find(w=>now>=w.a&&now-w.a<7*864e5),thisWeek=curW?curW.week:0;
  const live=!!fileHandle,d8=x=>x?fmtShort(new Date(x)):'',pct=x=>Math.round(x*100);
  const stc=s=>({'Done':'ok','Ahead':'ok','On track':'ok','Behind':'bad'}[s]||'');
  const iso=t=>{const d=new Date(t);return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')};
  const ck=k=>`<button class="ck ${done(k)?'on':''}" data-tk="${esc(k)}" aria-pressed="${done(k)}" aria-label="Done">${done(k)?ic('check'):''}</button>`;
  const dt=k=>done(k)?`<input type="date" class="tvd" data-td="${esc(k)}" value="${iso(S.progress[k])}" max="${iso(Date.now())}" aria-label="Done on">`:'<span class="tvm">Not done</span>';
  const stSel=g=>{const p=g.tr.pct,v=p>=1?'done':p>0?'prog':'none';return `<select class="tvsel ${v}" data-bs="${esc(g.id)}" aria-label="Status of ${esc(g.label)}">
    <option value="none" ${v==='none'?'selected':''}>Not started</option><option value="prog" ${v==='prog'?'selected':''}>In progress</option><option value="done" ${v==='done'?'selected':''}>Done</option></select>`};
  const pbar=p=>`<span class="pb"><i style="width:${pct(p)}%"></i></span>${pct(p)}%`;
  const head=`<button class="tvh" id="tvToggle" aria-expanded="${trkOpen}">${ic('file-spreadsheet')}<span><b>My tracker</b><small>${all}% done · ${nd} of ${allK.length} tasks · ${thisWeek} this week · ${live?'saving to '+esc(fileHandle.name):'saved in this browser only'}</small></span><em>${trkOpen?'Close':'Open and edit'}</em>${ic('chevron-down')}</button>`;
  if(!trkOpen){el.innerHTML=head;wireTv();return}
  let body='';
  if(trkTab==='dash'){
    const fs=tasks.filter(t=>t.k.startsWith('f:')),ms=tasks.filter(t=>!t.k.startsWith('f:')),r=a=>a.length?Math.round(a.filter(t=>done(t.k)).length/a.length*100):0;
    const next=tasks.find(t=>!done(t.k)&&!t.k.startsWith('f:'))||tasks.find(t=>!done(t.k));
    body=`<div class="tvt">${[['Overall progress',all+'%'],['Learning tasks',r(fs)+'%'],['Missions',r(ms)+'%'],['Done this week',thisWeek]].map(t=>`<div><b>${t[1]}</b><span>${t[0]}</span></div>`).join('')}</div>
    <div class="tvs"><table><thead><tr><th>Block</th><th>Progress</th><th>Ends</th><th>Status</th><th>Timing</th></tr></thead><tbody>${groups.map(g=>`<tr><td><button class="tvl" data-go="${esc(g.id)}">${esc(g.label)}</button></td><td>${pbar(g.tr.pct)}</td><td>${d8(g.tr.end)}</td><td>${stSel(g)}</td><td><span class="stt ${stc(g.tr.status)}">${esc(g.tr.status)}</span></td></tr>`).join('')}</tbody></table></div>
    ${next?`<p class="tvn"><b>Next up</b> ${ck(next.k)} ${esc(next.name)} <span class="tvm">· ${esc(next.g)}</span></p>`:'<p class="tvn"><b>All done.</b> Time to apply!</p>'}`;
  }else if(trkTab==='plan'){
    body=`<div class="tvs"><table><thead><tr><th>Block</th><th>Starts</th><th>Ends</th><th>Hours</th><th>Progress</th><th>Status</th></tr></thead><tbody>${groups.map(g=>{const o=tvOpenB.has(g.id);
      return `<tr class="gr ${o?'open':''}"><td><button class="tvx" data-ex="${esc(g.id)}" aria-expanded="${o}">${ic('chevron-down')}${esc(g.label)} <span class="tvm">${g.tasks.filter(t=>done(t.k)).length}/${g.tasks.length}</span></button></td><td>${d8(g.tr.start)}</td><td>${d8(g.tr.end)}</td><td>${g.h}</td><td>${pbar(g.tr.pct)}</td><td>${stSel(g)}</td></tr>`+
      (o?g.tasks.map(t=>`<tr class="sub"><td colspan="3"><span class="tvtask">${ck(t.k)}<span>${esc(t.name)}</span></span></td><td>${t.h!=null?Math.round(t.h*10)/10:''}</td><td colspan="2">${dt(t.k)}</td></tr>`).join(''):'')}).join('')}</tbody></table></div>`;
  }else if(trkTab==='tasks'){
    const list=tasks.filter(t=>tvFilter==='all'||(tvFilter==='done')===done(t.k));
    body=`<div class="tvtabs sm">${[['todo','To do'],['done','Done'],['all','All']].map(f=>`<button class="${tvFilter===f[0]?'on':''}" data-tf="${f[0]}">${f[1]} <span>${f[0]==='all'?tasks.length:tasks.filter(t=>(f[0]==='done')===done(t.k)).length}</span></button>`).join('')}</div>
    <div class="tvs"><table><thead><tr><th></th><th>Task</th><th>Block</th><th>Week</th><th>Done on</th></tr></thead><tbody>${list.map(t=>`<tr><td>${ck(t.k)}</td><td>${esc(t.name)}</td><td class="tvm">${esc(t.g)}</td><td>${t.wk||''}</td><td>${dt(t.k)}</td></tr>`).join('')||'<tr><td colspan="5" class="tvm">Nothing here.</td></tr>'}</tbody></table></div>`;
  }else{
    body=`<div class="tvs"><table><thead><tr><th>Week</th><th>Starts</th><th>Planned so far</th><th>Done this week</th><th>Done so far</th><th>Gap</th><th>Status</th></tr></thead><tbody>${ws.map(w=>{const fut=w.a>now,cur=w===curW,gap=Math.round(w.cum-w.planned);
      return `<tr class="${cur?'cur':''}"><td>${w.n}${cur?' <small>now</small>':''}</td><td>${d8(w.start)}</td><td>${w.planned}</td><td>${fut?'':w.week}</td><td>${fut?'':w.cum}</td><td>${fut?'':(gap>0?'+':'')+gap}</td><td>${fut?'':`<span class="stt ${gap>=0?'ok':'bad'}">${gap>=0?'On track':'Behind'}</span>`}</td></tr>`}).join('')}</tbody></table></div>`;
  }
  el.innerHTML=head+`<div class="tvb"><div class="tvtabs" role="tablist">${[['dash','Dashboard'],['plan','Plan'],['tasks','Tasks'],['weekly','Weekly']].map(t=>`<button role="tab" class="${trkTab===t[0]?'on':''}" data-tv="${t[0]}">${t[1]}</button>`).join('')}</div>${body}
    <p class="tvf">${ic(live?'check':'info')} ${live?'Edit anything here. Every change saves to your Excel tracker.':'Edit anything here. It is saved in this browser. Connect your Excel tracker above to keep it safe.'}</p></div>`;
  $$('#trkView .tvs').forEach((x,i)=>{if(keep[i])x.scrollTop=keep[i]});
  wireTv();
}
function tvSetBlock(id,mode){const g=tvData().groups.find(x=>x.id===id);if(!g)return;const t=Date.now();
  if(mode==='done')g.tasks.forEach(x=>{if(!S.progress[x.k])S.progress[x.k]=t});
  else if(mode==='none'){if(g.tasks.some(x=>done(x.k))&&!confirmClear(g))return;g.tasks.forEach(x=>delete S.progress[x.k])}
  else{tvOpenB.add(id);trkTab='plan'}
  tvChanged()}
function confirmClear(g){const n=g.tasks.filter(x=>done(x.k)).length;return n<=1||window.confirm(`Clear ${n} done tasks in ${g.label}?`)}
function wireTv(){
  const t=$('#tvToggle');if(t)t.onclick=()=>{trkOpen=!trkOpen;renderTrkView()};
  $$('#trkView [data-tv]').forEach(b=>b.onclick=()=>{trkTab=b.dataset.tv;renderTrkView()});
  $$('#trkView [data-tf]').forEach(b=>b.onclick=()=>{tvFilter=b.dataset.tf;renderTrkView()});
  $$('#trkView [data-ex]').forEach(b=>b.onclick=()=>{const id=b.dataset.ex;tvOpenB.has(id)?tvOpenB.delete(id):tvOpenB.add(id);renderTrkView()});
  $$('#trkView [data-go]').forEach(b=>b.onclick=()=>{tvOpenB.add(b.dataset.go);trkTab='plan';renderTrkView()});
  $$('#trkView [data-tk]').forEach(b=>b.onclick=()=>{const k=b.dataset.tk;if(S.progress[k])delete S.progress[k];else S.progress[k]=Date.now();tvChanged()});
  $$('#trkView [data-td]').forEach(i=>i.onchange=()=>{if(!i.value)return;const d=new Date(i.value+'T12:00:00');if(isNaN(d)||d>new Date())return;S.progress[i.dataset.td]=d.getTime();tvChanged()});
  $$('#trkView [data-bs]').forEach(s=>s.onchange=()=>tvSetBlock(s.dataset.bs,s.value));
}
