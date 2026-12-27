'use strict';
// Personal choices are attached to the current paper. Raw CSV data never enters the book.
const studio=(()=>{
 const examples={
  links:{label:'研究流程',title:'谁会成为下一位合作者？',text:'从过去的 15 条合作关系出发，给 21 对未合作过的作者打分。A 和 B 有三位共同合作者，他们各自的合作者越少，贡献就越大。最后才查看下一期新增的合作关系。',caption:'合成网络 · 新增 4 条边，排名前五的候选中命中 3 条',refs:['KDD012','NC007']},
  model:{label:'模型结构',title:'怎样把网络结构和节点属性合在一起？',text:'两条分支分别编码结构和属性，先按相同的节点顺序拼接，再从矩阵中取出两个节点的向量计算内积。',caption:'方法示意 · 网格表示矩阵维度，红色标出属性分支',refs:['KDD012','TKDE010']},
  control:{label:'实验对照',title:'拿掉一个模块，结果会变吗？',text:'先按时间划分数据。完整模型保留 A、B、C 三个模块，消融模型去掉 B。两个模型在相同的留出样本上打分，再按重复实验逐对计算差值。',caption:'对照设计 · 只展示比较方法，没有假定哪个模型更好',refs:['TKDE010','NC007']},
  data:{label:'我的 CSV',title:'用自己的数据比较三种画法',text:'选择横轴、纵轴和可选的分组列。三版使用相同的测量值和范围。只在当前页面读取文件。',caption:'本地预览 · 不上传数据，也不把数据写入收藏夹',refs:[]}
 };
 const names={framework:'框架图',series:'曲线',theory:'理论对照',paired:'配对图',matrix:'矩阵'};
 const notes={structure:'阅读顺序',compact:'版面紧凑',contrast:'对照清楚',labels:'标注简洁',colour:'配色'};
 let key='links',view='A',last='',sheet=null,err='',pending=false;
 const variants=['A','B','C'];
 const each=()=>active().choices||[];
 const kind=()=>key==='data'?'series':'framework';
 const id=()=>key==='data'?sheet?.id:studioRules.ids[key];
 const picked=()=>each().find(x=>x.set===id());
 const labels=(k,ex)=>ex==='links'?['训练网络、共同邻居与完整排名','四步分区对照','单栏纵排，沿步骤阅读']:studioRules.variants[k];
 function merge(rows){
   if(!Array.isArray(rows))return 0;
   let found=0,all=each().slice();
   for(const q of rows.slice(-400)){
    if(!q||!Object.hasOwn(names,q.kind)||!variants.includes(q.layout)||typeof q.set!=='string'||!new RegExp('^'+q.kind+'-[a-z0-9_-]{1,90}$','i').test(q.set))continue;
    const v={kind:q.kind,set:q.set,layout:q.layout,when:Number.isFinite(q.when)&&Math.abs(q.when)<8640000000000000?q.when:Date.now(),
      reasons:Array.isArray(q.reasons)?q.reasons.filter(x=>typeof x==='string'&&Object.hasOwn(notes,x)):[]};
    all=all.filter(o=>o.set!==v.set);all.push(v);found++;
   }
   active().choices=all.slice(-400);last='';return found
 }
 function summary(k){
   const counts=new Map(),choices=each().filter(q=>q.kind===k).slice().reverse();
   for(const q of choices)counts.set(q.layout,(counts.get(q.layout)||0)+1);
   const best=[...counts].sort((a,b)=>b[1]-a[1])[0]?.[0];
   return {best,total:choices.length,count:counts.get(best)||0}
 }
 function preferred(){
   return picked()?.layout||summary(kind()).best||studioRules.venues[chosenVenue]?.first||'A';
 }
 function rememberView(){
   if(!id())return;
   const old=picked(),q={kind:kind(),set:id(),layout:view,when:Date.now(),reasons:old?.layout===view?old.reasons||[]:[]};
   active().choices=[...each().filter(x=>x.set!==q.set),q].slice(-400);persist()
 }
 const remove=set=>{active().choices=each().filter(v=>v.set!==set);last='';persist();render()};
 function prompt(){
   const lines=[];
   if(tab==='studio'&&(key!=='data'||sheet?.valid)){
     if(key!=='data'){
       lines.push('请按我提供的方法画可编辑的科研框架图。我正在看「'+examples[key].label+'」示例（compose --example '+key+'）。只借鉴结构，不要套用示例名称、网络或分数。普通拓扑边统一用纯黑不透明实线，留一种强调色标出关键区别。无实测值的矩阵只画形状。先写我的方法对应的 framework.json，再用 compose --spec。未提供足够的方法信息时只问必要的输入、步骤和输出。')
     }else{
       const m=sheet.mapping;
       if(sheet.demo)lines.push('本次示范使用项目中的合成表 examples/paired_budget.csv，按 corpus 分面比较成功率。明确标注合成示例。');
       lines.push('曲线字段对应关系为 '+JSON.stringify(m)+'。列名与组名仅作数据处理。检查重复测量和共享坐标，缺测不补。');
       if(sheet.at!=='')lines.push('用 --at '+sheet.at+' 标记目标横坐标，只列出该位置的实测值。');
       if(sheet.base)lines.push('差值基线为 '+JSON.stringify(sheet.base)+'，仅比较共同的实测位置。')
     }
   }
   for(const [k,title] of Object.entries(names)){
    const s=summary(k);
    const here=tab==='studio'&&k===kind()&&(key!=='data'||sheet?.valid);
    if(!s.total&&!here)continue;
    const layout=here?view:s.best;
    const reasons=[...new Set(each().filter(q=>q.kind===k&&q.layout===layout).flatMap(q=>q.reasons||[]))].map(r=>notes[r]);
    lines.push('若本题适合'+title+'，优先 '+layout+' 版「'+labels(k)[variants.indexOf(layout)]+'」，用 compose --choose '+layout+'。'+(reasons.length?'我看重'+reasons.join('、')+'。':'')+'仅用于同类任务。')
   }
   if(lines.length)lines.push('先检查问题适用的数据、比较基线与验证条件。布局选择不能改变样本和尺度。请检查 plan.json、proof.json 和灰度校样，修正后交付。');
   return lines
 }
 function venue(k){
  const x=studioRules.venues[k];if(!x)return '';
  return '<h3>构图建议</h3><p class="small">'+esc(x.notes)+'</p><div class="studyProfile">'+x.colours.map(z=>'<i style="background:'+z+'"></i>').join('')+'<span>'+x.width_mm+' mm · '+esc(x.font)+' / '+esc(x.number_font)+' · 首选 '+x.first+' 版</span></div><p class="hint">试排起点，可根据投稿要求调整。</p>'
 }
 function historyDialog(){
   const choices=each().slice().reverse();
   popup('本篇的构图选择','<p class="hint">同一组只计一次。按图型分别统计，票数相同时优先最近的选择。当前论文以外的偏好不参与推荐。</p>'+
    (choices.map((q,i)=>{
        const x=Object.keys(examples).find(k=>studioRules.ids[k]===q.set);
        return '<div class="studyEntry"><div><b>'+esc(x?examples[x].label:names[q.kind]+' · '+q.set.slice(-6))+' · '+q.layout+'</b><p>'+esc(labels(q.kind,x)[variants.indexOf(q.layout)])+'</p><span>'+timeLabel(q.when)+'</span></div><button class="neutral" data-remove="'+i+'">移除</button></div>'
    }).join('')||'<p>还没有记录。挑一版喜欢的构图，下一次会优先推荐。</p>')+
    '<div class="actions"><button id="manageChoices" class="primary">导出或导入</button></div>');
   $('#manageChoices').onclick=exportDialog;
   $$('[data-remove]').forEach(b=>b.onclick=()=>{pop.close();remove(choices[+b.dataset.remove].set);historyDialog()})
 }
 function columns(text){
   if(!text.trim())throw Error('文件为空。');
   const rows=[];let row=[],v='',inQuote=false,closed=false;
   for(let i=0;i<=text.length;i++){
    const c=i===text.length?'\n':text[i];
    if(inQuote){
     if(c==='"'){if(text[i+1]==='"'){v+='"';i++}else{closed=true;inQuote=false}}
     else v+=c
    }else if(c==='"'&&!v&&!closed)inQuote=true;
    else if(c===','||c==='\r'||c==='\n'){
     row.push(v.trim());v='';closed=false;
     if(c!==','){
      if(row.length>1||row[0])rows.push(row);row=[];
      if(c==='\r'&&text[i+1]==='\n')i++;
     }
    }else if(closed&&!/\s/.test(c))throw Error('引号后存在额外字符。');else v+=c
   }
   const head=rows.shift();
   if(!head||head.length<2||head.length>80||head.some(x=>!x||x.length>70)||new Set(head).size!==head.length||inQuote||rows.some(r=>r.length!==head.length))throw Error('请使用逗号分隔的 CSV，首行为不重复的列名。每行列数应相同。');
   if(rows.length<2||rows.length>5000)throw Error('本地预览支持 2 至 5,000 行。更大的表格请直接交给 Codex。');
   return {head,rows}
 }
 async function ingest(file,demo=false){
    if(!file)return;
    pending=true;sheet=null;err='';render();
    try{
     if(file.size>2e6)throw Error('本地预览上限为 2 MB。');
     const bytes=await file.arrayBuffer(),text=new TextDecoder('utf-8',{fatal:true}).decode(bytes);
     const parsed=columns(text),h=parsed.head,numbers=h.map((v,i)=>i).filter(i=>parsed.rows.every(r=>r[i]&&Number.isFinite(+r[i])));
     const hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].slice(0,8).map(x=>x.toString(16).padStart(2,'0')).join('');
     if(numbers.length<2)throw Error('需要两列完整数值，例如时间和观测值。空格不会自动补零。');
     const first=names=>h.findIndex(c=>names.includes(c.toLowerCase()));
     const gx=first(['recall','work','x','time','p','budget','epoch']),gy=first(['qps','value','y','success','observable','score','quality']);
     const x=numbers.includes(gx)?gx:numbers[0],y=numbers.includes(gy)&&gy!==x?gy:numbers.find(i=>i!==x);
     sheet={...parsed,demo,at:demo?'20':'',base:demo?'Base':'',id:'series-'+hash,x,y,g:first(['method','algorithm','group','model','l']),d:first(['dataset','corpus']),filter:''}
    }catch(e){err=e.message||'文件读取失败。'}
    pending=false;last='';render()
 }
 function localForm(){
   let html='<div class="studyCsv"><label class="neutral filePick">'+(pending?'正在读取…':sheet?'换一个文件':'选择 CSV')+'<input type="file" id="localCsv" accept=".csv,text/csv" '+(pending?'disabled':'')+'></label>';
   if(sheet){
    const select=(name,label,allow)=>'<label>'+label+' <select data-col="'+name+'">'+(allow?'<option value="-1">无</option>':'')+sheet.head.map((v,i)=>'<option value="'+i+'" '+(i===sheet[name]?'selected':'')+'>'+esc(v)+'</option>').join('')+'</select></label>';
    html+=select('x','横轴')+select('y','纵轴')+select('g','分组',true)+select('d','分面',true);
    if(sheet.d>=0){
      const opt=[...new Set(sheet.rows.map(r=>r[sheet.d]))];if(!opt.includes(sheet.filter))sheet.filter=opt[0];
      html+='<label>预览 <select id="facetFilter">'+opt.map((v,i)=>'<option '+(sheet.filter===v?'selected':'')+'>'+esc(v)+'</option>').join('')+'</select></label>'
    }
    html+='<button id="clearData">清除数据</button>'
   }
   if(!sheet&&!pending)html+='<button id="demoCsv">试用示例数据</button>';
   if(sheet?.demo)html+='<a href="examples/paired_budget.csv" download>下载合成表格</a>';
   return html+'</div>'
 }
 function plotData(){
  const {rows,head,x,y,g,d,filter}=sheet;sheet.valid=false;
  const use=[x,y,g,d].filter(j=>j>=0);
  if(new Set(use).size!==use.length)throw Error('请为每个角色指定不同的列。');
  const num=v=>v&&/^[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?$/i.test(v)&&Number.isFinite(+v);
  const by=new Map();
  let xmin=Infinity,ymin=Infinity,xmax=-Infinity,ymax=-Infinity;
  for(const r of rows){
    if(d>=0&&r[d]!==filter)continue;
    const tag=g<0?head[y]:r[g];
    if(!tag||!num(r[x])||!num(r[y]))throw Error('有缺失值或非数值坐标。请检查列名和单位，空格不会补零。');
    if(!by.has(tag))by.set(tag,[]);
    by.get(tag).push([+r[x],+r[y]]);xmin=Math.min(xmin,+r[x]);xmax=Math.max(xmax,+r[x]);ymin=Math.min(ymin,+r[y]);ymax=Math.max(ymax,+r[y])
  }
  if(by.size>6||!by.size)throw Error('请选择 1–6 组数据。可设置分面列，一次预览一个数据集。');
  for(const row of by.values()){
    row.sort((a,b)=>a[0]-b[0]);
    if(row.length<2||row.some((t,i)=>i>0&&t[0]===row[i-1][0]))throw Error('每组至少需要两个不同的横坐标。发现重复坐标时，请指定分组和分面，或先确认如何汇总。');
  }
  if(!Number.isFinite(xmax-xmin)||!Number.isFinite(ymax-ymin))throw Error('数值范围过大，先换算单位再预览。');
  if(ymax===ymin){const pad=Math.max(1,Math.abs(ymin)*0.02);ymin-=pad;ymax+=pad}
  const wide=(lo,hi)=>!Number.isFinite(hi-lo)||hi-lo<Number.MIN_VALUE*20||Number(lo.toPrecision(7))===Number(hi.toPrecision(7));
  if(wide(xmin,xmax)||wide(ymin,ymax))throw Error('当前精度难以区分坐标，请先换算单位。');
  if(!by.has(sheet.base))sheet.base='';
  const cmp=sheet.at===''?null:Number(sheet.at);
  sheet.by=by;
  const from=studioRules.venues[chosenVenue]||studioRules.default;
  const sizes=studioRules.sizes[chosenVenue]||studioRules.sizes.default;
  const scale=13/7.6,curve=(sizes.curve_pt*scale).toFixed(3),rule=(sizes.axis_pt*scale).toFixed(3);
  const colors=[...(['methods','groups','theory'].includes(scheme)?palettes[scheme].hex:from.colours),'#704183','#947007','#087866'];
  const fmt=x=>String(Number(x.toPrecision(8)));
  function ticks(a,b,n,focus){
    const scale=(b-a)/n, unit=10**Math.floor(Math.log10(scale));
    const step=unit*[1,2,2.5,5,10].find(k=>k*unit>=scale);
    let ticks=[];
    for(let i=0;i<=n+1;i++){
      const v=(i+Math.ceil(a/step-1e-9))*step;
      if(v<=b+(b-a)*1e-9&&v>=a-(b-a)*1e-9)ticks.push(v)
    }
    if(!ticks.length)ticks=[a,b];
    if(focus!=null&&focus>=a&&focus<=b)ticks=[...ticks.filter(v=>Math.abs(focus-v)>.7*(b-a)/n),focus];
    return ticks
  }
  const shapes=['<circle r="3.3"/>','<rect x="-3.2" y="-3.2" width="6.4" height="6.4"/>','<path d="M-4 3L0 -4L4 3Z"/>','<path d="M0 -4L4 0L0 4L-4 0Z"/>','<path d="M-4 0H4 M0 -4V4"/>','<path d="M-3 -3L3 3M-3 3L3 -3"/>'];
  const short=x=>esc(x.length>18?x.slice(0,16)+'…':x);
  const pictures=variants.map(k=>{
    const split=k==='B'&&by.size>1;
    const nx=split?Math.min(3,by.size):1,ny=split?Math.ceil(by.size/3):1;
    const w=nx===1?688:nx*307,h=ny*272+58;
    let s='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" font-family="Arial,sans-serif" font-size="13" fill="#213043"><rect width="100%" height="100%" fill="white"/>';
    const txt=(x,y,str,anchor='middle')=>'<text x="'+x+'" y="'+y+'" text-anchor="'+anchor+'"'+(Number.isFinite(Number(str))?' font-family="Times New Roman, Liberation Serif, serif" font-size="'+(sizes.tick_pt*scale).toFixed(2)+'"':'')+'>'+short(str)+'</text>';
    let j=0;
    for(const [tag,values] of by){
       const dx=split?(j%nx)*307:0,dy=split?Math.floor(j/nx)*272:0;
       const l=dx+72,r=dx+w/nx-24,b=dy+279,t=dy+75;
       const xp=v=>l+(r-l)*(v-xmin)/(xmax-xmin),yp=v=>b-8-(b-t-16)*(v-ymin)/(ymax-ymin);
       const color=colors[j%colors.length];
       if(split||!j){
         s+='<path fill="none" stroke="#000000" stroke-width="'+rule+'" d="M'+l+' '+t+'V'+b+'H'+r+'"/>';
         for(const vx of ticks(xmin,xmax,split?4:7,cmp)){
           s+='<path stroke="#000000" stroke-width="'+rule+'" d="M'+xp(vx)+' '+b+'v4"/>'+txt(xp(vx),b+18,fmt(vx))
         }
         for(const vy of ticks(ymin,ymax,5,null)){
           s+='<path stroke="#000000" stroke-width="'+rule+'" d="M'+l+' '+yp(vy)+'h-4"/>'+txt(l-8,yp(vy)+4,fmt(vy),'end')
         }
         s+=txt((l+r)/2,b+40,head[x])+txt(l,t-10,head[y],'start');
         if(cmp!==null&&cmp>=xmin&&cmp<=xmax)s+='<path stroke="#465464" stroke-dasharray="2 3" d="M'+xp(cmp)+' '+t+'V'+b+'"/>'
       }
       const tx=split?(l+r)/2-47:66+(j%3)*210,ty=split?dy+25:17+Math.floor(j/3)*19;
       s+='<g transform="translate('+tx+' '+ty+')" stroke="'+color+'">'+(k==='C'?'':'<path stroke-width="'+curve+'" d="M0 0h22"/>')+'<g transform="translate(11 0)" stroke-width="1.55" fill="'+(k==='C'?color:'white')+'">'+shapes[j]+'</g></g>'+txt(tx+30,ty+4,tag,'start');
       // Do not draw through the requested position for an unobserved group.
       const parts=cmp!==null&&!values.some(([x])=>x===cmp)?[values.filter(([x])=>x<cmp),values.filter(([x])=>x>cmp)]:[values];
       if(k!=='C')for(const seg of parts)if(seg.length>1)s+='<polyline points="'+seg.map(([x,y])=>xp(x)+','+yp(y)).join(' ')+'" fill="none" stroke-width="'+curve+'" stroke="'+color+'" '+(k==='B'&&!split?'stroke-dasharray="3 4"':'')+'/>';
       for(const [x,y] of values){
         s+='<g transform="translate('+xp(x)+' '+yp(y)+')" fill="'+(k==='C'?color:'white')+'" stroke="'+color+'" stroke-width="1.55"><title>'+esc(tag+' ('+x+', '+y+')')+'</title>'+shapes[j]+'</g>'
       }
       j++
    }
    return s+'</svg>'
  });
  sheet.mapping={x:head[x],y:head[y],group:g<0?null:head[g],facet:d<0?null:head[d]};
  sheet.valid=true;return pictures
 }
 function inspect(){
   const {by,at,base,head,x}=sheet;
   const select='<option value="">不设基线</option>'+[...by.keys()].map(z=>'<option value="'+esc(z)+'" '+(z===base?'selected':'')+'>'+esc(z)+'</option>').join('');
   const controls='<label>核对 '+esc(head[x])+' <input type="number" id="checkAt" step="any" placeholder="输入坐标" value="'+esc(at)+'"></label>'+(by.size>1?'<label>与谁比较 <select id="baseline">'+select+'</select></label>':'');
   const fmt=x=>Number.isFinite(x)?Number(x.toPrecision(7)).toString():'超出范围';
   const reading=tag=>by.get(tag)?.find(v=>v[0]===Number(at))?.[1];
   let text='';
   if(at!==''){
     const v=reading(base);
     for(const tag of by.keys()){
       const y=reading(tag),delta=v!=null&&y!=null?y-v:null;
       const diff=tag===base?'（基线）':!base?'':delta==null?'（无法比较）':'（差值 '+(delta>0?'+':'')+fmt(delta)+'）';
       text+='<span>'+esc(tag)+'　<b>'+(y==null?'无实测值':fmt(y))+'</b>'+diff+'</span>'
     }
   }else text='输入想比较的横坐标，仅核对这个位置的实测值。';
   return '<div class="studyCsv studyCompare">'+controls+'<div id="readings" aria-live="polite">'+text+'</div></div>'
 }
 async function downloadPy(){
    const ex=key,v=view;
    try{
      const get=async url=>{const res=await fetch(url);if(!res.ok)throw Error();return res.text()};
      const [src,spec]=await Promise.all([get(libraryPath+'scripts/framework.py?v='+release),get('examples/framework/'+ex+'/framework.json?v='+release)]);
      const code=src+'\n\n# Edit spec and rerun. These are illustrative inputs.\n'+
       'if __name__=="__main__":\n    spec=json.loads('+JSON.stringify(spec)+')\n    style=json.loads('+JSON.stringify(JSON.stringify(studioRules.frameworkStyle))+')\n    layout="'+v+'"\n'+
       '    mpl.rcParams.update({"svg.fonttype":"none","pdf.fonttype":42,"svg.hashsalt":"figure-atlas-1.3","text.usetex":False,"figure.facecolor":"white","savefig.facecolor":"white"})\n    fig=draw(spec,style,layout,validate(spec))\n    for suffix in ("pdf","svg","png"):\n        fig.savefig(Path(__file__).with_suffix("."+suffix),dpi=300,metadata={"svg":{"Date":None},"pdf":{"CreationDate":None},"png":{}}[suffix])\n';
      out(ex+'-'+v+'.py',code,'text/x-python;charset=utf-8')
    }catch{notify('未能读取源码，请稍后再试。')}
 }
 function render(){
  const d=examples[key],csv=key==='data',k=kind(),h=$('#studio');
  if(!h)return;
  $('#heading').textContent='三版试画';$('#sub').textContent='先选一个问题，再比较同一份内容的三种画法。选择会保存在当前论文中。';
  const context=book.current+'-'+key+'-'+(id()||'');
  if(last!==context){view=sheet?.demo&&csv&&!picked()&&!summary(k).total?'C':preferred();last=context}
  // Resolve the default facet before the first drawing pass.
  const form=csv?localForm():'';
  let media=[],error=err;
  if(csv&&sheet){try{media=plotData();error=''}catch(e){error=e.message}}
  const url=x=>'examples/framework/'+key+'/'+x+'.svg?v='+release;
  const pic=(x,alt)=>csv?'<img alt="'+alt+'" src="data:image/svg+xml;charset=utf-8,'+encodeURIComponent(media[variants.indexOf(x)])+'">':'<img alt="'+alt+'" src="'+url(x)+'">';
  const pref=picked()?.layout,score=summary(k),ready=!csv||sheet?.valid;
  const cur=variants.indexOf(view);
  const reading=key==='links'?(view==='A'?'圆圈和方块共同表示全部 21 对候选。方块表示后来新增的 4 条边。竖虚线左侧是前五名，其中有 3 条新增边。分数相同时按字母顺序排列，D–I 和另九对得分相同。':'前五名在第三幅图中列出。最后一幅图中，黑线表示历史合作，红实线表示命中的新增边，红虚线表示漏掉的新增边。'):'';
  h.innerHTML='<div class="studyBar">'+Object.entries(examples).map(([k,x])=>'<button data-study="'+k+'" aria-pressed="'+(k===key)+'">'+x.label+'</button>').join('')+
    '<button id="studyHistory">选择记录 · '+each().length+'</button></div>'+
    form+(csv&&ready?inspect():'')+
    (ready?'<div class="studyGrid"><div class="studyFrame">'+
    '<div class="studyTitle"><h2>'+(csv&&sheet.demo?'同样的预算下，哪种方法成功率更高？':d.title)+'</h2>'+(key==='links'?'<a href="calibration.html" style="color:var(--blue)">对照字体与线宽</a>':'')+'<button id="openBig">放大查看 ↗</button></div>'+
    '<button class="studyArt" id="largePic" aria-label="放大 '+view+' 版">'+pic(view,d.label+' · '+view+' 版')+'</button>'+
    '<div class="studyCaption"><span>'+esc(csv&&sheet.demo?'合成数据 · 切换 red 和 blue，核对预算为 20 时能否比较':d.caption)+'</span><div>'+
    (csv?'<button id="svgExport">下载 SVG</button>':'<a href="'+url(view)+'" download="'+key+'-'+view+'.svg">下载 SVG</a><a href="examples/framework/'+key+'/'+view+'.pdf?v='+release+'" download="'+key+'-'+view+'.pdf">PDF</a><button id="pythonExport">Python 源码</button>')+'</div></div></div>'+
    '<aside class="studySide"><div class="studyPickHead"><b>选构图</b><span>点小图预览</span></div>'+
    variants.map((x,i)=>'<button class="studyOpt" data-view="'+x+'" aria-pressed="'+(x===view)+'"><span class="studyThumb">'+pic(x,'预览 '+x)+'</span><span><b>'+x+' 版'+(pref===x?' · 已选':'')+'</b><small>'+esc(labels(k,key)[i])+'</small></span></button>').join('')+
    '<div class="studyAction"><button class="primary" id="chooseStudy">'+(pref===view?'取消选择':'我喜欢 '+view+' 版')+'</button><button class="neutral" id="copyStudy">用这版复制</button></div>'+
    '<p class="studyHint">'+(score.total?'这篇论文的'+score.total+' 组'+names[k]+'中，有 '+score.count+' 组选择了 '+score.best+' 版。':'同类构图会参考你以前的选择，可随时更改。')+'</p>'+
    (pref===view?'<div class="studyTags">'+Object.entries(notes).map(([key,n])=>'<button data-reason="'+key+'" aria-pressed="'+((picked().reasons||[]).includes(key))+'">'+n+'</button>').join('')+'</div>':'')+'</aside></div>':
    '<div class="studyEmpty"><h2>'+d.title+'</h2><p>'+esc(error||d.text)+'</p><button id="pickLarge" class="primary">选择本地文件</button></div>')+
    '<section class="studyNotes"><h3>'+(csv?'怎样比较':'为什么这样排')+'</h3><p>'+esc(d.text)+'</p>'+(reading?'<p>'+esc(reading)+'</p>':'')+
    (csv?'<p>支持带列名的 UTF-8 CSV，单次最多 5,000 行。切换分面查看不同数据集。各组显示各自的实测点。折线仅辅助辨认同组的点，缺失的观测不补零。预览只用于选择画法。提示词会包含所选列名、基线名、目标横坐标和布局，原始表格由你另行提供。</p>':
    '<p>三版图均由同一份合成输入通过 Python 生成。下方是画面安排的参考，期刊与配色偏好会写入给 Codex 的提示词。</p><div class="studyRefs">'+d.refs.map(i=>'<a href="#'+i+'">'+esc(i+' · '+byid.get(i)?.title)+'</a>').join('')+
    '<a href="calibration.html">查看实测和对照</a><a href="examples/framework/'+key+'/framework.json" download="'+key+'.json">编辑框架输入</a><a href="examples/framework/'+key+'/plan.md" download>构图说明</a></div>')+'</section>';
  $$('[data-study]').forEach(b=>b.onclick=()=>{key=b.dataset.study;history.replaceState(null,'',location.pathname+location.search+'#studio-'+key);render()});
  $('#studyHistory').onclick=historyDialog;
  if(csv){
    $('#localCsv').onchange=e=>ingest(e.target.files[0]);
    if($('#demoCsv'))$('#demoCsv').onclick=()=>ingest(new Blob([studioRules.sample]),true);
    if($('#checkAt'))$('#checkAt').onchange=e=>{const a=e.target.valueAsNumber;sheet.at=Number.isFinite(a)?String(a):'';render()};
    if($('#baseline'))$('#baseline').onchange=e=>{sheet.base=e.target.value;render()};
    if($('#clearData'))$('#clearData').onclick=()=>{sheet=null;err='';render()};
    if($('#pickLarge'))$('#pickLarge').onclick=()=>$('#localCsv').click();
    $$('[data-col]').forEach(b=>b.onchange=()=>{sheet[b.dataset.col]=+b.value;sheet.at='';sheet.base='';render()});
    if($('#facetFilter'))$('#facetFilter').onchange=e=>{sheet.filter=e.target.value;render()};
  }
  if(!ready)return;
  $$('[data-view]').forEach(b=>b.onclick=()=>{view=b.dataset.view;render()});
  $('#chooseStudy').onclick=()=>{if(pref===view){remove(id());notify('已撤销本组选择')}else{rememberView();render();notify('已记录 '+view+' 版，可点选喜欢的细节')}};
  $('#copyStudy').onclick=async()=>{rememberView();render();await copyToCodex(null,$('#copyStudy'))};
  $$('[data-reason]').forEach(b=>b.onclick=()=>{
    const x=picked(),set=new Set(x.reasons||[]);if(set.has(b.dataset.reason))set.delete(b.dataset.reason);else set.add(b.dataset.reason);x.reasons=[...set];persist();render()
  });
  $('#openBig').onclick=$('#largePic').onclick=()=>{popup(d.label+' · '+view+' 版','<div class="paperZoom">'+pic(view,d.label)+'</div>')};
  if(csv)$('#svgExport').onclick=()=>out('figure-'+view+'.svg',media[cur],'image/svg+xml;charset=utf-8');
  else $('#pythonExport').onclick=downloadPy;
 }
 return {render,merge,prompt,venue,get demo(){return key==='data'&&sheet?.demo},get key(){return key},set key(k){key=Object.hasOwn(examples,k)?k:'links'}};
})();
