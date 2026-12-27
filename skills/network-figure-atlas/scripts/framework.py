"""Editable vector diagrams. No external artwork, no random numbers, no remote calls."""
from itertools import combinations
from collections import defaultdict
from fractions import Fraction
import math, json, re
from pathlib import Path
import matplotlib as mpl
from matplotlib import pyplot as plt, font_manager as fm
from matplotlib.patches import Circle, Rectangle, FancyArrowPatch, PathPatch, Polygon
from matplotlib.path import Path as Curve

INK='#17232B'
MUTED='#485965'
LINE='#94A4AF'
FAINT='#D9E1E6'
WHITE='#FFFFFF'
# Positions are fixed illustration coordinates, not geographical measurements.
POS=dict(A=(-11,0),B=(11,0),C=(0,8),D=(0,0),E=(0,-8),
         F=(-11,-13),G=(11,-13),H=(-11,13),I=(11,13))
TRAIN='AC AD AE BC BD BE EF EG AF BG AH BI FG HI CH'
TEST='AB AG CI DI'
TYPES='graph neighbors ranking future features encode fuse predict split compare test paired text'.split()
EXAMPLES={
 'links':dict(title='Which collaborations form next?',kind='links',
              stages=[['graph','Past collaborations','9 authors, 15 links'],
                      ['neighbors','Shared collaborators','Contributions to A–B'],
                      ['ranking','Rank unseen pairs','Top 5 of 21 candidates'],
                      ['future','Check future links','Holdout only']]),
 'model':dict(title='How does a two-branch graph model make a prediction?',kind='schematic',
              stages=[['features','Graph and features','Same node order'],
                      ['encode','Parallel encoders','Structure and attributes'],
                      ['fuse','Feature fusion','Concatenate by node'],
                      ['predict','Link decoder','Score unseen pairs']]),
 'control':dict(title='Does a component help on the same test cases?',kind='schematic',
                stages=[['split','Split the data','Keep test cases apart'],
                        ['compare','Fit two models','Same training set'],
                        ['test','Score both arms','Same held-out cases'],
                        ['paired','Compare in pairs','One difference per run']])}


def example(name):
    obj=json.loads(json.dumps(EXAMPLES[name]))
    if name=='links':
        obj.update(positions=POS,train=TRAIN.split(),test=TEST.split(),pair='AB')
    return obj


def compute(z):
    """Rank training non-edges before opening test labels. RA = sum of reciprocal degrees."""
    pos=z['positions']
    if not 5<=len(pos)<=14 or any(not re.fullmatch('[A-Z]',k) for k in pos):
        raise ValueError('Use 5–14 distinct single capital letters and explicit coordinates')
    if any(len(p)!=2 or not all(math.isfinite(v) and abs(v)<=14 for v in p) for p in pos.values()):
        raise ValueError('Expected schematic coordinates between -14 and 14')
    def clean(edges):
        if not isinstance(edges,list) or not all(isinstance(e,str) and len(e)==2 and e[0]!=e[1] and set(e)<=set(pos) for e in edges):
            raise ValueError('Every link must be an undirected pair of known, distinct vertices')
        s={''.join(sorted(e)) for e in edges}
        if len(s)!=len(edges):raise ValueError('Repeated link in a split')
        return s
    train=clean(z['train'])
    nb=defaultdict(set)
    for u,v in train:nb[u].add(v);nb[v].add(u)
    scores={}
    for a,b in combinations(sorted(pos),2):
        if a+b in train:continue
        common=nb[a]&nb[b]
        scores[a+b]=sum((Fraction(1,len(nb[j])) for j in common),Fraction())
    top=sorted(scores,key=lambda e:(-scores[e],e))[:5]
    pair=''.join(sorted(z['pair']))
    if pair not in scores or len(top)<5:raise ValueError('Choose an unseen pair and at least five candidate links')
    u,v=pair
    shared={j:len(nb[j]) for j in sorted(nb[u]&nb[v])}
    if not 1<=len(shared)<=4:raise ValueError('Select a teaching pair with 1–4 common neighbours')
    test=clean(z['test'])
    if train&test:raise ValueError('Holdout overlaps training links. Supply only new links at test time.')
    return dict(top=top,shared=shared,score={k:float(v) for k,v in scores.items()},
                train=sorted(train),test=sorted(test),pair=pair,hit=[e for e in top if e in test])


