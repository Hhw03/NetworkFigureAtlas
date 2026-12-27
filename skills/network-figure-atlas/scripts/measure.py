"""Recompute the PDF sample or rebuild its profile from the supplied, reviewable TSV.
No article download. Input filenames are key.pdf, see references/sample.tsv.
"""
import argparse, csv, hashlib, json, math, re
from collections import Counter, defaultdict
from statistics import median
from pathlib import Path
import numpy as np
import fitz
from scipy.spatial import cKDTree

REF=Path(__file__).resolve().parents[1]/'references'
NET='node_pt edge_pt edge_L gap_pt edge_node gap_node inner_pt node_font'.split()
PLOT='axis_pt tick_pt word_pt tick_word line_pt line_axis'.split()
FIELDS=NET+PLOT+['method_pt']
COUNT='nodes edges letters axes ticks words paths'.split()
NUM=re.compile(r'[+−–-]?\d+(?:[.,]\d+)?%?')
WORD=re.compile(r'[A-Za-z]{3,}')
def table(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,delimiter='\t'))

def save(path,data,cols):
    with path.open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=cols,delimiter='\t',lineterminator='\n')
        w.writeheader()
        w.writerows(data)

def middle(a):
    return round(float(median(a)),5)

def centre(rect):
    x,y,X,Y=rect
    return ((x+X)/2,(y+Y)/2)

def light(path):
    # Approximate displayed colour on white. MuPDF has already converted device colours to RGB.
    alpha=path.get('stroke_opacity',1)
    rgb=[1-alpha*(1-x) for x in path['color']]
    def lin(t):return t/12.92 if t<=.04045 else ((t+.055)/1.055)**2.4
    y=sum(k*lin(t) for k,t in zip((.2126,.7152,.0722),rgb))
    return 116*(y**(1/3))-16 if y>216/24389 else 24389*y/27

def stroke(p,limit=3):
    return p.get('color') is not None and p.get('stroke_opacity',1)>0 and .04<=p.get('width',0)<=limit

def network(ps,spans,box,marks):
    # Four/eight cubic arcs. Merge concentric fill, outline and halo. Need supporting edges.
    candidates={}
    for p in ps:
        x,y,X,Y=p['rect']; w,h=X-x,Y-y
        if not (1.35<=w<=30 and .7<=h/w<=1/.7):continue
        arcs=[v for v in p['items'] if v[0]=='c']
        if len(arcs) not in (4,8) or math.dist(arcs[0][1],arcs[-1][-1])>.12*w:continue
        xy=centre(p['rect'])
        if any(math.dist(xy,v)<.36 for v in candidates):continue
        candidates[xy]=math.sqrt(w*h)
    if len(candidates)<3:return {}
    pts=np.array(list(candidates)); diam=np.array(list(candidates.values()))
    tree=cKDTree(pts)
    links={}
    for p in ps:
        if not stroke(p,4.5) or (p['type']!='s' and len(p['items'])>1) or len(p['items'])>10000:continue
        for v in p['items']:
            if v[0]!='l':continue
            a,b=v[1:3]
            if math.dist(a,b)<1.1:continue
            (da,db),(i,j)=tree.query([a,b])
            if i==j or da>.72*diam[i] or db>.72*diam[j]:continue
            delta=pts[j]-pts[i]; length=math.hypot(*delta)
            if length<.52*(diam[i]+diam[j]):continue
            # Reject arrows and unrelated strokes passing along the side of a circle.
            if abs(np.dot(delta,np.subtract(b,a)))/(length*math.dist(a,b))<.958:continue
            links.setdefault(tuple(sorted((int(i),int(j)))),p)
    if len(links)<3:return {}
    use=sorted({i for ij in links for i in ij})
    if len(use)<4:return {}
    d=diam[use]; xy=pts[use]
    dist,near=cKDTree(xy).query(xy,k=2)
    gaps=dist[:,1]-(d+d[near[:,1]])/2
    widths=[p['width'] for p in links.values()]
    fill=[light(p) for p in links.values()]
    wn=[p['width']*2/(diam[i]+diam[j]) for (i,j),p in links.items()]
    for i,j in links:marks.append(('line',*pts[i],*pts[j]))
    matches={}
    for v,r in zip(xy,d):marks.append(('node',*v,r/2))
    for t,s,b,_ in spans:
        if not re.fullmatch('[a-zA-Z0-9]{1,3}',t):continue
        off,i=tree.query(centre(b))
        if i in use and off<diam[i]*.31 and .27<s/diam[i]<.94:
            matches[i]=s
    ret=dict(nodes=len(use),edges=len(links),letters=len(matches),node_pt=middle(d),edge_pt=middle(widths),
        edge_L=middle(fill),gap_pt=middle(gaps),edge_node=middle(wn),gap_node=middle(gaps/d))
    if len(matches)>=3:
        ret.update(inner_pt=middle(list(matches.values())),node_font=middle([diam[i]/v for i,v in matches.items()]))
    return ret

