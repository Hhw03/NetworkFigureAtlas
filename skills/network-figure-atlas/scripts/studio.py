"""Plan, compare and replay figures. No browser upload, no learned parameters or external services."""
import json, html, shutil, argparse
from pathlib import Path
import calibrate
from composition import POLICY, plan, styling, digest, LETTERS
ROOT=Path(__file__).resolve().parents[1]


def dump(obj):
    return json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+'\n'


def handoff(p,folder,prefs):
    esc=html.escape
    cards=[]
    for k,label in zip(LETTERS,p['variants']):
        check=p['audits'][k]
        cards.append(f'''<article><div><b>{k}　{esc(label)}</b>
        <button data-id="{k}">选这一版</button></div>
        <a href="{k}/figure.svg"><img src="{k}/figure.svg" alt="{k}"></a>
        <div><a href="{k}/figure.pdf">PDF</a><a href="{k}/figure.svg">SVG</a>
        <a href="{k}/proof.png">灰度校样</a><a href="{k}/proof.json">复核 {check['flag_count']} 项</a></div></article>''')
    content=(ROOT/'assets/compare.html').read_text(encoding='utf-8')
    # Private preferences stay with the local comparison. Never inject executable markup.
    state=dict(kind=p['kind'],set=p['kind']+'-'+p['input_sha256'][:16],labels=p['variants'],
               recommendation=p['style']['selected'],preferences=prefs)
    content=content.replace('@@CARDS@@',''.join(cards)).replace('@@DATA@@',json.dumps(state,ensure_ascii=True).replace('<','\\u003c'))
    content=content.replace('@@TITLE@@',esc(p['task'] or '科研绘图'))
    (folder/'compare.html').write_text(content,encoding='utf8')


def plan_text(p):
    content=['# '+p['task']]
    if p.get('question',{}).get('aim'):content.extend(['',p['question']['aim']])
    content+=['',f"**数据**　{p.get('origin','用户提供')}"]
    for i,panel in enumerate(p['panels']):
        label=str(i+1) if p.get('calculation') else chr(97+i)
        content+=['',f"**{label}　{panel['show']}**　{panel['why']}"]
    if p['checks']:content+=['','## 复核事项','']+['- '+item for item in p['checks']]
    if p.get('variants'):
        content+=['','## 构图','',p['style']['notes'],'']
        for i,t in zip(LETTERS,p['variants']):content.append('- '+i+'　'+t)
        content+=['','首选 '+p['style']['selected']+'。同一份输入用于全部候选图。']
    st=p['style']
    content+=['','## 图稿尺度','',f"标签 {st['font']}，数字 {st['number_font']}。最终嵌入字体见各版 proof.json。"]
    if st.get('calibration'):
        m=st['calibration']
        keys=('edge_pt','diameter_pt','letter_pt','spacing','axis_pt','tick_pt') if p['kind']=='framework' else ('axis_pt','tick_pt','curve_pt')
        content+=['','按对象选用下列参数。spacing 表示最近邻中心距与节点直径之比的目标，其余单位为 pt。图幅和碰撞限制优先。','']
        for k in keys:content.append(f"- {k}　{m['values'][k]:g}")
        content+=['','完整的测量来源、论文数、四分位数和取值范围见 plan.json 的 style.calibration。']
    if p.get('at_values'):
        content+=['','## 指定横坐标的实测值','']+['- '+r['facet']+' '+r['group']+'  '+str(r['observed'] if r['observed']!=None else '无对应测量') for r in p['at_values']]
    for r in p.get('matching',[]):
        content+=['',f"{r['facet']} {r['group']} 与基线共有 {r['n']} 个横坐标。实测变号区间为 {r['sign_change_brackets']}，实测相等处为 {r['observed_zero']}。"]
    return '\n'.join(content)+'\n'


