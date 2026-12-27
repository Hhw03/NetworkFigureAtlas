"""Portable network science reference finder and plot exporter. Python 3.10+."""
import argparse
import csv
import gzip
import hashlib
import time
from functools import lru_cache
from urllib.error import HTTPError, URLError
import html
import io
import json
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlsplit
from concurrent.futures import ThreadPoolExecutor

import venue
import paper
ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references"
GROUPS = """网络导航 贪婪导航 贪心导航 路径选择 贪心路由 导航 贪心 路由 navigability navigation greedy routing
成本约束 代价约束 长程边 最优指数 最优参数 成本约束导航 cost-constrained
近邻检索 近邻搜索 向量检索 检索性能 检索效率 召回率 吞吐量 查询效率 图检索 图索引 查询耗时 ann hnsw recall qps throughput knn nearest-neighbor
延迟 尾延迟 查询延迟 latency p99
最短路 最短路径 跳数 shortest path geodesic
中心性 节点重要性 节点影响力 centrality 介数 betweenness core-periphery
社团发现 社区发现 社团 社区 模块度 模块划分 community communities modularity
网络反演 网络重构 网络重建 重构 反演 缺边 reconstruction inference
历史重构 网络历史 边到达 边首次 时间顺序 网络演化 增长 temporal reconstruction
链路预测 链接预测 缺失边 候选边 负采样 正例 共同邻居 link prediction
时序网络 动态网络 时变网络 时间网络 时序 temporal snapshots
传播动力学 传染病 传播 扩散 sir sis epidemic spreading
临界点 伪临界 相变 临界现象 临界行为 临界阈值 critical transition
相图 phase diagram phase boundary 分岔
渗流 最大连通 巨分量 巨连通 percolation
网络韧性 网络鲁棒性 瓦解 鲁棒性 抗毁性 节点移除 网络攻击 dismantling robustness resilience
幂律 度分布 标度律 幂律标度 无标度 双对数 power-law scale-free degree distribution
有限尺寸 有限尺度 标度坍缩 数据坍缩 标度塌缩 collapse finite-size scaling
理论与模拟 理论和模拟 数值模拟 理论曲线 模拟值 残差 simulations theory
邻接矩阵 热力图 热图 矩阵 相关矩阵 heatmap matrix adjacency
多层网络 多层 multiplex multilayer
高阶网络 超图 超边 higher-order hypergraph
模体 三元组 motif
随机游走 首次到达 首达 概率场 random walk first-passage
时间序列 时间趋势 需求 供需 交点 time-series
性能对比 算法对比 多数据集 多网络 基线 benchmark performance
误差棒 置信区间 不确定性 误差带 confidence intervals
精确率 召回率 精准率 precision recall PR曲线
消融实验 消融 配对 ablation paired
小世界 small-world
时空网络 空间网络 地理 交通网络 空间地图 交通 空间 spatial transport
同步 相位 同步动力学 synchronization
示意图 机制图 机制示意图 方法示意 流程图 框架图 框架 架构 schematic workflow framework architecture
双曲空间 网络几何 双曲几何 庞加莱 hyperbolic
嵌入 网络嵌入 embedding
直方图 箱线图 小提琴图 概率分布 分布图 distribution
多面板 组图 多子图 multi-panel""".lower().splitlines()

def load(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))

def records(key):
    for path in sorted(REF.glob(key+"-*.jsonl")):
        with path.open(encoding="utf-8") as f:
            for line in f:
                yield json.loads(line)

def templates():
    return load(REF/"templates.json")

def gallery():
    papers = {p["key"]:p for p in records("papers")}
    excluded = load(REF/"catalog.json")["excluded"]
    for r in records("figures"):
        if r["id"] in excluded:
            r["excluded"] = excluded[r["id"]]
        yield {**papers[r["key"]], **r}

def preferences(filename):
    if not filename:
        return {}
    d = load(Path(filename))
    return {x["id"]: {k:x.get(k,"") for k in ("vote","note","reasons")}
            for x in d.get("items",[]) if isinstance(x,dict) and isinstance(x.get("id"),str)}

def present(word, text):
    if word.isascii() and word.isalnum() and len(word)<5:
        return re.search(r"(?<![a-z])"+re.escape(word)+r"(?![a-z])",text) is not None
    return word in text