def chart(ps,spans,box,marks,curve):
    # Numeric text must lie alongside a dark horizontal or vertical rule with at least two aligned numbers.
    numbers=[q for q in spans if NUM.fullmatch(q[0])]
    words=[q for q in spans if WORD.search(q[0]) and len(q[0])<=58]
    ticks={}; frames={}; lines=[]
    for p in ps:
        if not stroke(p) or p['type']!='s' or not box.contains(fitz.Rect(p['rect']).tl) or not box.contains(fitz.Rect(p['rect']).br):continue
        items=p['items']
        x,y,X,Y=p['rect']
        if curve and X-x>=22 and Y-y>=1 and len(items)>=3 and p['type']=='s' and not p.get('closePath'):
            if all(z[0] in ('l','c') for z in items) and all(math.dist(u[-1],v[1])<.12 for u,v in zip(items,items[1:])):
                dx=[z[-1][0]-z[1][0] for z in items]
                dy=[z[-1][1]-z[1][1] for z in items]
                if (min(dx)>=-.02 or max(dx)<=.02) and sum(abs(a*b)>.001 for a,b in zip(dx,dy))>=2:
                    lines.append(p['width'])
                    marks.append(('curve',[(i[1],i[-1]) for i in items]))
        if len(items)>5 or light(p)>68 or max(p['color'])-min(p['color'])>.08:continue
        segments=[]
        for z in items:
            if z[0]=='l':segments.append((z[1],z[2]))
            if z[0]=='re':
                a,b,c,d=z[1]
                segments.extend([((a,d),(c,d)),((a,b),(a,d))])
        for a,b in segments:
            h=abs(a[1]-b[1])<.06
            if math.dist(a,b)<22 or (not h and abs(a[0]-b[0])>.06):continue
            idx=0 if h else 1
            lo,hi=sorted((a[idx],b[idx]))
            near=[]
            for t,s,bb,_ in numbers:
                u,v=centre(bb)
                offset=(v-a[1]) if h else (a[0]-u)
                if lo-.6*s<=(u if h else v)<=hi+.6*s and .25*s<offset<3.3*s:
                    near.append((t,s,bb,offset))
            aligned=[(t,s,bb) for t,s,bb,k in near if any(uu!=bb and abs(j-k)<.55*s for _,_,uu,j in near)]
            if len(aligned)<2:continue
            frames[(*a,*b)]=p['width']
            marks.append(('axis',*a,*b))
            for t,s,bb in aligned:
                ticks[tuple(bb)]=s
                marks.append(('tick',*bb))
    ret=dict(axes=len(frames),ticks=len(ticks),paths=len(lines),words=len(words))
    if lines:ret['line_pt']=middle(lines)
    if frames:
        ret.update(axis_pt=middle(list(frames.values())),tick_pt=middle(list(ticks.values())))
        if len(words)>=2:
            ret['word_pt']=middle([z[1] for z in words])
            ret['tick_word']=round(ret['tick_pt']/ret['word_pt'],5)
        if lines:ret['line_axis']=round(ret['line_pt']/ret['axis_pt'],5)
    return ret

def inspect(page,r,overlays):
    box=fitz.Rect([float(v) for v in r['roi_pt'].split(',')])
    if not box.intersects(page.rect):raise ValueError('Region falls outside page')
    k=r['role']; marks=[]
    # In these EPS/Office exports MuPDF reports device-space widths (e.g. 25400)
    # or conflicting scale factors on adjoining panels. Keep them out of the benchmark.
    if r['id'] in ('TPAMI004','TPAMI005','TPAMI006','PRE007','VLDB001'):
        return dict(status='ambiguous_transform')
    if k=='other':return dict(status='out_of_scope')
    if len(page.get_bboxlog())>60000:return dict(status='page_path_limit')
    ps=[]; opacity={}
    for item in page.get_cdrawings(extended=True):
        depth=item['level']
        opacity={i:v for i,v in opacity.items() if i<depth}
        if item['type']=='group':opacity[depth]=item['opacity']
        if item['type'] not in ('s','f','fs') or not box.contains(centre(item['rect'])):continue
        item['stroke_opacity']=item.get('stroke_opacity',1)*math.prod(opacity.values())
        ps.append(item)
    spans=[]
    for b in page.get_text('dict',flags=0,clip=box)['blocks']:
        for line in b.get('lines',[]):
            for s in line['spans']:
                t=s['text'].strip()
                if t and '�' not in t and 2.5<=s['size']<=18:spans.append((t,s['size'],s['bbox'],s['font']))
    if k in ('dense','diagram'):m=network(ps,spans,box,marks)
    elif k in ('curve','chart'):m=chart(ps,spans,box,marks,k=='curve')
    else:
        ws=[s for t,s,b,_ in spans if WORD.search(t)]
        m=dict(words=len(ws))
        if len(ws)>=3:m['method_pt']=middle(ws)
    m['font_hint']=','.join(f for f,_ in Counter(q[3] for q in spans).most_common(2))
    m['status']='measured' if any(f in m for f in FIELDS) else (
       'image_only' if not ps and page.get_image_info() else 'no_matched_edges' if k in ('dense','diagram')
       else 'no_method_text' if k=='method' else 'no_axis_or_curve')
    if overlays and marks:overlay(page,box,marks,overlays/(r['id']+'.png'))
    return m

