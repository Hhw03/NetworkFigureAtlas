"""Data-dependent figure plans. All decisions and untested conditions stay in plan.json."""
import csv, io, hashlib, json, math, re
from pathlib import Path
from collections import Counter, defaultdict
import venue, calibrate

ROOT=Path(__file__).resolve().parent.parent
POLICY=json.loads((ROOT/'references/composition.json').read_text(encoding='utf8'))
LETTERS='ABC'
KINDS=('framework','series','paired','matrix','theory')
REASONS=('structure','compact','contrast','labels','colour')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_csv(file):
    data=Path(file).read_bytes()
    rows=csv.reader(io.StringIO(data.decode('utf-8-sig')),strict=True)
    cols=next(rows,[])
    if not cols or not all(k.strip() for k in cols) or len(cols)!=len(set(cols)):
        raise ValueError('Empty or duplicate column name')
    body=[]
    for i,row in enumerate(rows,2):
        if not row:continue
        if len(row)!=len(cols):raise ValueError(f'Row {i}: expected {len(cols)} fields')
        body.append(dict(zip(cols,row)))
    if not body:raise ValueError('CSV contains no observations')
    return data,cols,body


def preference(prefs,kind):
    # One vote per comparison set. A new choice replaces that set's previous vote.
    counts=Counter()
    seen=set()
    for q in reversed(prefs.get('choices',[])):
        if not isinstance(q,dict) or q.get('kind')!=kind:continue
        key=q.get('set'); vote=q.get('layout')
        if vote not in tuple(LETTERS) or not isinstance(key,str) or not key or key in seen:continue
        seen.add(key)
        # Most recent set breaks ties. Reasons are deliberate signals, not inferred dislikes.
        counts[vote]+=1
    return dict(votes=dict(counts),recommended=counts.most_common(1)[0][0] if counts else None)


def styling(name,prefs,kind,choice=None):
    name=venue.resolve(name or prefs.get('targetVenue') or None)
    cfg=dict(POLICY['venues'].get(name,POLICY['default']))
    cfg['venue']=name
    cfg['calibration']=calibrate.select(name)
    cfg['preference']=preference(prefs,kind)
    cfg['selected']=choice or cfg['preference']['recommended'] or cfg['first']
    cfg['source']='explicit' if choice else ('history' if cfg['preference']['recommended'] else 'composition')
    key=prefs.get('palette')
    if isinstance(key,str) and key in venue.PALETTES:
        pal=venue.PALETTES[key]
        if key in ('groups','methods','theory') and len(pal['hex'])>=3:
            cfg['colours']=pal['hex']
            cfg['palette']=key
        else:cfg['palette_note']='保留偏好供复核。连续色标和专用标记不能直接替代类别颜色。'
    return cfg


def suggestions(task,cols):
    # Question and observed columns both matter. Never infer a truth label or a test set.
    s=set(cols);q=task.lower(); out=[]
    for item in POLICY['questions']:
        coverage=len(s.intersection(item['fields']))
        if not (re.search(item['pattern'],q) or coverage==len(item['fields'])):continue
        out.append((int(bool(re.search(item['pattern'],q))),coverage/len(item['fields']),item))
    out.sort(key=lambda r:r[:2],reverse=True)
    if not out:return {'aim':'先确定比较对象和独立样本单位','needed':[],
                    'guard':'不要从文件顺序猜测自变量、单位、方法或对照。'}
    i=out[0][2]
    return {'aim':i['aim'],'needed':[k for k in i['fields'] if k not in s],
            'guard':i['guard'],'suggested_templates':i['templates']}


def num(row,key):
    try:x=float(row[key])
    except (KeyError,TypeError,ValueError):raise ValueError(f'Non-numeric or missing value in {key}')
    if not math.isfinite(x):raise ValueError(f'Non-finite value in {key}')
    return x


