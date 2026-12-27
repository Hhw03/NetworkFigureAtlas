'use strict';
if (location.protocol === 'file:') location.replace('offline.html');
const libraryPath='skills/network-figure-atlas/';
const DATA=[], BIB=Object.create(null);
const release='1.4.0',catalogRelease='1.2.0';
const priority=['TKDE004','PRL026','PNAS002','VLDB042','NC014','PRE059','TPAMI029','CP033','KDD041','PMC13461965F4','TKDE027','PRL005',
 'VLDB041','CP002','PRE030','TKDE045','NC009','PRL070','TPAMI040','KDD032','PNAS029','CP025','PRL023','VLDB028'];
let catalog;
async function loadText(url){
 const res=await fetch(url+'?v='+release);
 if(!res.ok)throw Error(url+' '+res.status);
 return res.text()
}
async function indexRows(key,n){
 const parts=await Promise.all(Array.from({length:n},(_,i)=>loadText(libraryPath+'references/'+key+'-'+String(i+1).padStart(2,'0')+'.jsonl')));
 return parts.flatMap(s=>s.trim().split('\n').map(line=>JSON.parse(line)))
}
async function boot(){
 catalog=JSON.parse(await loadText(libraryPath+'references/catalog.json'));
 if(catalog.version!==catalogRelease)throw Error('Mismatched gallery release');
 const [a,b]=await Promise.all([indexRows('papers',catalog.papersParts),indexRows('figures',catalog.figuresParts)]);
 const papers=new Map(a.map(r=>[r.key,r]));
 for (const p of a) BIB[p.key]=p.bib;
 const first=new Map(priority.map((k,i)=>[k,i]));
 const all=b.map(r=>({...papers.get(r.key),...r,excluded:catalog.excluded[r.id]}));
 if(all.length!==catalog.figures || new Set(all.map(r=>r.id)).size!==catalog.figures ||
    papers.size!==catalog.papers || !all.every(r=>r.doi) ||
    all.filter(r=>r.asset&&!r.excluded).length!==catalog.previews)throw Error('Index is incomplete');
 // Preserve the full index for citations, old bookmarks and saved selections.
 // Alternate featured sources so the first few rows do not all come from one paper.
 const seen=new Map();
 for(const r of all){
  if(first.has(r.id)||r.curation!=='人工选图')continue;
  const count=seen.get(r.venue)||0;
  first.set(r.id,priority.length+count*catalog.featured.length+catalog.featured.indexOf(r.venue));
  seen.set(r.venue,count+1)
 }
 all.sort((x,y)=>(first.get(x.id)??Infinity)-(first.get(y.id)??Infinity));
 DATA.push(...all,...templates.map(t=>({...t,file:t.id+'.py'})));
 const script=document.createElement('script');script.src='gallery/atlas.js?v='+release+'.1';script.onerror=showRetry;document.body.appendChild(script)
}
function showRetry(){
 const box=document.querySelector('#list');
 box.innerHTML='<div class="blank"><p>图源索引暂时未能加载。</p><button class="neutral">重新加载</button>　<a href="offline.html">浏览本地模板</a></div>';
 box.querySelector('button').onclick=()=>location.reload()
}
if(location.protocol!=='file:')boot().catch(showRetry);
