'use strict';
if (location.protocol === 'file:') location.replace('offline.html');
const libraryPath='skills/network-figure-atlas/';
const DATA=[], BIB=Object.create(null);
const priority=['NC014','PMC13461965F4','NC009','PMC9243819F5','NC002','PMC7021909F9','NC005','NC003','PMC7250921F1','NC016','PMC13232554F1','PMC7935041F2','PMC11459148F9','NC008','NC012','PMC9243819F6','NC023','NC021','PMC5665937F2','PMC9163155F1','PMC6833316F3','NC015','NC010','NC019'];
async function loadText(url){
 const res=await fetch(url);
 if(!res.ok)throw Error(url+' '+res.status);
 return res.text()
}
async function indexRows(key,n){
 const parts=await Promise.all(Array.from({length:n},(_,i)=>loadText(libraryPath+'references/'+key+'-0'+(i+1)+'.jsonl')));
 return parts.flatMap(s=>s.trim().split('\n').map(line=>JSON.parse(line)))
}
async function boot(){
 const [a,b]=await Promise.all([indexRows('papers',5),indexRows('figures',6)]);
 const papers=new Map(a.map(r=>[r.key,r]));
 for (const p of a) BIB[p.key]=p.bib;
 const first=new Map(priority.map((k,i)=>[k,i]));
 const all=b.map(r=>({...papers.get(r.key),...r}));
 if(new Set(all.map(r=>r.id)).size!==5200 || papers.size!==1240 || !all.every(r=>r.doi))throw Error('Index is incomplete');
 // Interleave full-text sources with PDF-only entries instead of hiding the latter.
 const direct=all.filter(r=>r.asset).sort((x,y)=>(first.get(x.id)??100)-(first.get(y.id)??100));
 const pages=all.filter(r=>!r.asset);
 direct.forEach((r,i)=>{DATA.push(r);if(i>=23&&(i-23)%8===0&&pages.length)DATA.push(pages.shift())});
 DATA.push(...pages,...templates.map(t=>({...t,file:t.id+'.py'})));
 const script=document.createElement('script');script.src='gallery/atlas.js';script.onerror=showRetry;document.body.appendChild(script)
}
function showRetry(){
 const box=document.querySelector('#list');
 box.innerHTML='<div class="blank"><p>图源索引暂时未能加载。</p><button class="neutral">重新加载</button>　<a href="offline.html">浏览本地模板</a></div>';
 box.querySelector('button').onclick=()=>location.reload()
}
if(location.protocol!=='file:')boot().catch(showRetry);