def validate(spec):
    if not isinstance(spec,dict) or spec.get('kind') not in ('links','schematic'):raise ValueError('kind must be links or schematic')
    stages=spec.get('stages')
    if not isinstance(stages,list) or not 3<=len(stages)<=5:raise ValueError('Provide 3–5 ordered stages')
    for stage in stages:
        if not isinstance(stage,list) or len(stage)!=3 or not all(isinstance(s,str) for s in stage):raise ValueError('Each stage is [glyph, title, detail]')
        if stage[0] not in TYPES or not stage[1].strip():raise ValueError('Unknown or empty stage: '+str(stage[0]))
        if any(len(s)>90 or any(c<' ' for c in s) for s in stage):raise ValueError('Use a short single line per field')
    if not isinstance(spec.get('operations',{}),dict) or not all(isinstance(v,str) and len(v)<=40 for v in spec.get('operations',{}).values()):raise ValueError('Expected short strings for operations')
    if spec['kind']=='links':
        if [s[0] for s in stages]!=['graph','neighbors','ranking','future']:raise ValueError('Keep the four link stages in time order')
        return compute(spec)
    if any(s[0] in ('neighbors','ranking','future') for s in stages):
        raise ValueError('Quantitative glyphs require the explicit links data')
    return {}


def common_font(text,font):
    if re.search(r'[\u3400-\u9fff]',text):
        options=('Noto Sans CJK SC','Source Han Sans SC','Microsoft YaHei','PingFang SC','SimHei')
        avail={s.name for s in fm.fontManager.ttflist}
        for s in options:
            if s in avail:return s
        raise ValueError('Install a Chinese font such as Noto Sans CJK SC before composing Chinese text')
    try:fm.findfont(font,fallback_to_default=False);return font
    except ValueError:return 'DejaVu Sans'