def main(args):
    dest=Path(args.out)
    prefs=json.loads(Path(args.preferences).read_text(encoding='utf-8-sig')) if args.preferences else {}
    if not isinstance(prefs,dict) or not isinstance(prefs.get('choices',[]),list):raise ValueError('Invalid preferences')
    if dest.exists() and any(dest.iterdir()):raise ValueError('Choose a new output folder. Existing files were left unchanged.')
    if args.csv:
        p=plan(args.task or '按数据构图',args.csv,prefs,args.venue,args.choose,
               x=args.x,y=args.y,facet=args.facet,group=args.group,baseline=args.baseline,at=args.at,mode=args.mode)
        p.update(input='data.csv',origin='输入表格，'+str(p['rows'])+' 行')
        data=Path(args.csv).read_bytes()
    else:
        import framework
        if any([args.x,args.y,args.facet,args.group,args.mode,args.baseline,args.at is not None]):raise ValueError('Column options require --csv')
        spec=framework.example(args.example) if args.example else json.loads(Path(args.spec).read_text(encoding='utf-8-sig'))
        info=framework.validate(spec)
        data=dump(spec).encode('utf8')
        panels=[dict(role=icon,show=name,why=detail,columns=[]) for icon,name,detail in spec['stages']]
        note=['核对箭头方向与数据依赖。示意矩阵只表示维度，不填入虚构的测量值。']
        if info:
            s=info['pair']
            panels[0]['why']=f"{len(spec['positions'])} 个节点，{len(info['train'])} 条训练边。"
            panels[1]['why']=f"以 {s} 为例。每个共同邻居贡献其度数的倒数，和为 {info['score'][s]:.4f}。"
            panels[2]['why']=f"{len(info['score'])} 对训练期未连边的节点按分数降序排列。前五为 "+'、'.join(info['top'])+'。'
            panels[3]['why']=f"前五名中有 {len(info['hit'])} 对在留出期新增。共有 {len(info['test'])} 条新增边。"
            note=['先用训练图排序，再读取留出边。分数并列时按节点对字母顺序排列，并列组内的先后没有统计意义。',
                  'A 版将第 3、4 步放在同一坐标系。方块是新增边，空心圆是未新增的候选，竖虚线分隔前五名和其余候选。B、C 版的最后一图用实线与虚线区分命中与漏掉的新增边。',
                  '示例用于解释算法。它不构成泛化性能证据。']
            bound=info['cutoff']
            if bound['last']>5:
                lo,hi=bound['hit_range']
                note.append(f"第 {bound['first']} 至 {bound['last']} 位同分，跨过第 5 位。仅改变同分顺序时，前五命中数的范围为 {lo}–{hi}。")
        p=dict(kind='framework',status='ready',task=args.task or spec.get('title','方法框架'),
               style=styling(args.venue,prefs,'framework',args.choose),panels=panels,checks=note,calculation=info,
               input='framework.json',input_sha256=digest(data),variants=POLICY['variants']['framework'],
               origin=('内置合成示例' if args.example else '用户提供的框架说明'))
        p['style']['framework_ink']={'topology':framework.INK,'accent':framework.accent(spec,p['style'])}
        p['style']['colours']=[framework.INK,p['style']['framework_ink']['accent']]
        if info:
            p['variants']=['训练网络、局部贡献、所有候选的排名与验证','四步分区对照','单栏纵排，沿步骤阅读']
    style=p['style']
    custom=getattr(args,'profile',None)
    if custom:style['calibration']=calibrate.select(style.get('venue'),custom)
    if getattr(args,'font_only',False):style.pop('calibration',None)
    if not args.plan_only:
        import framework
        style['strict_fonts']=getattr(args,'strict_fonts',False)
        framework.typeset(style)
    dest.mkdir(exist_ok=True,parents=True)
    (dest/'plan.md').write_text(plan_text(p),encoding='utf8')
    (dest/'plan.json').write_text(dump(p),encoding='utf8')
    print(p['status'],p['kind'],dest/'plan.md')
    if p['status']!='ready':
        print(*p['checks'],sep='\n')
        if not args.plan_only:raise SystemExit(2)
        return
    if args.plan_only:return
    if digest(data)!=p['input_sha256']:raise ValueError('Source changed during planning. Use a stable CSV.')
    (dest/p['input']).write_bytes(data)
    from replay import plot
    for name in ['framework.py','evidence.py','proof.py','replay.py','requirements.txt']:
        shutil.copyfile(ROOT/'scripts'/name,dest/name)
    p['audits']={v:plot(dest,p,v) for v in LETTERS}
    for k,v in p['audits'].items():
        if v['flag_count']:print(k,'inspect',v['warnings'][:3])
    p['selected_file']=p['style']['selected']+'/figure.svg'
    (dest/'plan.json').write_text(dump(p),encoding='utf8')
    handoff(p,dest,prefs)
    print('Compare',dest/'compare.html','| suggested',p['selected_file'])


def register(sub):
    for cmd,label in [('plan','inspect a table and plan evidence before rendering'),('compose','render A/B/C, review at print size and record a choice')]:
        a=sub.add_parser(cmd,help=label)
        a.add_argument('task',nargs='?',default='')
        g=a.add_mutually_exclusive_group(required=True)
        g.add_argument('--csv')
        g.add_argument('--spec',help='editable framework JSON')
        g.add_argument('--example',choices=('links','model','control'))
        a.add_argument('--mode',choices=('paired','matrix','theory'))
        for key in ('x','group','facet','baseline','venue','preferences'):a.add_argument('--'+key)
        a.add_argument('--y',nargs='+')
        a.add_argument('--at',type=float)
        a.add_argument('--out',required=True)
        a.add_argument('--choose',choices=tuple(LETTERS))
        a.add_argument('--strict-fonts',action='store_true',help='require Arial and Times New Roman when rendering')
        c=a.add_mutually_exclusive_group()
        c.add_argument('--profile',help='custom calibration.json')
        c.add_argument('--font-only',action='store_true',help='hold the previous geometry fixed for comparison')
        a.set_defaults(func=main,plan_only=cmd=='plan')