def rank(pool, query, prefs, count, venue=None, likes=False):
    q = query.lower()
    groups = [g.split() for g in GROUPS if any(present(w,q) for w in g.split())]
    words = set(re.findall(r"[a-z0-9@%.:_/-]+|[\u4e00-\u9fff]{2,}",q))
    grams = {w[i:i+2] for w in words if not w.isascii() for i in range(len(w)-1)}
    scores = []
    for r in pool:
        if r.get("excluded"):
            continue
        pref = prefs.get(r["id"],{})
        if pref.get("vote")=="reject" or (likes and pref.get("vote")!="like"):
            continue
        if venue and venue.casefold()!=r["venue"].casefold():
            continue
        s = " ".join([r["title"],*r["tags"]]).lower()
        full = " ".join([s,r["id"],r.get("paper",""),r.get("category",""),r.get("doi",""),
                         r.get("desc",""), *r.get("scenarios",[])]).lower()
        pts = sum(12 if present(w,s) else 5 for w in words if present(w,full))
        pts += min(12,2*sum(g in s for g in grams))
        pts += sum(7 if any(present(w,s) for w in g) else 3 for g in groups if any(present(w,full) for w in g))
        if q and q==r["id"].lower():
            pts+=200
        if q and not pts:
            continue
        pts += 2*(r.get("curation")=="人工选图")+6*(pref.get("vote")=="like")
        scores.append((pts,r))
    scores.sort(key=lambda p:-p[0])
    result=[]; used=set();rest=[]
    for score,r in scores:
        key=r.get("key",r["id"])
        if key in used:rest.append(r)
        else:result.append(r);used.add(key)
    return (result+rest)[:count]

def retrieve(r,folder):
    """Return a local file only after validation. Do not request user data or preferences."""
    from PIL import Image
    # Some converted SVGs have clip paths that PDF-native renderers ignore.
    # Prefer the recorded PDF crop when both are available and clipping matters.
    svg = r.get("asset_format") == "image/svg+xml"
    direct = r.get("asset") and not (svg and r.get("bbox"))
    url = r["asset"] if direct else r["source"].split("#")[0]
    u=urlsplit(url)
    if u.scheme!="https" or u.hostname not in {"pmc-oa-opendata.s3.amazonaws.com","arxiv.org","www.vldb.org"}:
        raise ValueError("unexpected reference host")
    for attempt in range(3):
        try:
            with urlopen(Request(url,headers={"User-Agent":"NetworkFigureAtlas/1.4"}),timeout=20) as response:
                data=response.read(35_000_001)
            break
        except (URLError, TimeoutError) as exc:
            if attempt==2 or (isinstance(exc,HTTPError) and exc.code not in (408,429,500,502,503,504)):
                raise
            time.sleep(1.5*(attempt+1))
    if len(data)>35_000_000:
        raise ValueError("source exceeds preview limit")
    if direct:
        if hashlib.sha256(data).hexdigest()!=r["asset_sha256"]:
            raise ValueError("source differs from recorded image")
        if svg:
            import fitz
            if u.hostname != "arxiv.org" or not u.path.startswith("/html/"):
                raise ValueError("unexpected SVG source")
            with fitz.open(stream=data,filetype="svg") as doc:
                page=doc[0]
                w,h=page.rect.width,page.rect.height
                if not (0 < min(w,h) <= max(w,h) < 100000):
                    raise ValueError("invalid SVG size")
                scale=1800/max(w,h)
                pix=page.get_pixmap(matrix=fitz.Matrix(scale,scale),colorspace=fitz.csRGB,alpha=False)
                img=Image.frombytes("RGB",(pix.width,pix.height),pix.samples)
        else:
            img=Image.open(io.BytesIO(data));img.load()
            if "A" in img.getbands() or "transparency" in img.info:
                rgba=img.convert("RGBA")
                img=Image.new("RGB",rgba.size,"white")
                img.paste(rgba,mask=rgba.getchannel("A"))
    else:
        import fitz
        with fitz.open(stream=data,filetype="pdf") as pdf:
            page=pdf[r["page"]-1]
            clip=fitz.Rect(r["bbox"]) & page.rect
            pix=page.get_pixmap(matrix=fitz.Matrix(2.3,2.3),clip=clip,colorspace=fitz.csRGB,alpha=False)
            img=Image.frombytes("RGB",(pix.width,pix.height),pix.samples)
    if min(img.size)<70:
        raise ValueError("small or empty source crop")
    out=folder/(r["id"]+".png")
    img.convert("RGB").save(out)
    return out

