"""Descriptions of the indexed sample. Rules of thumb, never journal policies."""
import csv, json, statistics, re
from collections import defaultdict, Counter
from functools import lru_cache
from pathlib import Path

REF=Path(__file__).resolve().parents[1]/"references"
GUIDES=json.loads((REF/"reading.json").read_text(encoding="utf-8"))
ALIASES={"nc":"Nature Communications","natcommun":"Nature Communications","cp":"Communications Physics",
         "commphys":"Communications Physics","physrevlett":"PRL","physreve":"PRE","ieeetkde":"TKDE",
         "ieeetpami":"TPAMI","pvldb":"VLDB","scirep":"Scientific Reports","scienceadvances":"Science Advances",
         "physicalreviewletters":"PRL","physicalreviewe":"PRE","ploscomputbiol":"PLOS Computational Biology",
         "networkneuroscience":"Netw Neurosci","acmkdd":"KDD"}
def norm(v):
    return re.sub(r'[^a-z0-9]+','',v.casefold())

@lru_cache(maxsize=1)
def venues():
    import atlas
    return {norm(r["venue"]):r["venue"] for r in atlas.records("papers")}

def resolve(value):
    if not value:return None
    v=norm(value)
    k=ALIASES.get(v) or venues().get(v)
    if not k:raise SystemExit("Unknown venue. Run atlas.py style --list for the indexed labels.")
    return k

def family(value):
    return GUIDES.get(resolve(value),["default"])[0]

def describe(name, rows, numbers):
    # Each DOI has the same weight in the sample, regardless of figure count.
    def summary(subset):
        groups=defaultdict(list)
        for r in subset:groups[r['doi'].lower()].append(numbers[r["id"]])
        def stat(which):
            return round(statistics.median(statistics.median(float(x[which]) for x in seq) for seq in groups.values()),3)
        return {"figures":len(subset),"papers":len(groups),**{k:stat(k) for k in ("width_height","ink_pct","chroma_pct")}}
    d=summary(rows)
    d["versions"]={key:summary([r for r in rows if r["version"]==key]) for key in sorted({r["version"] for r in rows})}
    if name in GUIDES:
        fam, title, ids, observation, advice=GUIDES[name]
        d.update(family=fam,focus=title,anchors=ids.split(),observation=observation,advice=advice)
    else:
        d.update(family="default",focus="仅样本统计",anchors=[],observation="未编写专门的读图笔记。",advice="按任务查找同类图，打开原文后决定如何画。")
    return d

def profiles(rows):
    groups=defaultdict(list)
    for r in rows:groups[r['venue']].append(r)
    with (REF/'measures.tsv').open(encoding='utf-8') as f:
        numbers={r['id']:r for r in csv.DictReader(f,delimiter='\t')}
    return {key:describe(key,rr,numbers) for key,rr in sorted(groups.items(),key=lambda x:-len(x[1]))}

def show(args):
    import atlas
    rows=list(atlas.gallery())
    if args.list:
        for k,c in Counter(r["venue"] for r in rows).most_common():
            print(k,c,"有读图笔记" if k in GUIDES else "")
        return
    key=resolve(args.venue)
    if not key: raise SystemExit("Example: atlas.py style TKDE")
    d=profiles(rows)[key]
    from composition import POLICY
    cfg=POLICY['venues'].get(key)
    if cfg:
        d['composition']=cfg
        print("三版首选",cfg["first"],"· 版式起点",cfg["width_mm"],"mm ·",cfg['font'],*cfg['colours'])
        print(cfg['notes'])
    print(key,d["focus"],"·",d["papers"],"篇",d["figures"],"图")
    print("图幅宽高比",d["width_height"],"· 着色像素占比",d["chroma_pct"],"%（按论文取中位数，非投稿要求）")
    for v,b in d["versions"].items(): print(v,b["papers"],"篇",b["figures"],"图")
    print(d["observation"],d["advice"])
    for r in rows:
        if r["id"] in d["anchors"]:print(r["id"],r["version"],"Fig.",r["fig"],r["doi"],r["source"])
    if args.out:
        path=Path(args.out);path.mkdir(parents=True,exist_ok=True)
        atlas.dump(path/"venue.json",{"venue":key,**d})

PALETTES=json.loads((REF/'palettes.json').read_text(encoding='utf-8'))
HUES='红 橙 黄 黄绿 绿 青绿 青 蓝 蓝紫 紫 品红 玫红'.split()

def hues(rows):
    """Each DOI contributes one within-paper fraction for each hue."""
    with (REF/'colours.tsv').open(encoding='utf-8') as f:
        colors={r['id']:r for r in csv.DictReader(f,delimiter='\t')}
    result={}
    for col in ('fine','solid'):
        data=defaultdict(list)
        for r in rows:
            data[r['doi'].lower()].append(colors[r['id']][col])
        shares={h:round(100*statistics.mean(sum(code in s for s in ss)/len(ss) for ss in data.values()),1)
                for code,h in zip('0123456789AB',HUES)}
        result[col]=dict(sorted(shares.items(),key=lambda x:-x[1]))
    return result

def palette(args):
    import atlas
    key=resolve(args.venue)
    rows=[r for r in atlas.gallery() if (not key or r["venue"]==key) and (not args.tag or args.tag in r["tags"])]
    if not rows:raise SystemExit("No match. Use an exact figure tag or omit --tag.")
    count=len({r['doi'].lower() for r in rows})
    stats=hues(rows)
    print(key or '全部来源',args.tag or '全部图型',len(rows),'图',count,'篇。每篇等权，色相可同时出现，单位为 %。')
    print('近白底细部',stats['fine'])
    print('色块内部',stats['solid'])
    for k,p in PALETTES.items():
        print(k,p['name'],' '.join(p['hex']),p['how'],' '.join(p['refs']))
    if args.out:
        path=Path(args.out);path.mkdir(parents=True,exist_ok=True)
        atlas.dump(path/'palette.json',dict(venue=key,tag=args.tag,figures=len(rows),papers=count,shares=stats,schemes=PALETTES))
