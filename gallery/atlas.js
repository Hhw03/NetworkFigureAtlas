'use strict';
const isPublic=typeof libraryPath!=='undefined';
const $=sel=>document.querySelector(sel), $$=sel=>[...document.querySelectorAll(sel)];
const lines={
heart:'M20.8 4.9a5.55 5.55 0 0 0-7.9 0L12 6l-1-1.1a5.55 5.55 0 1 0-7.85 7.86L12 21.3l8.8-8.54a5.55 5.55 0 0 0 0-7.86Z',
search:'M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 1 1 15 0ZM16 16l5 5',
export:'M12 3v12m-5-5 5 5 5-5M3.5 15.5v3a2 2 0 0 0 2 2h13a2 2 0 0 0 2-2v-3',
help:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M9 9a3 3 0 1 1 4 2.85Q12 12.2 12 14M12 17h.01',
grid:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
dense:'M3 3h4v4H3zM10 3h4v4h-4zM17 3h4v4h-4zM3 10h4v4H3zM10 10h4v4h-4zM17 10h4v4h-4zM3 17h4v4H3zM10 17h4v4h-4zM17 17h4v4h-4z',
down:'M6 9l6 6 6-6',left:'M15 5l-7 7 7 7',right:'M9 5l7 7-7 7',x:'M6 6l12 12M18 6 6 18',
minus:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M7 12h10',link:'M10 14a5 5 0 0 0 7 0l3-3a5 5 0 0 0-7-7l-2 2M14 10a5 5 0 0 0-7 0l-3 3a5 5 0 1 0 7 7l2-2'};
const ic=k=>'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+lines[k]+'"/></svg>';
const esc=str=>String(str??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'","&#39;");
const btn=(k,t,id)=>'<button class="icon" id="'+id+'" title="'+t+'" aria-label="'+t+'">'+ic(k)+'</button>';
$$('i[data-icon]').forEach(e=>e.innerHTML=ic(e.dataset.icon));
const topics={'全部':null,'网络结构':/结构|拓扑|中心性|高阶|社团|几何|空间|模体|网络嵌入|地图|弦图/,'网络动力学':/渗流|传播|动力学|同步|演化|瓦解|游走|相变|级联|重整化|控制|时序/,'相变与标度':/相变|相图|分岔|标度|尺寸|临界|坍缩|双对数|理论与模拟/,'导航与检索':/导航|贪心|最短路|近邻|检索|路径|图索引|QPS/,'网络推断':/反演|链路|预测|推断|重构|重建|恢复|异常|嵌入/,'算法评测':/评估|误差棒|算法|性能|消融|召回|开销|敏感|对比|精度|配对|鲁棒|ROC|收敛|置信区间/};
const byid=new Map(DATA.map(x=>[x.id,x])),venues=['Nature Communications','Communications Physics','PRL','PRE','PNAS','TKDE','TPAMI','KDD','VLDB'];
// Keep the citation index intact. Only real previews and runnable examples belong in a grid.
const failedImages=new Set();
const hasPreview=r=>!isPublic||!!r.file||!!r.asset&&!r.excluded&&!failedImages.has(r.id);
const numbers=n=>n.toLocaleString('en-US');
function previewStats(){
 const counts=Object.create(null),papers=new Set();
 let total=0,manual=0,recent=0;
 for(const r of DATA){
  if(r.file||!hasPreview(r))continue;
  counts[r.venue]=(counts[r.venue]||0)+1;
  papers.add(r.doi);total++;
  if(r.batch==='1.2')recent++;
  if(r.curation==='人工选图')manual++
 }
 return {counts,papers:papers.size,total,manual,recent}
}
const initialCounts=previewStats().counts;
venues.push(...Object.keys(initialCounts).filter(v=>!venues.includes(v)).sort((a,b)=>initialCounts[b]-initialCounts[a]||a.localeCompare(b)));

const label=v=>({TKDE:'IEEE TKDE',TPAMI:'IEEE TPAMI',VLDB:'PVLDB'}[v]||v);
const slot='figure-atlas.networks.v01',detail=$('#detail'),pop=$('#popup'),query=$('#query');
let canStore=true,tab='gallery',topic='全部',venue='',pick='',big=false,limit=24,results=[],current=0,openList=[],timer;
// Collections are private to this browser. Importing a v1.0 backup merges into the active project.
const storageKey='network-figure-atlas.collections.v2';
const blankProject=name=>({name,items:{},subject:'',dataName:'',venue:'',palette:''});
let book={current:0,projects:[blankProject('我的论文')],records:[]};
try{
 const old=localStorage.getItem(storageKey);
 if(old)book=JSON.parse(old);
 else {
  const base=book.projects[0].items;
  Object.assign(base,JSON.parse(localStorage.getItem(slot)||'{}'));
  for(const id of JSON.parse(localStorage.getItem('nfa.picks')||'[]')){
   if(byid.has(id)&&!base[id])base[id]={vote:'like',note:'',reasons:[]}
  }
 }
}catch{canStore=false}
const active=()=>book.projects[book.current];
let prefs=active().items,subject=active().subject,dataName=active().dataName,chosenVenue=active().venue,scheme=active().palette||'';
const timeLabel=t=>new Date(t).toLocaleString('zh-CN',{month:'numeric',day:'numeric',hour:'2-digit',minute:'2-digit'});
function persist(){
 Object.assign(active(),{subject,dataName,venue:chosenVenue,palette:scheme,items:prefs});
 try{localStorage.setItem(storageKey,JSON.stringify(book));canStore=true}
 catch{canStore=false;notify('浏览器空间不足或未授权，请导出本次偏好')}
}
function setCurrent(i){
 book.current=i;const a=active();prefs=a.items;subject=a.subject;dataName=a.dataName;
 chosenVenue=a.venue;scheme=a.palette||'';persist();pop.close();reset(tab==='studio'?'studio':'likes')
}
function shelf(){
 const fav=tab==='likes',el=$('#shelf');
 const projects=book.projects.map((p,i)=>'<option value="'+i+'" '+(i===book.current?'selected':'')+'>'+esc(p.name)+'</option>').join('');
 el.innerHTML='<label class="choose"><select id="project" aria-label="当前论文收藏夹">'+projects+'</select><i>'+ic('down')+'</i></label><button id="start" title="新建论文收藏夹">＋ 新论文</button>'+
 (fav?'<button id="rename">重命名</button><button id="clearLikes" '+(voted('like').length?'':'disabled')+'>一键取消收藏</button>':'')+
 '<button id="styleButton">'+esc(chosenVenue?label(chosenVenue):'期刊画法')+'</button><button id="colorButton">'+esc(scheme?palettes[scheme].name:'配色')+'</button>'+
 '<button id="seeLog">收藏记录'+(book.records.length?' · '+book.records.length:'')+'</button>';
 $('#project').onchange=e=>setCurrent(+e.target.value);
 $('#start').onclick=()=>nameProject(false);
 if(fav){$('#rename').onclick=()=>nameProject(true);$('#clearLikes').onclick=clearAll}
 $('#seeLog').onclick=showLog;$('#styleButton').onclick=styleBox;$('#colorButton').onclick=colourBox
}
function nameProject(rename){
 popup(rename?'重命名收藏夹':'新建论文收藏夹','<form><label class="field">论文或项目名<input id="projectTitle" required maxlength="90" placeholder="例如，链路预测 Fig. 2" value="'+esc(rename?active().name:'')+'"></label><p class="hint">每篇论文的选图、备注、期刊和提示词分别保存。</p><button class="primary">'+(rename?'保存':'创建并切换')+'</button></form>');
 $('#projectTitle').focus();$('#projectTitle').select();
 $('#popup form').onsubmit=e=>{
  e.preventDefault();const v=$('#projectTitle').value.trim();if(!v)return;
  if(rename){active().name=v;persist();pop.close();shelf();return}
  book.projects.push(blankProject(v));setCurrent(book.projects.length-1);if(tab!=='studio')reset('gallery')
 }
}
function remember(rows,why,content=''){
 const selected=rows||voted('like');
 const saved=selected.map(r=>({id:r.id,...get(r.id),vote:'like'}));
 const record={when:Date.now(),choices:structuredClone(active().choices||[]),why,project:active().name,subject,dataName,venue:chosenVenue,scheme,items:saved,content};
 if(why==='复制'&&content&&book.records[0]?.content===content&&book.records[0].project===record.project){
  book.records[0].when=record.when
 }else book.records.unshift(record);
 persist();shelf()
}
function clearAll(){
 const rows=voted('like');if(!rows.length)return;
 remember(rows,'清空前');
 rows.forEach(r=>{prefs[r.id]={...get(r.id),vote:''};if(!prefs[r.id].note&&!prefs[r.id].variant&&!prefs[r.id].reasons.length)delete prefs[r.id]});
 persist();reset('likes');notify('已取消本篇收藏，可在收藏记录恢复')
}
function sourceGroups(rows){
 const m=new Map();
 for(const r of rows){const k=r.doi||'templates';if(!m.has(k))m.set(k,[]);m.get(k).push(r)}
 return [...m.values()]
}
function showLog(){
 const records=book.records;
 popup('收藏记录','<p class="small">复制提示词或一键取消收藏时自动保存。恢复时另建收藏夹，保留当前论文的选择。</p><input type="search" id="findLog" placeholder="查找论文名、图号、DOI 或项目" aria-label="查找记录"><div id="history"></div>');
 const redraw=()=>{
 const q=$('#findLog').value.trim().toLowerCase();
 $('#history').innerHTML=records.map((h,i)=>{
  const rows=h.items.map(x=>byid.get(x.id)).filter(Boolean);
  if(q&&![h.project,h.subject,h.dataName,h.venue,...rows.flatMap(r=>[r.paper,r.id,r.doi,r.title])].join(' ').toLowerCase().includes(q))return '';
  const refs=sourceGroups(rows).map(g=>{
   const r=g[0];return '<div class="refTitle">'+(r.file?'Python 模板':external(r.url,esc(r.paper)))+'</div><div class="hint">'+(r.doi?esc(label(r.venue))+' · '+esc(r.year)+' · '+esc(r.doi)+'<br>':'')+g.map(x=>x.file?esc(x.id+' '+x.title):external(x.source,esc('Fig. '+x.fig+' · '+x.id))).join('　')+'</div>'
  }).join('');
  return '<article class="entry"><div class="hint">'+timeLabel(h.when)+' · '+esc(h.why)+' · '+rows.length+' 张</div><h3>'+esc(h.project)+'</h3><div class="small">'+esc([h.subject,h.dataName,h.venue].filter(Boolean).join(' · '))+'</div>'+refs+'<div class="actions"><button class="neutral" data-restore="'+i+'">恢复为新收藏夹</button>'+(h.content?'<button data-recopy="'+i+'">再复制</button>':'')+'<button data-forget="'+i+'">删除记录</button></div></article>'
 }).join('')||'<p class="small">'+(q?'没有找到这次选图。':'还没有记录。可以先去图库选几张图。')+'</p>'
 };
 $('#findLog').oninput=redraw;redraw();
 $('#history').onclick=async e=>{
  const k=e.target.closest('button')?.dataset;if(!k)return;
  if(k.restore!==undefined){
   const h=records[+k.restore],p=blankProject(h.project+' · '+timeLabel(h.when));
   Object.assign(p,{choices:structuredClone(h.choices||[]),subject:h.subject,dataName:h.dataName,venue:h.venue,palette:h.scheme||''});
   for(const {id,...v} of h.items)if(byid.has(id))p.items[id]=v;
   book.projects.push(p);setCurrent(book.projects.length-1)
  }else if(k.recopy!==undefined){
   const t=records[+k.recopy].content;
   try{await navigator.clipboard.writeText(t);e.target.textContent='已复制'}catch{popup('复制这次的提示词','<textarea id="promptText" readonly>'+esc(t)+'</textarea>');$('#promptText').select()}
  }else if(k.forget!==undefined){
   if(e.target.textContent!=='确认删除'){e.target.textContent='确认删除';return}
   records.splice(+k.forget,1);persist();redraw();shelf()
  }
 }
}
function groupedCards(){
 let i=0;
 return sourceGroups(results.slice(0,limit)).map(g=>{
  const r=g[0];
  return '<section class="paperGroup"><h3>'+(r.file?'Python 模板':external(r.url,esc(r.paper)))+'</h3>'+(r.file?'':'<p class="hint">'+esc(label(r.venue))+'　'+r.year+'　'+esc(r.doi)+'　'+g.map(x=>external(x.source,'Fig. '+esc(x.fig))).join('　')+'</p>')+'</section>'+g.map(r=>card(r,i++)).join('')
 }).join('')
}
function guideBody(k){
 const d=profiles[k];
 if(!d)return '<p class="small">根据本次数据和选图确定构图。</p>';
 const versions=Object.entries(d.versions).map(([v,b])=>esc(v)+' '+b.papers+' 篇 / '+b.figures+' 图').join('，');
 const layout=typeof studio!=='undefined'?studio.venue(k):'';
 return layout+'<h3>'+esc(d.focus)+'</h3><p class="small">'+esc(d.observation)+'</p><p class="small">'+esc(d.advice)+'</p>'+
 '<div class="chips">'+d.anchors.map(id=>{
  const r=byid.get(id),direct=r&&!hasPreview(r);
  return '<a class="neutral" rel="noopener noreferrer" href="'+esc(direct?r.source:'#'+id)+'" target="_blank">'+esc(id)+(direct?' · 原文':'')+'</a>'
 }).join('')+'</div>'+
 '<hr><p class="hint">'+versions+'。图幅宽高比中位数 '+d.width_height.toFixed(2)+'，着色像素占比中位数 '+d.chroma_pct.toFixed(1)+'%。先对每篇论文取中位数，再对论文取中位数。图型、选样和裁切会影响结果。这些是样本观察，不是期刊规范。</p>'
}
function styleBox(){
 const names=Object.keys(profiles).sort((x,y)=>Number(!!profiles[y].anchors.length)-Number(!!profiles[x].anchors.length));
 popup('期刊画法','<p class="small">16 组读图笔记，181 种来源的样本统计。选择后会写入当前论文的提示词。</p>'+
 select(names.map(k=>[k,label(k)+' · '+profiles[k].papers+' 篇']),'按数据自动选择',chosenVenue||venue||'Nature Communications','pickStyle')+
 '<div id="guide"></div><div class="actions"><button class="primary" id="useStyle">用于这篇论文</button><button class="neutral" id="seeVenue">浏览该来源</button><button id="unsetStyle">恢复自动</button></div>');
 const sel=$('#pickStyle');
 const update=()=>{$('#guide').innerHTML=guideBody(sel.value);$('#seeVenue').hidden=!previewStats().counts[sel.value]};
 sel.onchange=update;update();
 $('#useStyle').onclick=()=>{chosenVenue=sel.value;persist();pop.close();shelf();if(tab==='studio')draw()};
 $('#unsetStyle').onclick=()=>{chosenVenue='';persist();pop.close();shelf();if(tab==='studio')draw()};
 $('#seeVenue').onclick=()=>{const v=sel.value;pop.close();reset('gallery');if(v){venue=v;bar();filter()}}
}
function colourBox(){
 popup('配色','<p class="small">按颜色表示的量来选。同一颜色在各面板中保持同一含义。</p>'+Object.entries(palettes).map(([k,v])=>
 '<button class="palette '+(scheme===k?'picked':'')+'" data-palette="'+k+'"><span class="swatch">'+v.hex.map(c=>'<i style="background:'+c+'"></i>').join('')+'</span><b>'+esc(v.name)+'</b><span>'+esc(v.how)+'</span></button>').join('')+'<div class="actions"><button id="resetColor" class="neutral">按数据自动选色</button></div><p class="hint">色相来自样图观察，色值按用途重新调整。选中的配色会一同复制给 Codex。</p>');
 const choose=k=>{scheme=k;persist();pop.close();shelf();if(tab==='studio')draw()};
 $$('.palette').forEach(b=>b.onclick=()=>choose(b.dataset.palette));
 $('#resetColor').onclick=()=>choose('')
}
function still(r){
 const n=Number(r.id.slice(1))-1;
 return '<span class="demoThumb" role="img" aria-label="'+esc(r.title)+'" style="background-image:url(gallery/t'+Math.floor(n/10)+'.webp);background-position:'+(n%2)*100+'% '+(Math.floor(n%10/2)*25)+'%"></span>'
}
function thumb(r,i){
 if(isPublic&&r.file)return still(r);
 if(!isPublic&&r.sprite!==undefined)return sprite(r);
 return '<img referrerpolicy="no-referrer" decoding="async" loading="'+(i<6?'eager':'lazy')+'" data-ref="'+r.id+'" src="'+esc(isPublic?r.asset:'img/'+r.image)+'" alt="'+esc(r.title)+'">'
}
function display(r){
 if(isPublic&&r.file)return still(r);
 return '<img referrerpolicy="no-referrer" data-ref="'+r.id+'" src="'+esc(isPublic?r.asset:mainPic(r))+'" alt="'+esc(r.title)+'">'
}
// Skip broken thumbnails for this page visit only. Never replace them with a title card.
let refreshPending=false;
document.addEventListener('error',e=>{
 const img=e.target;
 if(!(img instanceof HTMLImageElement)||!img.dataset.ref||!img.isConnected)return;
 const r=byid.get(img.dataset.ref);if(!r||r.file)return;
 if(!isPublic){if(r.sprite!==undefined)img.replaceWith(spriteNode(r));return}
 failedImages.add(r.id);
 const card=img.closest('.card');
 if(card){
  card.remove();
  // Bound automatic backfilling if the entire image host is unreachable.
  if(failedImages.size>12)limit=Math.max(0,limit-1)
 }
 if(detail.open){
  const selected=openList[current];
  if(selected.id===r.id){detail.close();notify('图片暂时无法加载，已跳过')}
  else{openList=openList.filter(hasPreview);current=openList.indexOf(selected)}
 }
 if(!refreshPending){
  refreshPending=true;
  requestAnimationFrame(()=>{refreshPending=false;bar();draw()})
 }
},true);
const bundles=new Map();
async function unpack(blob){
 if(typeof DecompressionStream==='undefined')throw Error('需要支持 gzip 的浏览器');
 const bytes=new Uint8Array(await blob.arrayBuffer());
 if(bytes[0]===123)return JSON.parse(new TextDecoder().decode(bytes));
 return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).json()
}
async function resources(r){
 if(!bundles.has(r.id)){
  const task=(async()=>{
   const [map,table]=await Promise.all([fetch('gallery/cases/index.json').then(r=>r.json()),fetch(libraryPath+'assets/data-'+String(r.group).padStart(2,'0')+'.json.gz').then(r=>r.blob()).then(unpack)]);
   const [path,start,len]=map[r.id];
   const res=await fetch('gallery/'+path);
   if(!res.ok)throw Error('unavailable');
   let blob=await res.blob();
   if(blob.size<start+len){
    const tail=await fetch('gallery/'+path.replace(/\.bin$/,'.part'));
    if(!tail.ok)throw Error('incomplete bundle');
    blob=new Blob([blob,await tail.blob()])
   }
   const pack=await unpack(blob.slice(start,start+len));
   return {pack,table}
  })();
  bundles.set(r.id,task);
  if(bundles.size>6)bundles.delete(bundles.keys().next().value);
 }
 return bundles.get(r.id)
}
async function currentRecipe(r) {
 const response=await fetch(libraryPath+'scripts/'+r.module+'.py?v='+release);
 if(!response.ok)throw Error('missing recipe');
 const body=await response.text();
 const source=studioRules.templateTail.replace('__TEMPLATE__',JSON.stringify(r.id)).replace('__FIELDS__',JSON.stringify(r.fields));
 return '# '+r.id+' · '+r.title+'\n# '+r.desc.replace(/[\r\n]/g,' ')+'\n'+body+'\n'+source;
}
function publicSample(r,v){
 const node=$('.art'),box=$('#sampleFiles'),hint=$('#run');
 hint.textContent='加载示例…';
 resources(r).then(({pack,table})=>{
  if(!node.isConnected)return;
  function showCase(){
   node.innerHTML='<img src="data:image/webp;base64,'+pack[v.value]+'" alt="'+esc(r.title)+'">';
   hint.textContent='python '+r.id+'.py '+r.id+'_'+v.value+'.csv plot  ·  原示例保留原排版，下载代码采用新版字体和轴宽。';
  }
  showCase();
  v.onchange=()=>{set(r.id,{variant:Number(v.value)});showCase()};
  box.innerHTML='<button class="neutral" data-ext="py">Python 源码</button><button class="neutral" data-ext="csv">当前 CSV</button><button class="neutral" data-ext="svg">原示例 SVG</button><button class="neutral" data-ext="pdf">原示例 PDF</button>';
  box.onclick=async e=>{
   const ext=e.target.dataset.ext;if(!ext)return;
   if(ext==='py'){
    try{out(r.id+'.py',await currentRecipe(r),'text/x-python;charset=utf-8')}
    catch{notify('无法读取当前 Python 模板，请检查网络后重试。')}
    return
   }
   if(ext==='csv'){const stem=r.id+'_'+v.value;out(stem+'.csv',table[stem],'text/csv');return}
   out(r.id+'.'+ext,Uint8Array.from(atob(pack[ext]),c=>c.charCodeAt(0)),{py:'text/plain',pdf:'application/pdf',svg:'image/svg+xml'}[ext])
  }
 }).catch(()=>{bundles.delete(r.id);hint.textContent='示例暂时未能加载。下载项目后可本地运行。';box.innerHTML=external(projectHome,'查看项目')})
}
function downloadIndex(k){
 const figures=DATA.filter(r=>r.key),papers=[...new Map(figures.map(r=>[r.key,r])).values()];
 if(k==='bib'){out('references.bib',Object.values(BIB).join('\n'),'application/x-bibtex');return}
 let rows=figures,cols='id venue year paper authors doi fig version sourceID page source asset_page asset excluded url license license_url license_evidence usage cites checked indexed'.split(' ');
 if(k==='papers'){rows=papers;cols='venue sourceVenue year paper authors doi url cites indexed checked'.split(' ')}
 if(k==='venues'){cols=['venue','papers','figures','width_height','ink_pct','chroma_pct'];rows=Object.entries(profiles).map(([venue,x])=>({venue,...x}))}
 const cell=v=>{let s=String(v??'');if(/^[=+@\-\t\r]/.test(s))s="'"+s;return '"'+s.replaceAll('"','""')+'"'};
 out(k+'.csv','\ufeff'+[cols.join(','),...rows.map(r=>cols.map(c=>cell(r[c])).join(','))].join('\r\n'),'text/csv;charset=utf-8')
}

function get(id){return prefs[id]??{vote:'',reasons:[],note:''}}
function voted(v){return DATA.filter(r=>get(r.id).vote===v)}
function counts(){$('#nlikes').textContent=voted('like').length}
function notify(msg){let t=$('#toast');t.textContent=msg;t.className='show';clearTimeout(timer);timer=setTimeout(()=>t.className='',2300)}
function set(id,value){
  prefs[id]={...get(id),...value};const r=get(id);
  if(!r.vote&&!r.reasons.length&&!r.note.trim()&&!r.variant)delete prefs[id];
  persist()
  counts();
}
function changeVote(id,v){
  const active=get(id).vote===v;set(id,{vote:active?'':v});
  if(detail.open){updateButtons();return}
  if(pick||tab==='likes'){if(tab==='likes')bar();draw();return}
  const b=$('[data-like="'+id+'"]');b.classList.toggle('chosen',!active);b.setAttribute('aria-pressed',!active); b.title=active?'喜欢':'取消喜欢';b.closest('article').querySelector('.rejected')?.remove()
}
function select(opt,def,val,id){return '<label class="choose"><select aria-label="'+def+'" id="'+id+'" class="'+(val?'active':'')+'"><option value="">'+def+'</option>'+opt.map(([v,name])=>'<option value="'+esc(v)+'" '+(v===val?'selected':'')+'>'+esc(name)+'</option>').join('')+'</select><i>'+ic('down')+'</i></label>'}
function bar(){
  shelf();
  document.body.classList.toggle('studying',tab==='studio');
  if($('#studio'))$('#studio').hidden=tab!=='studio';
  const temp=tab==='templates',fav=tab==='likes',likedCounts=Object.create(null);if(fav)for(const r of voted('like'))likedCounts[r.venue]=(likedCounts[r.venue]||0)+1;
  const stats=previewStats(),countsByVenue=stats.counts;
  const sources=(fav?[...new Set([...venues,...Object.keys(likedCounts),'Python'])]:venues).filter(v=>(fav?likedCounts:countsByVenue)[v]||v===venue);
  $$('nav button').forEach(b=>b.classList.toggle('on',b.dataset.tab===tab));
  $('#heading').textContent=temp?'Python 绘图模板':fav?'我的收藏':'复杂网络绘图参考库';
  $('#sub').innerHTML=temp?'<b>100</b> 个模板　·　<b>500</b> 组合成示例　·　Python / CSV / SVG / PDF':fav?'按来源论文归类。只会复制当前收藏夹中的图。':'<b>'+numbers(stats.total)+'</b> 张图　·　<b>'+numbers(stats.papers)+'</b> 篇论文　·　点喜欢后复制给 Codex';
  $('#topics').innerHTML=Object.keys(topics).filter(k=>!temp||k==='全部'||DATA.some(r=>r.file&&match(r,k))).map(k=>'<button class="'+(k===topic?'on':'')+'" data-topic="'+k+'">'+k+'</button>').join('');
  $('#source').innerHTML=temp?'':select(sources.map(v=>[v,label(v)+'  ('+((fav?likedCounts:countsByVenue)[v]||0)+')']),'全部来源',venue,'sourceVal');
  $('#pick').innerHTML=fav?'':select([...(temp?[]:[...(stats.recent?[['recent','本次新增 '+stats.recent]]:[]),['manual','人工精选 '+stats.manual],['auto','扩展图选 '+(stats.total-stats.manual)]]),['new','未选择'],['like','喜欢'],['reject','不喜欢'],['note','已写备注']],'偏好筛选',pick,'pickVal');
  function fit(){let s=$('#sourceVal');if(s){s.style.width=venue?'auto':'108px'}}
  fit();
  if($('#sourceVal'))$('#sourceVal').onchange=e=>{venue=e.target.value;e.target.classList.toggle('active',!!venue);fit();saveFilter();filter()};
  if($('#pickVal'))$('#pickVal').onchange=e=>{pick=e.target.value;e.target.classList.toggle('active',!!pick);saveFilter();filter()};
  $('#layout').innerHTML=ic(big?'dense':'grid');
  $('#topics').onclick=e=>{if(e.target.dataset.topic){topic=e.target.dataset.topic;$$('#topics button').forEach(b=>b.classList.toggle('on',b===e.target));filter()}}
}
function text(r){return [r.title,...r.tags].join(' ')}
function match(r,k){return !topics[k]||topics[k].test(text(r))}
function reset(t,origin='',selection=''){
 tab=t;topic='全部';query.value='';pick=selection;venue=origin;
 bar();filter();window.scrollTo(0,0)
}
function galleryHash(){
 if(tab!=='gallery')return '#'+tab;
 if(venue)return '#venue='+encodeURIComponent(venue);
 return pick==='recent'?'#recent':''
}
function saveFilter(){
 history.replaceState(null,'',location.pathname+location.search+galleryHash())
}
function filter(){limit=24;draw()}
function metadata(r){return '<div class="meta"><span class="name">'+esc(label(r.venue))+'</span><em>·</em><span>'+(r.file?'合成示例':r.year)+'</span><em>·</em><span>'+(r.file?r.id:'Fig. '+esc(r.fig))+'</span></div>'}
function card(r,i){
 let v=get(r.id).vote,yes=v==='like',title=esc(r.title);
 return '<article class="card"><button class="preview" data-open="'+i+'" aria-label="放大 '+title+'">'+thumb(r,i)
+(v==='reject'?'<span class="rejected">已标记不喜欢</span>':'')+'</button><div class="caption"><button class="info" data-open="'+i+'" title="'+esc(r.paper||r.title)+'"><strong>'+title+'</strong>'+(r.file?'':'<span class="small-fig">'+esc(r.paper)+'</span>')+metadata(r)+'</button><button class="heart '+(yes?'chosen':'')+'" data-like="'+r.id+'" aria-pressed="'+yes+'" aria-label="喜欢 '+title+'" title="'+(yes?'取消喜欢':'喜欢')+'">'+ic('heart')+'</button></div></article>'
}
// Previously saved papers without previews stay accessible as links outside the image grid.
function savedSources(rows){
 popup('已收藏的原文链接',rows.map(r=>'<div class="entry">'+external(r.source,esc(r.paper+' · Fig. '+r.fig))+
 '<p class="hint">'+esc(r.id+' · '+r.doi)+'</p><button class="neutral" data-unlike="'+r.id+'">取消收藏</button></div>').join(''));
 $$('[data-unlike]').forEach(b=>b.onclick=()=>{set(b.dataset.unlike,{vote:''});pop.close();bar();draw()})
}
function draw(){
 counts(); if(tab==='studio'){results=[];studio.render();return}
 if(tab==='likes')shelf();const term=query.value.trim().toLowerCase(),fav=tab==='likes';
 const matches=DATA.filter(r=>{
 if(fav?get(r.id).vote!=='like':!!r.file!==(tab==='templates'))return false;
 if(venue&&venue!==r.venue||!match(r,topic))return false;
 if(pick==='recent'&&r.batch!=='1.2')return false;
 if(pick==='manual'&&r.curation!=='人工选图'||pick==='auto'&&r.curation!=='规则筛选')return false;let v=get(r.id);if(pick==='new'&&v.vote||pick==='note'&&!v.note||(pick==='like'||pick==='reject')&&v.vote!==pick)return false;
 let s=[text(r),r.id,r.paper,r.sourceTitle,r.authors,r.venue,label(r.venue),r.sourceVenue,r.year,r.doi,v.note,...v.reasons,r.desc,r.category,r.license,...(r.scenarios||[])].join(' ').toLowerCase();
 return !term||term.split(/\s+/).every(w=>s.includes(w))
 });
 const links=fav?matches.filter(r=>!hasPreview(r)):[];
 const broken=matches.some(r=>failedImages.has(r.id));
 results=matches.filter(hasPreview);
 const state=!!(pick||term||venue||topic!=='全部');
 $('#status').innerHTML=state||fav?'<span>'+(results.length+links.length)+' 项</span>'+(state?'<button id="reset">清除筛选</button>':'')+(fav?'<button id="manage">导出与导入</button>':''):'';
 if(links.length){
  $('#status').innerHTML+='<button id="savedLinks">原文链接 ('+links.length+')</button>';
  $('#savedLinks').onclick=()=>savedSources(links)
 }
 if($('#reset'))$('#reset').onclick=()=>{reset(tab);saveFilter()};if($('#manage'))$('#manage').onclick=exportDialog;
 if(fav)results=sourceGroups(results).flat();
 $('#list').innerHTML=(fav?groupedCards():results.slice(0,limit).map(card).join(''))||'<div class="blank"><h2>'+(state?'没有匹配的图':'还没有喜欢的图')+'</h2><p>'+(state?'换个关键词，或放宽筛选条件。':'点击图卡上的爱心，喜欢的图就会出现在这里。')+'</p><button class="primary" id="again">'+(state?'清除筛选':'浏览图库')+'</button></div>';
 if((!results.length||!limit)&&broken){
  $('#list').innerHTML='<div class="blank"><h2>图片暂时无法加载</h2><button class="neutral" id="retryImages">重新加载</button></div>';
  $('#retryImages').onclick=()=>{failedImages.clear();bar();filter()}
 }else if(!results.length&&links.length)$('#list').innerHTML='';
 if($('#again'))$('#again').onclick=()=>reset(state?tab:'gallery');
 $('#next').innerHTML=results.length>limit?'<button class="neutral" id="more">查看更多　'+limit+' / '+results.length+'</button>':'';
 if($('#more'))$('#more').onclick=()=>{limit+=24;draw()}
}
$('#list').onclick=e=>{
 const b=e.target.closest('button');if(!b)return;
 if(b.dataset.like)changeVote(b.dataset.like,'like');
 if(b.dataset.open!==undefined){
  const selected=results[Number(b.dataset.open)];openList=results.filter(hasPreview);
  const index=openList.indexOf(selected);if(index>=0)show(index)
 }
};
$$('[data-tab]').forEach(b=>b.onclick=()=>{history.replaceState(null,'',location.pathname+location.search+'#'+b.dataset.tab);if(b.dataset.tab==='studio')studio.key='links';reset(b.dataset.tab)});
$('#brand').onclick=()=>{reset('gallery');saveFilter()};$('#top').onclick=()=>window.scrollTo({top:0,behavior:'smooth'});query.oninput=filter;
$('#layout').onclick=()=>{big=!big;$('#list').classList.toggle('large',big);$('#layout').innerHTML=ic(big?'dense':'grid')};


const external=(href,name)=>'<a href="'+esc(href)+'" target="_blank" rel="noopener noreferrer">'+name+ic('link')+'</a>';
const dl=(href,name)=>'<a class="neutral" href="'+href+'" download>'+name+'</a>';
function out(name,data,type='application/json'){
 const u=URL.createObjectURL(new Blob([data],{type}));const a=document.createElement('a');a.href=u;a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),5000)
}
function infoPanel(r){
 if(r.file){
 if(isPublic)return '<p class="small">'+esc(r.desc)+'</p><h3>切换合成数据</h3><select id="sample" aria-label="示例场景">'+r.scenarios.map((s,i)=>'<option value="'+(i+1)+'">'+(i+1)+'　'+esc(s)+'</option>').join('')+'</select><div class="actions" id="sampleFiles"></div><pre id="run"></pre><p class="hint">将 Python 与 CSV 放在同一目录。SVG 与 PDF 对应首组数据。</p>';
 const pre='examples/'+r.id;
 return '<p class="small">'+esc(r.desc)+'</p><h3>切换合成数据</h3><select id="sample" aria-label="示例场景">'+r.scenarios.map((s,i)=>'<option value="'+(i+1)+'">'+(i+1)+'　'+esc(s)+'</option>').join('')+'</select><div class="actions">'+dl('code/'+r.file,'Python 源码')+'<a class="neutral" id="csvSample" download>当前 CSV</a></div><pre id="run"></pre><p class="hint">在同一文件夹放入脚本和 CSV 即可运行。依赖 NumPy、Matplotlib、SciPy 和 NetworkX。矢量文件为首组示例。</p><div class="actions">'+dl(pre+'.svg','原示例 SVG')+dl(pre+'.pdf','原示例 PDF')+'</div>'
 }
 return '<div class="paper">'+esc(r.paper)+'</div><p class="small">'+esc(r.authors)+' · '+r.year+'</p><div class="links">'+external(r.source,r.page?'查看 PDF':'查看图源')+(r.asset_page&&r.page?external(r.asset_page,'作者稿图注'):'')+external(r.url,'正式论文')+'</div><p class="hint" style="margin-top:12px">'+esc(r.version)+' · Fig. '+esc(r.fig)+(r.page?' · PDF 第 '+r.page+' 页':'')+' · '+r.curation+'<br>'+esc(r.sourceID)+'<br>DOI　'+esc(r.doi)+'</p><div class="actions"><button class="neutral" id="copy">复制图源</button><button class="neutral" id="bib">BibTeX</button></div><p class="small">'+external(r.license_url,esc(r.license))+'</p><p class="hint">'+esc(r.usage)+'</p><p class="hint" style="margin-top:10px">'+external(r.metadata,'Crossref 被引 '+r.cites.toLocaleString()+' 次')+'<br>记录索引日期 '+r.indexed+'</p>'
}
function updateButtons(){
 const p=get(openList[current].id);
 let like=$('#yes'),no=$('#no');
 like.innerHTML=ic('heart')+(p.vote==='like'?'已喜欢':'喜欢');no.innerHTML=ic('minus')+(p.vote==='reject'?'已不喜欢':'不喜欢');
 like.classList.toggle('chosen',p.vote==='like');no.classList.toggle('dimmed',p.vote==='reject');
 like.setAttribute('aria-pressed',p.vote==='like');no.setAttribute('aria-pressed',p.vote==='reject')
}
function show(index){
 current=(index+openList.length)%openList.length;
 const r=openList[current],id=r.id,p=get(id),words=['配色','布局','线条','标记','图例','信息密度','字体','局部放大'];
 detail.innerHTML='<div class="line dialogtop"><div class="stepper">'+btn('left','上一张','prev')+'<span>'+(current+1)+' / '+openList.length+'</span>'+btn('right','下一张','fwd')+'</div><span class="hint">'+id+'</span>'+btn('x','关闭','close')+'</div><div class="frame"><div class="art" tabindex="0" role="button" title="点击放大或还原">'+display(r)+'</div><section class="aside"><h2 id="itemTitle">'+esc(r.title)+'</h2>'+metadata(r)+'<div class="chips">'+r.tags.map(w=>'<span>'+esc(w)+'</span>').join('')+'</div><div class="controls"><button class="neutral like" id="yes"></button><button class="neutral" id="no"></button></div><button id="one" class="primary">用这张图生成 Codex 提示词</button><h3>想借鉴哪些细节？</h3><div class="chips" id="why">'+words.map(w=>'<button class="'+(p.reasons.includes(w)?'on':'')+'">'+w+'</button>').join('')+'</div><textarea maxlength="600" id="note" aria-label="偏好备注" placeholder="例如，喜欢线条配色，希望字号大一点…">'+esc(p.note)+'</textarea><div class="hint" id="saved">'+(canStore?'选择和备注保存在当前浏览器':'无法本地保存，请及时导出偏好')+'</div><hr>'+infoPanel(r)+'</section></div>';
 if(location.hash!=='#'+id)history.replaceState(null,'','#'+id);
 if(!detail.open)detail.showModal();
 detail.scrollTop=0;updateButtons();detailActions(r);
 $('#close').onclick=()=>detail.close();$('#prev').onclick=()=>show(current-1);$('#fwd').onclick=()=>show(current+1);
 $('.art').onclick=e=>{if(e.target.closest('a'))return;$('.art').classList.toggle('zoom');$('.art').scrollTo(0,0)};
 $('.art').onkeydown=e=>{if(e.key==='Enter')$('.art').click()};
 $('#yes').onclick=()=>changeVote(id,'like');$('#no').onclick=()=>changeVote(id,'reject');
 $('#note').oninput=e=>{set(id,{note:e.target.value});$('#saved').textContent=canStore?'备注已保存在当前浏览器':'无法本地保存，请及时导出偏好'};
 $('#why').onclick=e=>{if(e.target.tagName==='BUTTON'){e.target.classList.toggle('on');set(id,{reasons:$$('#why .on').map(b=>b.textContent)})}};
 if(!r.file){$('#bib').onclick=()=>out(id+'.bib',BIB[r.key],'application/x-bibtex');$('#copy').onclick=async e=>{
  const target=e.currentTarget;
  try{await navigator.clipboard.writeText(r.cite||citationLine(r));target.textContent='已复制'}catch{target.insertAdjacentHTML('afterend','<textarea readonly>'+esc(r.cite||citationLine(r))+'</textarea>');target.nextElementSibling.select()}
 }}
}
detail.onclose=()=>{limit=Math.max(limit,Math.min(120,Math.ceil((current+1)/24)*24));draw();if(location.hash)saveFilter()};
function popup(title,body){
 pop.innerHTML='<div class="line"><h2>'+title+'</h2>'+btn('x','关闭','popx')+'</div>'+body;
 pop.setAttribute('aria-label',title);if(!pop.open)pop.showModal();$('#popx').onclick=()=>pop.close()
}
function exportDialog(){
 const items=DATA.filter(r=>prefs[r.id]).map(r=>({id:r.id,title:r.title,venue:r.venue,doi:r.doi,fig:r.fig,source:r.source,license:r.license,tags:r.tags,...get(r.id)}));
 const liked=voted('like'),keys=[...new Set(liked.filter(r=>r.key).map(r=>r.key))];
 popup('我的绘图偏好','<p class="small">收藏和历史仅保存在当前浏览器。导出当前论文的收藏、备注及三版选择记录。换网站或换设备时，可用 JSON 迁移。</p><div class="pair"><div class="small"><b>'+liked.length+'</b>喜欢</div><div class="small"><b>'+voted('reject').length+'</b>不喜欢</div></div><div class="actions"><button class="primary" id="saveJson">'+ic('export')+'下载偏好 JSON</button><button class="neutral" id="readJson">导入偏好</button><button class="neutral" id="mine" '+(keys.length?'':'disabled')+'>喜欢的论文 BibTeX ('+keys.length+')</button></div><p class="hint">导入会合并本地选择，相同图号使用导入值。仅写备注或选择细节的图也会保留。</p><hr><h3>完整图源与引用</h3><div class="actions">'+dl('figure_sources.csv',numbers(DATA.filter(r=>r.key).length)+' 张图源')+dl('references.bib',numbers(Object.keys(BIB).length)+' 篇 BibTeX')+dl('paper_citations.csv','论文被引记录')+dl('venue_summary.csv','来源汇总')+'</div>');
 if(isPublic){
  const box=$('#popup .actions:last-child');box.innerHTML=['figures','bib','papers','venues'].map((k,i)=>'<button class="neutral" data-index="'+k+'">'+[numbers(DATA.filter(r=>r.key).length)+' 张图源',numbers(Object.keys(BIB).length)+' 篇 BibTeX','论文被引记录','来源汇总'][i]+'</button>').join('');
  box.onclick=e=>{if(e.target.dataset.index)downloadIndex(e.target.dataset.index)}
 }
 $('#saveJson').onclick=()=>out('FigureAtlas_Preferences.json',JSON.stringify({schema:'figure-atlas.v1.3',choices:active().choices||[],project:active().name,targetVenue:chosenVenue,palette:scheme,exported:new Date().toISOString(),items},null,2));
 $('#readJson').onclick=()=>$('#upload').click();$('#mine').onclick=()=>out('FigureAtlas_Likes.bib',keys.map(k=>BIB[k]).join('\n'),'application/x-bibtex')
}
$('#upload').onchange=async e=>{
 const file=e.target.files[0];if(!file)return;
 try{const obj=JSON.parse(await file.text());if(!['figure-atlas.v0.1','figure-atlas.v1.0','figure-atlas.v1.3'].includes(obj.schema)||!Array.isArray(obj.items))throw Error();
 let n=0;
 if(Object.hasOwn(profiles,obj.targetVenue))chosenVenue=obj.targetVenue;
 if(Object.hasOwn(palettes,obj.palette))scheme=obj.palette;
 for(let item of obj.items){
 if(!byid.has(item.id)||!['like','reject',''].includes(item.vote)||!Array.isArray(item.reasons)||typeof item.note!=='string')continue;
 set(item.id,{vote:item.vote,reasons:item.reasons.filter(w=>typeof w==='string').slice(0,12),note:item.note.slice(0,600),variant:[1,2,3,4,5].includes(item.variant)?item.variant:undefined});n++
 }
 if(typeof studio!=='undefined')n+=studio.merge(obj.choices);
 persist();pop.close();bar();draw();notify('已导入 '+n+' 条偏好')
 }catch{pop.close();notify('请选择从本图库导出的偏好 JSON')}e.target.value=''
};
$('#help').onclick=$('#credit').onclick=()=>popup('关于这份图选','<p class="small">在「三版试画」中，选框架图或打开本地 CSV，点「用这版复制」。也可以在图库中选好图卡，再点「复制给 Codex」，将提示词与数据交给 Codex。没有选择时可让它自动选图。「提示词」中可选填主题与文件名。</p><p class="small">首批精选 200 张，随后按主题、图注、许可和图像质量筛入 5,000 张。本次从 82 篇论文中另选 261 张，在「偏好筛选」中点「本次新增」即可查看。自动标签仅用于检索。图号与 PDF 页码或原图锚点按展示版本记录，年份以论文引用信息为主，部分论文的在线年与卷期年不同。</p><p class="small">点击图片放大，按左右方向键换图，按 L 喜欢、X 不喜欢、Esc 关闭。点击爱心可取消喜欢，筛选「不喜欢」可重新查看。</p><p class="small">图稿版权归原权利人。公开站从原站按需加载可预览图片。图库只展示有图片的条目。只有 PDF 定位、以文字为主或内容重复的条目，留在完整索引中供查证。作者稿的图号和版式可能与正式论文不同。每张图均可复制图源和下载对应论文的 BibTeX。记录的许可来自稿件或论文，转载前还需核对图注与第三方素材。模板均为独立编写，使用合成示例。</p><p class="small">2026-12-26 读取的 Crossref 记录按 DOI 去重统计。索引时间各异，被引数按论文计，不能解读为某张图被使用的次数。</p><div class="links">'+external('https://github.com/Dsadd4/AgentFigureGallery','AgentFigureGallery')+external('https://www.crossref.org/services/cited-by/','Crossref')+'</div><div class="actions"><button class="primary" onclick="exportDialog()">图源与引用下载</button></div>');
$('#export').onclick=exportDialog;
for(let el of [detail,pop])el.addEventListener('click',e=>{if(e.target===el){const b=el.getBoundingClientRect();if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)el.close()}});
document.addEventListener('keydown',e=>{
 if(pop.open||/INPUT|TEXTAREA|SELECT/.test(e.target.tagName))return;
 if(detail.open){
 if(['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();show(current+(e.key==='ArrowRight'?1:-1))}
 if(!e.ctrlKey&&!e.metaKey&&['l','x'].includes(e.key.toLowerCase()))changeVote(openList[current].id,e.key.toLowerCase()==='l'?'like':'reject')
 }else if(e.key==='/'){e.preventDefault();query.focus()}
});
function deep(){
 const id=location.hash.slice(1);
 if(/^studio(?:-(links|model|control|data))?$/.test(id)&&typeof studio!=='undefined') {studio.key=id.split('-')[1]||'links';reset('studio');return}
 if(id==='recent'){reset('gallery','','recent');return}
 if(id.startsWith('venue=')){
  const name=venues.find(v=>encodeURIComponent(v)===id.slice(6));
  reset('gallery',name||'');return
 }
 if(id==='styles'){styleBox();return}
 if(id==='colours'){colourBox();return}
 if(id==='history'){showLog();return}
 if(id==='gallery'||!id){if(tab!=='gallery')reset('gallery');return}
 if(id==='templates'||id==='likes'){reset(id);return}
 const r=byid.get(id);if(!r)return;
 if(!hasPreview(r)){
  if(detail.open)detail.close();
  popup('论文出处','<p class="small">'+esc(r.paper)+'</p><div class="links">'+external(r.source,esc('查看原文 · Fig. '+r.fig))+external(r.url,'DOI')+'</div>');
  return
 }
 reset(r.file?'templates':'gallery');openList=results.slice();
 const idx=openList.indexOf(r);if(idx>=0)show(idx)
}
function citationLine(r){return r.authors+' ('+r.year+'). '+r.paper+'. '+r.sourceVenue+'. '+r.url+' | '+r.sourceID+', Fig. '+r.fig+'. '+r.source+' | '+r.license+' '+r.license_url}
// Preference-to-Codex handoff. No user data leaves this browser.
const projectHome='https://github.com/Hhw03/NetworkFigureAtlas';

function makePrompt(rows) {
 const selected=rows||voted('like');
 const lines=[
 '请使用 $network-figure-atlas（Network Figure Atlas v1.4.0）直接完成科研绘图。若本地尚未安装，请先查找我提供的 NetworkFigureAtlas 项目，或从 '+projectHome+' 获取 skills/network-figure-atlas 目录，读取 SKILL.md。',
 subject.trim()?'本次主题为「'+subject.trim()+'」。':'根据我这次的说明和数据判断最适合展示的科学问题。',
 (tab==='studio'&&studio.demo)?'按下方说明使用合成表格。':dataName.trim()?'请读取「'+dataName.trim()+'」。':'直接读取随附文件或当前项目中与任务对应的数据。请自行理解表头并适配字段，保留单位、样本量和不确定性。缺少真实数据时告诉我最少需要补什么。'
 ];
 lines.push('英文标签和节点字母用 Arial，数字、分数及刻度用 Times New Roman，公式变量用斜体。保留可编辑文字，核对 PDF 实际嵌入字体。缺字体时说明替代。读取 references/calibration.json，按图元分别选择有样本支持的线宽、明度、字号比例、节点直径和最近邻净距。小型示意网络用不透明纯黑结构边，按参考明度调整粗细。保留数据坐标和权重，报告所用论文数和实际参数。');
 if(typeof studio!=='undefined')lines.push(...studio.prompt());
 if(chosenVenue){
  const d=profiles[chosenVenue];
  lines.push('目标来源为 '+label(chosenVenue)+'。先读 atlas.py style "'+chosenVenue+'" 的样本与版本。'+d.advice+(d.anchors.length?' 参考编号 '+d.anchors.join('、')+'，仅取与本次问题相符的部分。':'')+' 请核实投稿规范，样本风格不能替代规范。')
 }
 if(scheme){const pal=palettes[scheme];lines.push('配色偏好为'+pal.name+'。'+pal.how+' 参考色值 '+pal.hex.join(' ')+'。若数据语义不符，先保证科学含义。')}
 if(selected.length){
  lines.push('请优先查看我选中的参考图。编号来自 NetworkFigureAtlas，T 开头且后面全是数字的是可运行模板。');
  for(const r of selected.slice(0,12)){
   const p=get(r.id);
   const cite=r.file?'合成模板':r.venue+' '+r.year+'，Fig. '+r.fig+'，'+r.paper+'，DOI '+r.doi+'，'+r.source;
   lines.push('• '+r.id+'　'+r.title+'（'+cite+'）'+(p.reasons.length?'，借鉴'+p.reasons.join('、'):'')+(p.note?'，我的备注「'+p.note.replace(/\s+/g,' ')+'」':'')+(r.file&&p.variant?'，示例 '+p.variant+' '+r.scenarios[p.variant-1]:''))
  }
  if(selected.length>12)lines.push('其余备选编号为 '+selected.slice(12).map(x=>x.id).join(' ')+'。');
  lines.push('先用 search --id 和 --fetch 查图并打开实际图片，模板用 render --case 查看。结合数据从中选出适用的构图、配色、标记和线型。若图与数据不匹配，保留喜欢的风格并重新选择图型。')
 }else lines.push('请自行检索和查看 3–5 张最相关的论文图，比较构图后采用最适合本次数据的表达。')
 lines.push('先判断读者要从这张图看出什么。构图服从比较关系，删去重复说明的面板和装饰色。按论文最终栏宽和灰度检查一次。用我的数据独立绘制。不要复制论文图或用合成值替代测量。核对事实、原始数据和缩小后可读性，直接交付预览、可编辑 SVG、PDF、可复跑的 Python 源码和简短图注。另附实际参考的版本、图号、DOI 与许可。若未能查看原图，请明确说明。');
 return lines.join('\n')
}
async function copyToCodex(rows,button){
 const content=makePrompt(rows);
 let ok=false;
 try{await navigator.clipboard.writeText(content);ok=true}catch{
  const field=document.createElement('textarea');field.value=content;field.style.cssText='position:fixed;opacity:0;left:0;top:0';
  (pop.open?pop:detail.open?detail:document.body).appendChild(field);field.select();try{ok=document.execCommand('copy')}catch{}field.remove()
 }
 if(!ok){editPrompt(rows,true);return}
 remember(rows,'复制',content);
 if(button){const orig=button.innerHTML;button.textContent='已复制 ✓';button.disabled=true;setTimeout(()=>{button.innerHTML=orig;button.disabled=false},1600)}
 if(!detail.open&&!pop.open)notify('已复制，本次选图已记入收藏记录')
}
function editPrompt(rows,selectText=false){
 const len=(rows||voted('like')).length;
 popup('发给 Codex','<p class="small">'+(len?'已带入 '+len+' 个参考条目。':'没有选择时，Codex 会根据数据和主题选图。')+'可以直接复制，粘贴后附上方法说明或数据。</p><label class="field">研究主题 <span>选填</span><input id="subject" maxlength="300" placeholder="如，去掉一个模块，预测结果会变吗" value="'+esc(subject)+'"></label><label class="field">数据文件 <span>选填，只写文件名即可</span><input id="filename" maxlength="240" placeholder="如，results.csv" value="'+esc(dataName)+'"></label><textarea id="promptText" aria-label="绘图提示词" readonly></textarea><div class="actions"><button id="doCopy" class="primary">复制给 Codex</button><button class="neutral" id="savePrompt">保存 TXT</button></div><p class="hint">只生成文字，数据文件不会发送至图库。粘贴前可自行修改。</p>');
 const field=$('#promptText');field.value=makePrompt(rows);
 $('#subject').oninput=e=>{subject=e.target.value;persist();field.value=makePrompt(rows)};
 $('#filename').oninput=e=>{dataName=e.target.value;persist();field.value=makePrompt(rows)};
 $('#doCopy').onclick=e=>copyToCodex(rows,e.currentTarget);
 $('#savePrompt').onclick=()=>{remember(rows,'导出',field.value);out('FigureAtlas_Prompt.txt',field.value,'text/plain;charset=utf-8')};
 if(selectText){field.focus();field.select()}
}
$('#copyCodex').onclick=e=>copyToCodex(null,e.currentTarget);
$('#editPrompt').onclick=()=>editPrompt(null);
function detailActions(r){
 $('#one').onclick=e=>copyToCodex([r],e.currentTarget);
 if(r.file){
  if(isPublic){const v=$('#sample');v.value=get(r.id).variant||1;publicSample(r,v);return}
  const v=$('#sample'),im=$('.art img'),link=$('#csvSample');
  const refresh=()=>{let n=v.value;im.src='img/'+r.id+'_'+n+'.webp';link.href='examples/'+r.id+'_'+n+'.csv';$('#run').textContent='python '+r.id+'.py '+r.id+'_'+n+'.csv plot';};
  v.value=get(r.id).variant||1;v.onchange=()=>{set(r.id,{variant:Number(v.value)});refresh()};refresh()
 }else if(r.sprite!==undefined){
  const im=$('.art img'),fallback=()=>{im.replaceWith(spriteNode(r));};
  im.addEventListener('error',fallback,{once:true});if(im.complete&&!im.naturalWidth)fallback()
 }
}
function sprite(r){
 const n=r.sprite%20,x=n%4,y=Math.floor(n/4);
 return '<span class="thumb" role="img" aria-label="'+esc(r.title)+'" style="background-image:url(img/s'+String(Math.floor(r.sprite/20)).padStart(3,'0')+'.webp);background-position:'+(x/3*100)+'% '+(y/4*100)+'%"></span>'
}
function spriteNode(r){let wrap=document.createElement('div');wrap.innerHTML=sprite(r);return wrap.firstChild}
function mainPic(r){return r.sprite===undefined?'img/'+r.image:r.asset}


if(!/^#(studio|venue=|recent$)/.test(location.hash))reset('gallery');
deep();window.addEventListener('hashchange',deep);
if(!canStore)notify('无法本地保存，请记得导出偏好');
window.addEventListener('storage',e=>{
 if(e.key!==storageKey||!e.newValue||pop.open||detail.open)return;
 try{const next=JSON.parse(e.newValue);if(!next.projects?.[next.current])return;book=next;
 const a=active();prefs=a.items;subject=a.subject;dataName=a.dataName;chosenVenue=a.venue;scheme=a.palette||'';bar();draw()}catch{}
});