class Drawing:
    def __init__(self,w,h,style,spec):
        self.fig=plt.figure(figsize=(w/25.4,h/25.4))
        self.a=self.fig.add_axes([0,0,1,1],xlim=(0,w),ylim=(0,h))
        self.a.axis('off')
        self.c,self.r,self.t=style['colours'][:3]
        self.font=common_font(json.dumps(spec['stages'],ensure_ascii=False),style['font'])
        self.x=self.y=0;self.s=1
        self.fig._nfa_geometry=[]
        self.fig._nfa_fixed=True
        self.fig._nfa_arrows=[]
    def at(self,x=0,y=0,s=1):
        self.x,self.y,self.s=x,y,s
    def p(self,x,y):return self.x+x*self.s,self.y+y*self.s
    def text(self,x,y,txt,size=7.5,c=INK,ha='center',bold=False,**kw):
        return self.a.text(*self.p(x,y),txt,va='center',ha=ha,fontsize=size,fontfamily=self.font,
                    fontweight='bold' if bold else 'normal',color=c,zorder=9,parse_math=False,**kw)
    def line(self,pts,c=LINE,l=.78,ls='-',z=1):
        self.a.plot(*zip(*(self.p(*v) for v in pts)),c=c,lw=l,ls=ls,zorder=z,solid_capstyle='round')
    def rect(self,x,y,w,h,fc='none',ec=FAINT,l=.7,z=2):
        self.a.add_patch(Rectangle(self.p(x,y),w*self.s,h*self.s,facecolor=fc,edgecolor=ec,lw=l,zorder=z))
    def node(self,x,y,txt='',fill=WHITE,stroke=MUTED,r=1.86,colour=INK):
        self.a.add_patch(Circle(self.p(x,y),r*self.s,ec=stroke,fc=fill,lw=.88,zorder=6))
        if txt:self.text(x,y,txt,6.55,colour,bold=True)
    def arrow(self,p,q,c=MUTED,l=.88,ms=8):
        self.fig._nfa_arrows.append((self.p(*p),self.p(*q)))
        self.a.add_patch(FancyArrowPatch(self.p(*p),self.p(*q),arrowstyle='-|>',mutation_scale=ms,
                                         shrinkA=0,shrinkB=0,linewidth=l,color=c,zorder=3))
    def arc(self,p,b,q,c,ls='-',l=1.3):
        path=Curve([self.p(*v) for v in (p,b,q)],[1,3,3])
        self.a.add_patch(PathPatch(path,fill=False,edgecolor=c,lw=l,ls=ls,zorder=4))
    def graph(self,z,out,mode):
        coords=z.get('positions',POS)
        edges=out.get('train',TRAIN.split())
        pair=out.get('pair','AB')
        for e in edges:
            self.line([coords[v] for v in e],c=LINE if mode!='future' else '#BFCAD1',l=.83)
        # The same coordinates identify the same authors in both panels.
        if mode=='future':
            for e in out['test']:
                p,q=(coords[v] for v in e)
                col=self.r if e in out['hit'] else MUTED
                ls='-' if e in out['hit'] else (0,(2,1.35))
                if e in ('AB','AG','DI','CI') and all(tuple(coords[j])==POS.get(j) for j in e):
                    b={'AB':(0,6.4),'AG':(-6,-13.7),'DI':(3,9),'CI':(6,7.4)}[e]
                    self.arc(p,b,q,col,ls,1.65 if e in out['hit'] else 1.0)
                else:self.line([p,q],col,1.5,ls,4)
        for v,p in coords.items():
            active=v in pair
            self.node(*p,v,self.c if active else WHITE,self.c if active else MUTED,2.05,WHITE if active else INK)
        self.fig._nfa_geometry.append(dict(nodes={k:self.p(*v) for k,v in coords.items()},edges=[tuple(e) for e in edges],radius=2.05*self.s))
    def neighbors(self,out):
        pair=out['pair']
        u,v=pair
        for (letter,degree),y in zip(out['shared'].items(),symmetric(len(out['shared']),9)):
            self.line([(-13,0),(0,y),(13,0)],self.c,1.1)
            self.node(0,y,letter,WHITE,self.c,2.07)
            self.text(0,y+3.9,'1/'+str(degree),7.1,MUTED)
        for x,i in [(-13,u),(13,v)]:self.node(x,0,i,self.c,self.c,2.12,WHITE)
        self.text(0,-14.4,'S('+u+', '+v+') = '+format(out['score'][pair],'.2f'),7.9,self.c,bold=True)
    def ranking(self,out):
        high=max(out['score'].values()) or 1
        for i,e in enumerate(out['top']):
            y=12.5-6.2*i;val=out['score'][e];c=self.c if e==out['pair'] else MUTED
            self.text(-17,y,'–'.join(e),7.35,c,ha='left',bold=e==out['pair'])
            self.rect(-8,y-1,14.4*val/high,2,c,'none')
            self.text(16.7,y,f'{val:.2f}',7.55,c,ha='right',bold=e==out['pair'])
    def matrix(self,x,y,h,w,k,col,start=0):
        for i in range(h):
            for j in range(w):
                t=((i+start)*7+j*3+(i+start)*j+2*j*j+1)%11
                c=mix(col,.17+.077*t)
                self.rect(x+j*k,y-i*k,k*.94,k*.94,c,'none')
    def icon(self,mode,spec,out):
        c,r,t=self.c,self.r,self.t
        if mode in ('graph','future'):self.graph(spec,out,mode)
        elif mode=='neighbors':self.neighbors(out)
        elif mode=='ranking':self.ranking(out)
        elif mode=='features':
            pts=[(-13,5),(-8,13),(-2,4),(7,12),(13,5),(0,10)]
            for i,j in [(0,1),(0,2),(1,5),(2,5),(2,3),(3,4),(3,5),(2,4)]:self.line([pts[i],pts[j]],MUTED,.95)
            for i,p in enumerate(pts):self.node(*p,str(i+1),c if i==2 else WHITE,c,1.82,WHITE if i==2 else c)
            self.matrix(-9.8,-1.7,6,3,2.6,r)
            self.text(4,-7.1,'X',8.6,r,bold=True)
        elif mode in ('encode','compare'):
            for i,y in enumerate((8,-8)):
                col=(c,r)[i]
                if mode=='encode':
                    pts=[(-14,y+3),(-14,y-3),(-8,y),(0,y+3),(0,y-3)]
                    for a,b in [(0,2),(1,2),(2,3),(2,4)]:self.line([pts[a],pts[b]],col,.8)
                    for pt in pts:self.node(*pt,fill=WHITE,stroke=col,r=1.25)
                    self.arrow((2.4,y),(6.4,y),col)
                    self.matrix(8,y+4,6,3,2,col,i+1)
                else:
                    for j,letter in enumerate(['A','B','C']):
                        x=-14+j*11
                        if i==1 and j==1:
                            self.line([(x-1,y),(x+7,y)],MUTED,.75,(0,(3,2)))
                        else:
                            self.rect(x,y-3,6,6,mix(col,.13),col)
                            self.text(x+3,y,letter,7.4,col,bold=True)
                        if j!=2:self.arrow((x+6.4,y),(x+10.6,y),col)
        elif mode=='fuse':
            for y,col in ((8,c),(-8,r)):
                self.matrix(-15,y+4,6,3,2,col,1 if y>0 else 2)
                self.line([(-8,y),(-3,y),(-3,0)],MUTED)
            self.arrow((-3,0),(.7,0))
            self.matrix(1.2,4.8,6,3,2.4,c,1);self.matrix(8.4,4.8,6,3,2.4,r,2)
            self.text(8.7,-10.6,'[H1 | H2]',7.9)
        elif mode=='predict':
            for y,k,col in [(9,'u',c),(-9,'v',r)]:
                self.text(-15,y,k,8.2,col,bold=True)
                for i in range(6):
                    a=(0 if y>0 else 2)+1+(i>=3)
                    j=i%3;v=(a*7+j*3+a*j+2*j*j+1)%11
                    self.rect(-11+i*3.8,y-1.7,3.55,3.4,mix(c if i<3 else r,.17+.077*v),'none')
                self.arrow((0,y*.73),(0,y*.31),MUTED)
            self.node(0,0,'',WHITE,MUTED,2.15);self.node(0,0,'',INK,INK,.32);self.arrow((3,0),(8,0))
            self.text(12,0,'s(u,v)',8.5,c,bold=True)
        elif mode=='split':
            for j in range(10):
                x=-15+3*j
                self.rect(x,5,2.65,6,MUTED if j<7 else '#93A5B3','none')
            self.line([(5.8,13),(5.8,-2)],INK,.7,'--')
            self.text(-5,0,'Train',7.5,MUTED);self.text(11,0,'Test',7.5,MUTED)
            self.arrow((-15,-6),(15,-6));self.text(0,-10,'Time',7.3)
        elif mode=='test':
            for y,txt,col in [(7,'Full',c),(-7,'Ablated',r)]:
                self.text(-16,y,txt,6.9,col,ha='left')
                for j in range(4):
                    x=-2+j*4.8
                    self.rect(x-1.9,y-2.6,3.8,5.2,WHITE,col)
                    self.text(x,y,str(j+1),6.65,col)
                    if y>0:self.line([(x,4),(x,-4)],LINE,.6,':')
        elif mode=='paired':
            for i in range(3):
                y=10-i*10
                self.text(-15,y,'Run '+str(i+1),6.9,ha='left')
                self.node(-3,y,'F',WHITE,c);self.text(1.25,y,'−')
                self.node(5.5,y,'A',WHITE,r);self.arrow((8.5,y),(11.5,y))
                self.text(14.8,y,'Δ',7.9,bold=True)
        elif mode=='text':pass