def infer(cols,mode='',x=None,y=None,group=None,facet=None):
    match=lambda keys:set(keys.split())<=set(cols)
    if mode=='paired' or (not mode and not x and match('full ablated run')):
        return 'paired',dict(x='run',y=['full','ablated'],group=None,facet=facet or ('dataset' if 'dataset' in cols else None))
    if mode=='matrix' or (not mode and not x and match('method dataset score')):
        return 'matrix',dict(x='dataset',y=['score'],group='method',facet=None)
    if mode=='theory' or (not mode and not x and match('degree theory mean')):
        return 'theory',dict(x=x or 'degree',y=['mean','theory'],group=None,facet=facet)
    if not x and not y:
        for a,b,g,f in [('recall','qps','method','dataset'),('p','observable','L',None),
                         ('time','demand capacity',None,None),('missing_fraction','ap','method','dataset'),
                         ('removed','random fixed adaptive',None,None),('epoch','training_loss validation_loss',None,None),
                         ('time','susceptible infected removed',None,None),('time','value',None,None),
                         ('x','y',None,None),('budget','recall','method','dataset')]:
            if match(a+' '+b) and not (a=='x' and ('response' in cols or 'z' in cols or 'node' in cols)):
                x,y=a,b.split()
                if not group and g in cols:group=g
                if not facet and f in cols:facet=f
                break
    if x and y:
        return 'series',dict(x=x,y=y,group=group,facet=facet)
    return 'unmapped',dict(x=None,y=[],group=None,facet=None)