def citation(r):
    where = f"Fig. {r['fig']}, {r['sourceID']}"
    if r.get("page"):where += f", PDF p. {r['page']}"
    return f"{r['authors']} ({r['year']}). {r['paper']}. {r['sourceVenue']}. {r['url']} | {where}. {r['source']} | {r['license']} {r['license_url']}"

def dump(p,d):
    p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

def search(args):
    if args.preferences and not args.venue:
        args.venue=load(Path(args.preferences)).get("targetVenue") or None
    prefs=preferences(args.preferences)
    all_t=templates()
    if args.id:
        byid={r["id"]:r for r in [*gallery(),*all_t]}
        try:found=[byid[i.upper()] for i in dict.fromkeys(args.id)]
        except KeyError as e:raise SystemExit(f"Unknown figure ID {e}") from e
        refs=[r for r in found if "key" in r]; ts=[r for r in found if "module" in r]
    else:
        refs=[] if args.templates else rank(gallery(),args.task,prefs,args.limit,venue.resolve(args.venue),args.likes)
        ts=rank(all_t,args.task,prefs,args.limit if args.templates else min(args.limit,4),likes=args.likes)
    # A target journal can supply layout examples even when the topic is absent.
    # Literal search filters stay exact. This fallback belongs to auto only.
    if getattr(args,"allow_fallback",False) and args.venue and not refs and not args.id:
        name=venue.resolve(args.venue)
        allrows=list(gallery())
        wanted=venue.GUIDES.get(name,[None,None,""])[2].split()
        layout=[r for r in allrows if r["id"] in wanted and prefs.get(r["id"],{}).get("vote")!="reject"]
        if layout:
            # Prefer a quantitative comparison when the target is an evaluation.
            bench=any(w in args.task.lower() for w in ["recall","qps","吞吐","召回","精度","检索","算法","评测"])
            layout.sort(key=lambda r:(0 if bench and any(x in " ".join([r["title"],*r["tags"]]) for x in ("对比","评估","性能","误差","分布")) else 1,wanted.index(r["id"])))
            layout[0]["role"]="target_layout_only"
            refs.append(layout[0])
        other=rank(allrows,args.task,prefs,4-len(refs))
        for r in other:r["role"]="cross_venue_topic"
        refs.extend(other)
        print("目标来源缺少同题样图。版式和跨来源的主题参考分列。")
    for r in refs+ts:
        if r["id"] in prefs:r["preference"]=prefs[r["id"]]
    for r in refs:
        r["cite"]=citation(r)
        r["preview_status"]="links_only"
        print(r["id"],r["title"],r["venue"],r["year"],"Fig.",r["fig"],r["source"],r.get("role",""))
    for r in ts:
        print(r["id"],r["title"]," | ",",".join(r["fields"]))
    if not refs and not ts:
        print("无匹配。可使用两个关键词重试，或按编号检索。")
    if args.venue and not args.templates:
        name=venue.resolve(args.venue)
        profile=venue.profiles(gallery())[name]
        print(name,profile["advice"])
        if args.out:
            Path(args.out).mkdir(parents=True,exist_ok=True)
            dump(Path(args.out)/"venue.json",dict(venue=name,**profile))
    if args.fetch and len(refs)>20:
        raise SystemExit("Select at most 20 references for a preview.")
    if args.fetch and not args.out:
        raise SystemExit("--fetch requires --out DIR")
    bib="\n".join({r["key"]:r["bib"] for r in refs}.values())
    if args.bib:Path(args.bib).write_text(bib,encoding="utf-8")
    if args.out:
        target=Path(args.out);target.mkdir(exist_ok=True,parents=True)
        if args.fetch:
            def get(r):
                try:
                    r["preview"]=retrieve(r,target).name
                    r["preview_status"]="retrieved_for_review"
                except Exception as e:
                    r["preview_status"]="unavailable: "+str(e)[:190]
                print(r["id"],r["preview_status"])
            # PyMuPDF requires serialized access for PDF pages and SVGs.
            rasters=[r for r in refs if r.get("asset") and r.get("asset_format")!="image/svg+xml"]
            with ThreadPoolExecutor(max_workers=3) as pool:
                tasks=[pool.submit(get,r) for r in rasters]
                for r in refs:
                    if r not in rasters:
                        get(r)
                for task in tasks:
                    task.result()
            contact(refs,target)
        (target/"references.bib").write_text(bib,encoding="utf-8")
        dump(target/"matches.json",{"task":args.task,"figures":refs,"templates":ts})
        esc=html.escape
        body=['<!doctype html><meta charset="utf-8"><title>Network Figure Atlas</title><style>body{margin:4% auto;width:92%;max-width:1200px;background:#f5f7fa;color:#192c40;font:16px/1.6 system-ui}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,360px),1fr));gap:20px}article{background:white;padding:20px;overflow-wrap:anywhere}img{width:100%;object-fit:contain;height:280px}small{color:#415775}a{color:#1666b6}</style>',"<h1>"+esc(args.task or "Figure Atlas")+"</h1><main>"]
        for r in refs+ts:
            pic='<a href="'+esc(r["preview"])+'"><img src="'+esc(r["preview"])+'"></a>' if "preview" in r else ""
            descr='<a href="'+esc(r["source"])+'">原图与图注 ↗</a><br>'+esc(r["cite"]) if "cite" in r else esc(r["desc"])+"<br>"+esc(", ".join(r["fields"]))
            if "role" in r:
                descr=("<b>"+{"target_layout_only":"仅参考目标来源的版式","cross_venue_topic":"跨来源的同题参考"}[r["role"]]+"</b><br>")+descr
            body.append("<article>"+pic+"<h3>"+esc(r["id"]+" · "+r["title"])+"</h3><small>"+descr+"</small></article>")
        (target/"review.html").write_text("".join(body)+"</main>",encoding="utf-8")