def symmetric(n,gap):return [(n-1-2*i)*gap/2 for i in range(n)]


def mix(col,s):
    return tuple(1-(1-x)*s for x in mpl.colors.to_rgb(col))


def draw(spec,style,variant,out):
    stages=spec['stages'];n=len(stages)
    cols={'A':n,'B':math.ceil(n/2),'C':1}[variant]
    rows=math.ceil(n/cols)
    w=style['width_mm']
    # A and B need space for the visual evidence: ask for double-column use if necessary.
    if cols>1:w=max(w,cols*42.0)
    if variant=='B':w=min(w,cols*68)
    if variant=='C':w=94 if w>=110 else w
    cell=w/cols
    hcell={'A':61,'B':68,'C':39}[variant]
    h=rows*hcell+(rows-1)*5+2
    d=Drawing(w,h,style,spec)
    for i,(icon,name,detail) in enumerate(stages):
        row,col=divmod(i,cols)
        cy=h-1-row*(hcell+5)-hcell/2
        count=min(n-row*cols,cols)
        cx=(col+.5)*cell+(cols-count)*cell/2
        if spec['kind']=='links':
            ab='–'.join(out['pair'])
            detail=[f"{len(spec['positions'])} authors, {len(out['train'])} links",
                    'Weights for '+ab,'Top 5 of '+str(len(out['score']))+' pairs',
                    str(len(out['hit']))+' of 5 in holdout'][i]
        d.at()
        if variant=='C':
            d.text(2.25,cy+7,chr(97+i),10.2,bold=True)
            d.text(6.5,cy+7,name,8.55,ha='left',bold=True)
            d.text(6.5,cy-.25,detail,7.35,MUTED,ha='left')
            if i<n-1:d.arrow((9,cy-7),(9,cy-17))
            d.at(w*.753,cy,1.05)
        else:
            top=cy+hcell/2-3.4
            d.text(cx-cell/2+2.25,top,chr(97+i),10.1,bold=True)
            d.text(cx+1.9,top,name,8.45,bold=True)
            if icon=='future':
                bb=cy-hcell/2+4.4
                d.line([(cx-16.6,bb),(cx-12.6,bb)],d.r,1.5)
                d.text(cx-11,bb,str(len(out['hit']))+' hits',7.4,MUTED,ha='left')
                d.line([(cx+.6,bb),(cx+4.6,bb)],MUTED,1.,(0,(2,1.35)))
                misses=len(out['test'])-len(out['hit'])
                d.text(cx+6,bb,str(misses)+(' miss' if misses==1 else ' misses'),7.4,MUTED,ha='left')
            else:d.text(cx,cy-hcell/2+4.4,detail,7.55,MUTED)
            if col<count-1:
                half=max(1.78,min(7,(cell-36)/2-1.9))
                d.arrow((cx+cell/2-half,cy),(cx+cell/2+half,cy),MUTED,1,8)
            if variant=='B' and row==0 and col==0:
                d.line([(1,cy-hcell/2-2.5),(w-1,cy-hcell/2-2.5)],FAINT,.62)
            d.at(cx,cy+.1,min(1.29,(cell-8.5)/34))
        if icon=='text':
            d.rect(-14,-7,28,14,mix(d.c,.08),d.c,.74)
            d.text(0,0,spec.get('operations',{}).get(str(i+1),'Step '+str(i+1)),8.2,d.c,bold=True)
        else:d.icon(icon,spec,out)
    return d.fig