def overlay(page,box,marks,path):
    from PIL import Image,ImageDraw
    z=min(3,850/max(box.width,box.height))
    pm=page.get_pixmap(matrix=fitz.Matrix(z,z),clip=box)
    img=Image.frombytes('RGB',(pm.width,pm.height),pm.samples)
    draw=ImageDraw.Draw(img)
    def pt(x,y):return x*z-pm.x,y*z-pm.y
    for k,*a in marks:
        if k=='node':
            x,y,r=a;draw.ellipse([pt(x-r,y-r),pt(x+r,y+r)],outline='#de006d',width=2)
        elif k=='tick':draw.rectangle([pt(*a[:2]),pt(*a[2:])],outline='#de006d')
        elif k=='curve':
            for u,v in a[0]:draw.line([pt(*u),pt(*v)],fill='#00a651',width=2)
        else:draw.line([pt(*a[:2]),pt(*a[2:])],fill='#00afe1',width=2)
    path.parent.mkdir(exist_ok=True,parents=True);img.save(path)

def aggregate(rows):
    groups=sorted({r['venue'] for r in rows})
    data={}
    for g in ['pooled']+groups+['dense']:
        part=[r for r in rows if (r['role']=='dense' if g=='dense' else r['role']!='dense' and g in (r['venue'],'pooled'))]
        result={}
        for f in FIELDS:
            bins=defaultdict(list)
            for r in part:
                if r.get(f,'')!='':bins[r['doi']].append(float(r[f]))
            if not bins:continue
            vals=[median(v) for v in bins.values()]
            q=np.percentile(vals,[25,50,75])
            result[f]=dict(n=len(vals),figures=sum(map(len,bins.values())),q1=round(float(q[0]),5),
                           median=round(float(q[1]),5),q3=round(float(q[2]),5))
        data[g]=result
    return dict(version=1,groups=data,coverage={v:dict(
        total=len(part),used=sum(r['status']=='measured' for r in part),
        papers=len({r['doi'] for r in part}),used_papers=len({r['doi'] for r in part if r['status']=='measured'}))
        for v in groups for part in [[q for q in rows if q['venue']==v]]})

def run():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--pdf-dir',type=Path)
    a.add_argument('--out',type=Path,required=True)
    a.add_argument('--overlays',type=Path,help='Private visual review only. Do not distribute.')
    args=a.parse_args()
    rows=table(REF/'sample.tsv');args.out.mkdir(parents=True,exist_ok=True)
    if args.pdf_dir:
        cache={}
        for r in rows:
            path=args.pdf_dir/(r['key']+'.pdf')
            if path not in cache:cache[path]=hashlib.sha256(path.read_bytes()).hexdigest()
            if cache[path]!=r['sha256']:raise ValueError('Wrong PDF version for '+r['id'])
            with fitz.open(path) as doc:r.update(inspect(doc[int(r['page'])-1],r,args.overlays))
        save(args.out/'measurements.tsv',[{k:r.get(k,'') for k in ['id']+COUNT+FIELDS+['font_hint','status']} for r in rows],
             ['id']+COUNT+FIELDS+['font_hint','status'])
    else:
        measurements=table(REF/'measurements.tsv')
        if [q['id'] for q in measurements]!=[q['id'] for q in rows]:raise ValueError('Sample mismatch')
        for r,q in zip(rows,measurements):r.update(q)
    profile=aggregate(rows)
    (args.out/'calibration.json').write_text(json.dumps(profile,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print(Counter(r['status'] for r in rows))
    print(json.dumps(profile['groups']['pooled'],indent=1))

if __name__=='__main__':run()