def plan(task,file,prefs=None,venue_name=None,choice=None,**options):
    prefs=prefs or {}
    data,cols,rows=read_csv(file)
    question=suggestions(task,cols)
    mode=options.get('mode','')
    kind,f=infer(cols,mode,options.get('x'),options.get('y'),options.get('group'),options.get('facet'))
    p=dict(task=task,kind=kind,question=question,header=cols,rows=len(rows),
           input_sha256=digest(data),mapping=f,panels=[],checks=[],status='ready',
           style=styling(venue_name,prefs,kind,choice))
    checks=p['checks']
    def stop(msg):
        checks.append(msg);p['status']='needs_mapping';return p
    def panel(role,show,why,fields):
        p['panels'].append(dict(role=role,show=show,why=why,columns=fields))
    if kind=='unmapped':
        if question.get('suggested_templates'):
            adv=question['suggested_templates']
            import atlas
            chosen=next((t for t in atlas.templates() if t['id'] in adv and set(t['fields'])<=set(cols)),None)
            if chosen:
                panel('specialized',chosen['title'],question['aim'],chosen['fields'])
                p['template']=chosen['id']
                checks.append(question['guard'])
                return stop('使用 render '+chosen['id']+' 读取该专用表型。三版比较需要按实际研究对象另行安排。')
        return stop('没有明确的坐标映射。可指定 --x、--y、--group 和 --facet，或根据建议模板核实字段。')
    fields=[v for v in [f['x'],*f['y'],f['group'],f['facet']] if v]
    missing=[k for k in fields if k not in cols]
    if missing:return stop('缺列 '+', '.join(missing))
    if len(set(fields))!=len(fields):return stop('同一字段不能同时充当不同的绘图角色。')
    if f['group'] and len(f['y'])!=1:return stop('指定分组后只接受一个因变量，请先把数据转成长表。')
    if kind=='theory' and ('low' in cols or 'high' in cols):
        if not {'low','high'}<=set(cols):return stop('区间上下界必须同时提供。')
        f['bounds']=['low','high']
    if any(not r[k].strip() for k in fields for r in rows):return stop('有空值，先明确缺失值含义。没有补零或删行。')
    cells=defaultdict(dict);groups=[];facets=[]
    try:
        for r in rows:
            d=r[f['facet']] if f['facet'] else ''
            if d not in facets:facets.append(d)
            x=r[f['x']] if kind in ('matrix','paired') else num(r,f['x'])
            for k in f['y']:
                m=r[f['group']] if f['group'] else k
                if m not in groups:groups.append(m)
                y=num(r,k)
                if x in cells[d,m]:return stop('同一组出现重复横坐标或重复配对。请指定独立重复列或先定义汇总方法。')
                if (k=='recall' and not 0<=y<=1) or (f['x']=='recall' and not 0<=x<=1):
                    return stop('recall 必须是 0 到 1 的比例。请确认百分数单位。')
                if k=='qps' and y<0:return stop('qps 不能为负数。')
                cells[d,m][x]=y
            if f.get('bounds') and not num(r,'low')<=num(r,'mean')<=num(r,'high'):
                return stop('区间上下界与均值的顺序不符。')
    except ValueError as e:return stop(str(e))
    if len(groups)>8 or len(facets)>8:return stop('分组过多，请按科学问题拆图，未截取任何组。')
    p.update(groups=groups,facets=facets)
    base=options.get('baseline')
    if base and kind in ('theory','paired') and base!=('theory' if kind=='theory' else 'ablated'):return stop('该表型的比较基线已固定。')
    if base and base not in groups:return stop('指定的基线不存在于分组中。')
    if kind in ('paired','matrix') and options.get('at') is not None:return stop('目标横坐标选项只适用于数值曲线。')
    if kind=='paired':
        p['baseline']='ablated'
        panel('paired','同一次重复的两个读数','让读者看到组内离散和方向是否一致。',fields)
        panel('difference','full − ablated','展示所有配对差值及零线，避免仅比较均值。',f['y'])
        p['pairs']=[dict(dataset=d,count=len(cells[d,'full']),positive=sum(v>cells[d,'ablated'][i] for i,v in cells[d,'full'].items())) for d in facets]
        checks.append('仅统计符号和配对差值。确认 run 是同一划分，不由正负号推断优劣或显著性。')
    elif kind=='matrix':
        labels=list(dict.fromkeys(r['dataset'] for r in rows))
        if len(labels)>20:return stop('数据集多于 20 个，分面后再绘制。')
        panel('levels','逐数据集比较同一指标','同一行内比较方法，跨行找结论发生变化的数据集。',fields)
        missing=[(d,g) for d in labels for g in groups if d not in cells['',g]]
        p.update(datasets=labels,missing_cells=missing)
        if missing:checks.append('空格是缺失观测，未补零或推断名次。')
        if base and len(groups)>1:
            p['baseline']=base
            panel('difference','与 '+base+' 的配对差','仅限同一个数据集均有观测的方法。',['method','score'])
    else:
        if any(len(v)<2 for v in cells.values()):return stop('曲线至少需要两个不同的实测横坐标。类别比较请选矩阵。')
        if kind=='theory':
            base='theory'
            panel('prediction','理论线、测量点及原始区间','先检验绝对水平，区间定义沿用输入。',fields+f.get('bounds',[]))
        else:
            panel('levels','按 '+f['x']+' 排列的实测曲线','同一度量共轴，独立数据集分面并保留原始范围。',fields)
            if not base and len(groups)==2 and (f['y']==['demand','capacity'] or re.search('差值|反超|交点|残差|cross|gap|delta|difference|相差',task.lower())):
                base=groups[-1]
                checks.append('默认以第二条曲线为比较基准。可以用 --baseline 指定其他组。')
        if base and len(groups)>1:
            matches=[]
            for d in facets:
                for g in groups:
                    if g==base:continue
                    common=sorted(cells[d,g].keys() & cells[d,base].keys())
                    diff=[cells[d,g][v]-cells[d,base][v] for v in common]
                    sign=[common[i:i+2] for i in range(len(diff)-1) if diff[i]*diff[i+1]<0]
                    matches.append(dict(facet=d,group=g,n=len(common),sign_change_brackets=sign,
                                        observed_zero=[x for x,y in zip(common,diff) if y==0]))
            p['matching']=matches
            if any(z['n'] for z in matches):
                p['baseline']=base
                panel('difference','同一横坐标处相对于 '+base+' 的差值','零线区分方向。只有相邻实测点之间的变号区间，不能确定交叉位置。',[f['x'],*f['y']])
            if any(z['n']<2 for z in matches):checks.append('部分比较没有足够的共同观测点。该组不连线，不插值、不外推。')
        target=options.get('at')
        if target is not None:
            if not math.isfinite(target):return stop('阈值须为有限数。')
            p['at']=target
            p['at_values']=[dict(facet=d,group=g,observed=cells[d,g].get(target)) for d in facets for g in groups]
            checks.append('目标值仅取恰好命中的测量值，未命中记为 null。')
            absent=[(r['facet']+' / ' if r['facet'] else '')+r['group'] for r in p['at_values'] if r['observed'] is None]
            if absent:
                checks.append(f'目标 {target:g} 缺少实测值的组为 '+', '.join(absent)+'。避免用线段跨过缺测目标。')
                if p['style']['source']=='composition':
                    p['style'].update(selected='C',source='missing_target')
    if question.get('guard'):checks.append(question['guard'])
    p['variants']=POLICY['variants'][kind]
    return p