def contact(refs,target):
    valid=[r for r in refs if r.get("preview")]
    if not valid:return
    from PIL import Image, ImageDraw, ImageFont
    n=min(2,len(valid));sheet=Image.new("RGB",(n*650,440*((len(valid)+n-1)//n)),"white")
    draw=ImageDraw.Draw(sheet);font=ImageFont.load_default(size=17)
    for j,r in enumerate(valid):
        pic=Image.open(target/r["preview"]);pic.thumbnail((625,380))
        x=j%n*650;y=j//n*440
        draw.text((x+14,y+10),r["id"]+"    Fig. "+r["fig"]+"   /   "+r["doi"],fill="#1a3049",font=font)
        sheet.paste(pic,(x+(650-pic.width)//2,y+41+(385-pic.height)//2))
    sheet.save(target/"contact.png")


@lru_cache(maxsize=2)
def dataset(group):
    f=ROOT/"assets"/f"data-{group:02}.json.gz"
    return json.loads(gzip.decompress(f.read_bytes()))

def sample(t,case):
    return dataset(t["group"])[t["id"]+"_"+str(case)]

def recipe(t, family="default", values=None):
    base=(ROOT/"scripts"/(t["module"]+".py")).read_text(encoding="utf-8")
    # Embed the shared resolver, so the downloaded file has no project imports.
    body=(ROOT/"scripts"/"paper.py").read_text(encoding="utf-8")
    source=(ROOT/"scripts"/"framework.py").read_text(encoding="utf-8")
    resolver=source[source.index("def resolve_fonts("):source.index("def typeset(")]
    base+="\nfrom matplotlib import font_manager as fm\n"+resolver+body.replace("    from framework import resolve_fonts\n","")
    base+="\nFAMILY="+repr(family)+"\nVALUES="+repr(values)+"\n"
    main='''
if __name__ == "__main__":
    import csv, sys
    from pathlib import Path
    here=Path(__file__).resolve().parent
    f=Path(sys.argv[1]) if len(sys.argv)>1 else here/(TEMPLATE+".csv")
    out=Path(sys.argv[2]) if len(sys.argv)>2 else f.with_suffix("")
    out.parent.mkdir(parents=True,exist_ok=True)
    with f.open(encoding="utf-8-sig",newline="") as fh:
        rows=list(csv.DictReader(fh))
    if not rows or not set(EXPECTED).issubset(rows[0]):
        raise SystemExit("Required CSV columns: "+", ".join(EXPECTED))
    fig=finish(draw(TEMPLATE,rows,FAMILY),FAMILY,VALUES)
    mpl.rcParams.update({"svg.fonttype":"none","pdf.fonttype":42})
    for ext in ("png","pdf","svg"):
        fig.savefig(str(out)+"."+ext,dpi=240,bbox_inches="tight",pad_inches=.1)
    plt.close(fig)
'''
    return ('# Network Figure Atlas • '+t['id']+" • "+t["title"]+"\n# "+t["desc"].replace("\n"," ")+"\n# python "+t["id"]+".py [input.csv] [output_basename]\n"+base+"\nTEMPLATE="+repr(t["id"])+"\nEXPECTED="+repr(t["fields"])+"\n"+main)

def render(args):
    import importlib
    import matplotlib as mpl
    mpl.use("Agg")
    import matplotlib.pyplot as plt
    t=next((t for t in templates() if t["id"]==args.template.upper()),None)
    if not t:raise SystemExit("Unknown template. Use T01 through T100.")
    code=t["id"]
    original=Path(args.csv).read_bytes() if args.csv else sample(t,args.case).encode("utf-8")
    raw=original.decode("utf-8-sig")
    rows=list(csv.DictReader(io.StringIO(raw)))
    if not rows or not set(t["fields"]).issubset(rows[0]):
        raise SystemExit("Required CSV columns: "+", ".join(t["fields"]))
    target=Path(args.out);target.mkdir(parents=True,exist_ok=True)
    def path(ext):return target/(code+"."+ext)
    if args.csv and path("csv").resolve()==Path(args.csv).resolve():
        raise SystemExit("Use a separate output directory so input CSV is not overwritten.")
    with mpl.rc_context():
        mod=importlib.import_module(t["module"])
        name=venue.resolve(getattr(args,"venue",None))
        family=venue.family(name)
        from calibrate import select
        profile=select(name)
        fig=paper.finish(mod.draw(code,rows,family),family,profile['values'])
        if code=="T06" and args.csv:
            depth=getattr(args,"recall_k",None)
            if depth is not None and depth<1:raise SystemExit("--recall-k must be positive")
            metric="Recall" if depth is None else "Recall@"+str(depth)
            for ax in fig.axes:ax.set_xlabel(ax.get_xlabel().replace("Recall@10",metric))
        if name:
            dump(target/"venue.json",dict(venue=name,**venue.profiles(gallery())[name]))
        mpl.rcParams.update({"svg.fonttype":"none","pdf.fonttype":42})
        for ext in ("png","pdf","svg"):
            fig.savefig(path(ext),dpi=240,bbox_inches="tight",pad_inches=.1)
        import proof
        suggestions=proof.artists(fig)
        if code=="T21":
            pos={row[v]:(float(row[v+"_x"]),float(row[v+"_y"])) for row in rows for v in ("source","target")}
            span=max((max(c)-min(c) for c in zip(*pos.values())),default=0)
            if len(pos)<=600:
                suggestions+=proof.geometry([dict(nodes=pos,edges=[(r['source'],r['target']) for r in rows],radius=max(span*.009,1.e-8))])
            else:suggestions.append("Large graph. Inspect edge overlap manually.")
        from composition import styling
        target_mm=styling(name,{},'series')['width_mm'] if name else round(fig.get_figwidth()*25.4,2)
        proof.proof(path("pdf"),target_mm,target/"review",suggestions,quiet=True)
        plt.close(fig)
    path("csv").write_bytes(original)
    source=recipe(t,family,profile["values"])
    if code=="T06" and args.csv:
        source=source.replace('Recall@10',metric)
    path("py").write_text(source,encoding="utf-8")
    origin="user_csv" if args.csv else "synthetic_demo"
    dump(path("json"),dict(template=code,title=t["title"],source=origin,venue=name,design_family=family,calibration=profile,
        scenario=None if args.csv else t["scenarios"][args.case-1],input_rows=len(rows),fields=t["fields"],
        input_sha256=hashlib.sha256(path("csv").read_bytes()).hexdigest(),assumptions=t["desc"].replace("Recall@10",metric) if code=="T06" and args.csv else t["desc"]))
    print(code,origin,t["title"],target)

def doctor(args):
    import importlib.util as util
    data=list(gallery());ts=templates()
    catalog=load(REF/"catalog.json")
    assert len(data)==len({r["id"] for r in data})==len({(r["doi"].lower(),r["fig"]) for r in data})==catalog["figures"]
    assert len({r["doi"].lower() for r in data})==catalog["papers"]
    visible=[r for r in data if r.get("asset") and not r.get("excluded")]
    assert len(visible)==catalog["previews"]==len({r["asset_sha256"] for r in visible})
    assert len({r["doi"].lower() for r in visible})==catalog["previewPapers"]
    assert all(any(r["venue"]==v for r in visible) for v in catalog["featured"])
    assert all(r.get("bbox") or r.get("asset_sha256") for r in data)
    assert [t["id"] for t in ts]==[f"T{i:02}" for i in range(1,101)]
    for t in ts:
        for case in range(1,6):
            rows=csv.reader(io.StringIO(sample(t,case)))
            assert next(rows)==t["fields"] and next(rows)
    indexed=venue.profiles(data)
    assert sum(d["figures"] for d in indexed.values())==len(data)
    assert all(any(r['venue']==k and r['id']==i for r in data) for k,d in indexed.items() for i in d['anchors'])
    with (REF/'colours.tsv').open(encoding='utf-8') as fh:
        assert {r["id"] for r in csv.DictReader(fh,delimiter='\t')}=={r["id"] for r in data}
    assert all(any(r['id']==code for r in data) for p in venue.PALETTES.values() for code in p["refs"])
    from calibrate import select
    assert len(select(None)['inputs'])>=12
    with (REF/'sample.tsv').open(encoding='utf8') as f:
        ids=[r['id'] for r in csv.DictReader(f,delimiter='\t')]
    with (REF/'measurements.tsv').open(encoding='utf8') as f:
        assert ids==[r['id'] for r in csv.DictReader(f,delimiter='\t')]
    assert len(set(ids))==len(ids) and set(ids)<={r['id'] for r in data}
    print(len(indexed),"source labels,",len(venue.GUIDES),"curated notes")
    print("OK:",len(data),"figures,",catalog["papers"],"papers,",len(visible),"web previews, 100 templates, 500 cases")
    for package in ["numpy","matplotlib","networkx","scipy","PIL","fitz"]:
        print(package,"OK" if util.find_spec(package) else "missing")


def auto(args):
    # The language agent adapts arbitrary tables. Direct replay requires named fields.
    import types
    target=Path(args.out)
    with Path(args.csv).open(encoding="utf-8-sig",newline="") as f:
        header=next(csv.reader(f),[])
    if not header or len(header)!=len(set(header)):
        raise SystemExit("Empty CSV or duplicate column names. Inspect the input table.")
    if args.preferences and not args.venue:
        args.venue=load(Path(args.preferences)).get("targetVenue") or None
    import composition, studio
    raw_preferences=load(Path(args.preferences)) if args.preferences else {}
    evidence=composition.plan(args.task,args.csv,raw_preferences,args.venue)
    target.mkdir(exist_ok=True,parents=True)
    dump(target/"plan.json",evidence)
    (target/"plan.md").write_text(studio.plan_text(evidence),encoding='utf8')
    prefs=preferences(args.preferences)
    all_t=templates()
    compatible=[t for t in all_t if set(t["fields"]).issubset(header)
                and prefs.get(t["id"],{}).get("vote")!="reject"]
    exact=[t for t in compatible if set(t["fields"])==set(header)]
    matched=exact or compatible
    ranked=rank(matched,args.task,prefs,100)
    requested=[i.upper() for i in args.id or []]
    shortlist=[t for t in compatible if t["id"] in requested]
    if not shortlist:shortlist=ranked or matched
    photo=[i for i in requested if not re.fullmatch("T[0-9]+",i)]
    search(types.SimpleNamespace(task=args.task,preferences=args.preferences,id=photo or None,
           limit=4,likes=False,templates=False,venue=args.venue,fetch=args.fetch,out=target/"refs",bib=None,allow_fallback=True))
    selection={"task":args.task,"header":header,"compatible":[t["id"] for t in compatible],
               "preferred":requested,"template":None,"status":"needs_mapping"}
    if shortlist and (len(shortlist)==1 or (ranked and shortlist==ranked and args.task.strip())):
        chosen=shortlist[0]
        selection.update(template=chosen["id"],status="draft_check_units_and_assumptions",description=chosen["desc"])
        render(types.SimpleNamespace(template=chosen["id"],csv=args.csv,out=target/"plot",case=None,venue=args.venue,recall_k=args.recall_k))
    else:
        print("请由 Codex 核对字段、单位和任务后编写映射并绘制。未代入任何合成数据。")
    palette=load(Path(args.preferences)).get("palette") if args.preferences else None
    if palette in venue.PALETTES:
        selection['palette_for_final_edit']=venue.PALETTES[palette]
    selection["plan"]="plan.json"
    if evidence["status"]=="ready":
        selection["suggested_layout"]=evidence["style"]["selected"]
        # An A/B/C choice must change the rendered result, not just metadata.
        if evidence["style"]["preference"]["votes"]:
            dest=target/"compare"
            if not dest.exists():
                studio.main(types.SimpleNamespace(csv=args.csv,out=dest,task=args.task,preferences=args.preferences,
                    venue=args.venue,choose=None,x=None,y=None,facet=None,group=None,mode=None,baseline=None,at=None,plan_only=False))
                selection["comparison"]="compare/compare.html"
    dump(target/"selection.json",selection)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(required=True)
    import studio
    studio.register(sub)
    s=sub.add_parser("search",help="rank paper figures and compatible templates locally")
    s.add_argument("task",nargs="?",default="")
    s.add_argument("--id",nargs="+")
    s.add_argument("--preferences")
    s.add_argument("--venue")
    s.add_argument("--limit",type=int,default=5,choices=range(1,21),metavar="1..20")
    s.add_argument("--likes",action="store_true")
    s.add_argument("--templates",action="store_true")
    s.add_argument("--fetch",action="store_true",help="request selected public reference images for local review")
    s.add_argument("--out")
    s.add_argument("--bib")
    s.set_defaults(func=search)
    a=sub.add_parser("auto",help="select matching data schemas and draw a draft")
    a.add_argument("task")
    a.add_argument("--venue")
    a.add_argument("--recall-k",type=int)
    a.add_argument("--csv",required=True)
    a.add_argument("--out",required=True)
    a.add_argument("--id",nargs="+")
    a.add_argument("--preferences")
    a.add_argument("--fetch",action="store_true")
    a.set_defaults(func=auto)
    r=sub.add_parser("render",help="export a portable CSV, .py, .png, .pdf, .svg and metadata")
    r.add_argument("template")
    r.add_argument("--venue")
    r.add_argument("--recall-k",type=int)
    data=r.add_mutually_exclusive_group()
    data.add_argument("--csv",help="user CSV with header")
    data.add_argument("--case",type=int,choices=range(1,6),default=1)
    r.add_argument("--out",required=True)
    r.set_defaults(func=render)
    c=sub.add_parser("palette",help="assess colour by figure tag and publication")
    c.add_argument("--tag")
    c.add_argument("--venue")
    c.add_argument("--out")
    c.set_defaults(func=venue.palette)
    v=sub.add_parser("style",help="inspect sample sizes, examples and venue notes")
    v.add_argument("venue",nargs="?")
    v.add_argument("--list",action="store_true")
    v.add_argument("--out")
    v.set_defaults(func=venue.show)
    d=sub.add_parser("doctor",help="check indexes, samples and dependencies")
    d.set_defaults(func=doctor)
    args=parser.parse_args()
    try:args.func(args)
    except (ValueError,KeyError,csv.Error,OSError) as exc:parser.error(str(exc))

if __name__=="__main__":main()

