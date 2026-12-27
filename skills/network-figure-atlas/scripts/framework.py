"""Editable vector diagrams. No external artwork, no random numbers, no remote calls."""
from itertools import combinations
from collections import defaultdict
from fractions import Fraction
import math, json, re
from pathlib import Path
import matplotlib as mpl
from matplotlib import pyplot as plt, font_manager as fm
from matplotlib.patches import Circle, Rectangle, FancyArrowPatch, PathPatch
from matplotlib.path import Path as Curve

# Use solid structural marks. Reserve colour for an actual distinction.
INK='#000000'
WHITE='#FFFFFF'
SIGNAL='#D00000'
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
    order=sorted(scores,key=lambda e:(-scores[e],e))
    top=order[:5]
    pair=''.join(sorted(z['pair']))
    if pair not in scores or len(top)<5:raise ValueError('Choose an unseen pair and at least five candidate links')
    u,v=pair
    shared={j:len(nb[j]) for j in sorted(nb[u]&nb[v])}
    if not 1<=len(shared)<=4:raise ValueError('Select a teaching pair with 1–4 common neighbours')
    test=clean(z['test'])
    if train&test:raise ValueError('Holdout overlaps training links. Supply only new links at test time.')
    # If ties span the cutoff the hit count can depend on the tie breaker.
    cut=scores[top[-1]]
    fixed={e for e in order if scores[e]>cut}
    tied={e for e in order if scores[e]==cut}
    n=5-len(fixed)
    definite=len(test & fixed)
    minimum=definite+max(0,n-len(tied-test))
    maximum=definite+min(n,len(tied & test))
    boundary=dict(first=len(fixed)+1,last=len(fixed)+len(tied),slots=n,
                  hit_range=[minimum,maximum],ties=sorted(tied))
    return dict(top=top,order=order,cutoff=boundary,shared=shared,score={k:float(v) for k,v in scores.items()},
                train=sorted(train),test=sorted(test),pair=pair,hit=[e for e in top if e in test])


def validate(spec):
    if not isinstance(spec,dict) or spec.get('kind') not in ('links','schematic'):raise ValueError('kind must be links or schematic')
    if 'rank_title' in spec and (not isinstance(spec['rank_title'],str) or not 0<len(spec['rank_title'])<=42):
        raise ValueError('Expected a short title for the ranking panel')
    if 'accent' in spec and (not isinstance(spec['accent'],str) or not re.fullmatch(r'#[a-fA-F0-9]{6}',spec['accent'])):
        raise ValueError('Give accent as an opaque #RRGGBB colour')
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


def resolve_fonts(strict=False):
    """Only report fonts identified by their internal family, including on a fresh install."""
    import warnings
    selected={}
    for role,choices in [('label',('Arial','Liberation Sans','DejaVu Sans')),
                         ('number',('Times New Roman','Liberation Serif','DejaVu Serif'))]:
        for name in choices:
            try:
                path=fm.findfont(fm.FontProperties(family=name),fallback_to_default=False)
                if fm.FontProperties(fname=path).get_name().casefold()==name.casefold():break
            except ValueError:pass
        else:raise ValueError('Missing font: '+choices[0])
        if name!=choices[0]:
            msg=f'{choices[0]} unavailable. Selected {name} for {role}.'
            if strict:raise ValueError(msg)
            warnings.warn(msg,stacklevel=2)
        selected[role]=name
    return selected


def typeset(style):
    fonts=resolve_fonts(style.get('strict_fonts',False))
    style.update(font=fonts['label'],number_font=fonts['number'])
    return fonts


def runs(txt,font,number):
    """Separate editable runs, including numeric fractions and the model's mathematical variables."""
    math_line=txt.startswith(('S(', 's(')) or txt in ('X','u','v','[H₁ | H₂]')
    out=[]
    for token in re.findall(r'[₀-₉]|[0-9]+(?:[./,][0-9]+)*|[^0-9₀-₉]+',txt):
        if token[0] in '₀₁₂₃₄₅₆₇₈₉':
            out.append((str(ord(token[0])-ord('₀')),number,'normal',.78,-.18))
        elif token[0].isdigit():
            out.append((token,number,'normal',1,0))
        elif math_line:
            for part in re.findall('[A-Za-z]+|[^A-Za-z]+',token):
                out.append((part,number,'italic' if part[0].isalpha() else 'normal',1,0))
        else:out.append((token,common_font(token,font), 'normal',1,0))
    return out


def common_font(text,font):
    if re.search(r'[\u3400-\u9fff]',text):
        options=('Noto Sans CJK SC','Source Han Sans SC','Microsoft YaHei','PingFang SC','SimHei')
        avail={s.name for s in fm.fontManager.ttflist}
        for s in options:
            if s in avail:return s
        raise ValueError('Install a Chinese font such as Noto Sans CJK SC before composing Chinese text')
    try:fm.findfont(font,fallback_to_default=False);return font
    except ValueError:return 'DejaVu Sans'


def accent(spec,style):
    return spec.get('accent') or (style['colours'][1] if style.get('palette') else SIGNAL)


class Drawing:
    def __init__(self,w,h,style,spec):
        self.fig=plt.figure(figsize=(w/25.4,h/25.4))
        self.a=self.fig.add_axes([0,0,1,1],xlim=(0,w),ylim=(0,h))
        self.a.axis('off')
        self.c=INK
        self.r=accent(spec,style)
        self.tag_count=0
        fonts=typeset(style)
        self.font,self.number=fonts['label'],fonts['number']
        self.v=style.get('calibration',{}).get('values',{})
        self.fig._nfa_nodes=[]
        self.x=self.y=0;self.s=1
        self.fig._nfa_geometry=[]
        self.fig._nfa_fixed=True
        self.fig._nfa_arrows=[]
    def at(self,x=0,y=0,s=1):
        self.x,self.y,self.s=x,y,s
    def p(self,x,y):return self.x+x*self.s,self.y+y*self.s
    def text(self,x,y,txt,size=7.5,c=INK,ha='center',bold=False,**kw):
        from matplotlib.textpath import TextToPath
        if not txt:return
        if size in (8.5,8.3,8.15):size=self.v.get('heading_pt',size)
        pieces=runs(txt,self.font,self.number)
        weight='bold' if bold else 'normal'
        px,py=self.p(x,y)
        sizes=[]
        converter=TextToPath()
        for part,f,style,scale,_ in pieces:
            fp=fm.FontProperties(family=f,style=style,weight=weight,size=size*scale)
            sizes.append(converter.get_text_width_height_descent(part,fp,ismath=False)[0]*25.4/72)
        px-=sum(sizes)*{'center':.5,'left':0,'right':1}[ha]
        for (part,f,style,scale,off),width in zip(pieces,sizes):
            last=self.a.text(px,py+(off-.345)*size*25.4/72,part,va='baseline',ha='left',
                fontsize=size*scale,fontfamily=f,fontweight=weight,fontstyle=style,
                color=c,zorder=9,parse_math=False,**kw)
            px+=width
        return last
    def tag(self,artist,role):
        self.tag_count+=1
        artist.set_gid(f'nfa-{role}-{self.tag_count}')
        return artist
    def line(self,pts,c=INK,l=.7,ls='-',z=1,role=None):
        if role=='topology':l=self.v.get('edge_pt',l)
        line,=self.a.plot(*zip(*(self.p(*v) for v in pts)),c=c,lw=l,ls=ls,zorder=z,solid_capstyle='butt')
        if role:self.tag(line,role)
    def rect(self,x,y,w,h,fc='none',ec=INK,l=.7,z=2):
        self.a.add_patch(Rectangle(self.p(x,y),w*self.s,h*self.s,facecolor=fc,edgecolor=ec,lw=l,zorder=z))
    def node(self,x,y,txt='',fill=WHITE,stroke=INK,r=1.86,colour=INK):
        lw=self.v.get('edge_pt',.72)
        rad=r*self.s
        if txt and self.v:rad=self.v['diameter_pt']*25.4/144
        elif not txt and r==1.25 and self.v:rad=self.v['plain_pt']*25.4/144
        self.a.add_patch(self.tag(Circle(self.p(x,y),rad,ec=stroke,fc=fill,lw=lw,zorder=6),'node'))
        if txt:
            art=self.text(x,y,txt,self.v.get('letter_pt',7.1),colour,bold=fill==INK)
            self.fig._nfa_nodes.append((self.p(x,y),rad,lw,art))
    def arrow(self,p,q,c=INK,l=.88,ms=8):
        self.fig._nfa_arrows.append((self.p(*p),self.p(*q)))
        self.a.add_patch(FancyArrowPatch(self.p(*p),self.p(*q),arrowstyle='-|>',mutation_scale=ms,
                                         shrinkA=0,shrinkB=0,linewidth=l,color=c,zorder=3))
    def arc(self,p,b,q,c,ls='-',l=1.3):
        path=Curve([self.p(*v) for v in (p,b,q)],[1,3,3])
        self.a.add_patch(self.tag(PathPatch(path,fill=False,edgecolor=c,lw=l,ls=ls,zorder=4),'new'))
    def graph(self,z,out,mode):
        coords=z.get('positions',POS)
        # Only a uniform scale of explicit illustration coordinates. No changes to data-space layouts.
        if self.v:
            from statistics import median
            nn=[min(math.dist(p,q) for u,q in coords.items() if u!=v) for v,p in coords.items()]
            goal=self.v['spacing']*self.v['diameter_pt']*25.4/72
            target=goal/max(median(nn),.01)
            self.s=min(self.s*1.035,max(self.s*.85,self.s**.7*target**.3))
        edges=out.get('train',TRAIN.split())
        pair=out.get('pair','AB')
        for e in edges:
            self.line([coords[v] for v in e],c=INK,l=.68,role='topology')
        # The same coordinates identify the same authors in both panels.
        held=[]
        if mode=='future':
            for e in out['test']:
                p,q=(coords[v] for v in e)
                col=self.r
                ls='-' if e in out['hit'] else (0,(2,1.35))
                if e in ('AB','AG','DI','CI') and all(tuple(coords[j])==POS.get(j) for j in e):
                    b={'AB':(0,6.4),'AG':(-6,-13.7),'DI':(7.5,5.8),'CI':(4,12.5)}[e]
                    self.arc(p,b,q,col,ls,1.4 if e in out['hit'] else 1.15)
                    held.append((e,[self.p(*v) for v in (p,b,q)]))
                else:
                    self.line([p,q],col,1.3,ls,4,'new')
                    held.append((e,[self.p(*v) for v in (p,q)]))
        for v,p in coords.items():
            active=v in pair
            self.node(*p,v,self.c if active else WHITE,INK,2.05,WHITE if active else INK)
        self.fig._nfa_geometry.append(dict(held=held,nodes={k:self.p(*v) for k,v in coords.items()},edges=[tuple(e) for e in edges],radius=(self.v['diameter_pt']+self.v['edge_pt'])*25.4/144 if self.v else 2.05*self.s))
    def neighbors(self,out,score=True):
        pair=out['pair']
        u,v=pair
        spacing=7.1 if len(out['shared'])==4 else 9
        if len(out['shared'])<4 and self.v:
            pitch=self.v['spacing']*self.v['diameter_pt']*25.4/(72*self.s)
            spacing=min(9.35,max(8.1,math.sqrt(9*pitch)))
        for (letter,degree),y in zip(out['shared'].items(),symmetric(len(out['shared']),spacing)):
            for x in (-13,13):self.line([(x,0),(0,y)],INK,.68,role='topology')
            self.node(0,y,letter,WHITE,self.c,2.07)
            self.text(0,y+(3.65 if spacing<8 else 4.15),'1/'+str(degree),7.4)
        for x,i in [(-13,u),(13,v)]:self.node(x,0,i,self.c,self.c,2.12,WHITE)
        if score:
            value=sum((Fraction(1,k) for k in out['shared'].values()),Fraction())
            eq='=' if Fraction(f'{float(value):.2f}')==value else '≈'
            self.text(0,-15.25 if spacing<8 else -14.4,f'S({u}, {v}) {eq} {float(value):.2f}',7.8)
    def ranking(self,out):
        high=max(out['score'].values()) or 1
        for i,e in enumerate(out['top']):
            y=12.5-6.2*i;val=out['score'][e];c=self.c if e==out['pair'] else INK
            self.text(-17,y,'–'.join(e),7.35,c,ha='left',bold=e==out['pair'])
            self.rect(-8,y-.64,14.4*val/high,1.28,c,'none')
            self.text(16.7,y,f'{val:.2f}',7.55,c,ha='right',bold=e==out['pair'])
    def matrix(self,x,y,h,w,k,col):
        # Shape is known, entries are not. Avoid synthesizing a heat map.
        self.rect(x,y-(h-1)*k,w*k,h*k,WHITE,col,.69)
        for i in range(1,h):
            v=y+k-i*k
            self.line([(x,v),(x+w*k,v)],col,.44,z=3)
        for j in range(1,w):
            u=x+j*k
            self.line([(u,y-(h-1)*k),(u,y+k)],col,.44,z=3)
    def icon(self,mode,spec,out):
        c,r=self.c,self.r
        if mode in ('graph','future'):self.graph(spec,out,mode)
        elif mode=='neighbors':self.neighbors(out)
        elif mode=='ranking':self.ranking(out)
        elif mode=='features':
            pts=[(-13,5),(-8,13),(-2,4),(7,12),(13,5),(0,10)]
            for i,j in [(0,1),(0,2),(1,5),(2,5),(2,3),(3,4),(3,5),(2,4)]:self.line([pts[i],pts[j]],INK,.68,role='topology')
            for i,p in enumerate(pts):self.node(*p,str(i+1),WHITE,c,1.88,c)
            self.matrix(-9.8,-1.7,6,3,2.6,r)
            self.text(5,-7.6,'X',8.6,r)
        elif mode in ('encode','compare'):
            for i,y in enumerate((8,-8)):
                col=(c,r)[i]
                if mode=='encode':
                    pts=[(-14,y+3),(-14,y-3),(-8,y),(0,y+3),(0,y-3)]
                    for a,b in [(0,2),(1,2),(2,3),(2,4)]:self.line([pts[a],pts[b]],INK,.68,role='topology')
                    for pt in pts:self.node(*pt,fill=WHITE,stroke=col,r=1.25)
                    self.arrow((2.4,y),(6.4,y),col)
                    self.matrix(8,y+4,6,3,2,col)
                else:
                    for j,letter in enumerate(['A','B','C']):
                        x=-14+j*11
                        if i==1 and j==1:continue
                        else:
                            self.rect(x,y-3,6,6,WHITE,col)
                            self.text(x+3,y,letter,7.4,col,bold=True)
                        if j!=2:self.arrow((x+6.4,y),(x+(21.6 if i==1 else 10.6),y),col)
        elif mode=='fuse':
            for y,col in ((8,c),(-8,r)):
                self.matrix(-15,y+4,6,3,2,col)
                self.line([(-8,y),(-3,y),(-3,0)],INK)
            self.arrow((-3,0),(.7,0))
            self.matrix(1.2,4.8,6,3,2.4,c);self.matrix(9.2,4.8,6,3,2.4,r)
            self.text(9,-10.6,'[H₁ | H₂]',7.9)
        elif mode=='predict':
            for y,k in [(9,'u'),(-9,'v')]:
                self.text(-15,y,k,8.2,INK)
                self.matrix(-11,y-1.7,1,3,3.45,c)
                self.matrix(.1,y-1.7,1,3,3.45,r)
                self.arrow((0,y*.73),(0,y*.31),INK)
            self.node(0,0,'',WHITE,INK,2.15);self.node(0,0,'',INK,INK,.32);self.arrow((3,0),(8,0))
            self.text(12.3,0,'s(u, v)',7.8)
        elif mode=='split':
            for j in range(10):
                x=-15+3*j
                self.rect(x,5,2.4,6,INK if j<7 else WHITE,INK,.55)
            self.line([(5.7,13),(5.7,-2)],INK,.7,'--')
            self.text(-5,0,'Train',7.5,INK);self.text(11,0,'Test',7.5,INK)
            self.arrow((-15,-6),(15,-6));self.text(0,-10,'Time',7.3)
        elif mode=='test':
            for y,txt,col in [(7,'Full',c),(-7,'Ablated',r)]:
                self.text(-16,y,txt,6.9,col,ha='left')
                for j in range(4):
                    x=-2+j*4.8
                    self.rect(x-1.9,y-2.6,3.8,5.2,WHITE,col)
                    self.text(x,y,str(j+1),6.65,col)
                    if y>0:self.line([(x,4),(x,-4)],INK,.6,':')
        elif mode=='paired':
            for i in range(3):
                y=10-i*10
                self.text(-15,y,'Run '+str(i+1),6.9,ha='left')
                self.node(-3,y,'F',WHITE,c);self.text(1.25,y,'−')
                self.node(5.5,y,'A',WHITE,r);self.arrow((8.5,y),(11.5,y))
                self.text(14.8,y,'Δ',7.9,bold=True)
        elif mode=='text':pass



def plot_links(spec, style, out):
    """Pair-level mechanism and ranked evidence. Keep all non-edges, including ties."""
    w=max(style["width_mm"],168)
    h=54
    d=Drawing(w,h,style,spec)
    name=spec['stages']
    u,v=out['pair']
    for x,letter,heading in [(1.9,'a',name[0][1]),(47.2,'b',name[1][1]),(94.3,'c',spec.get('rank_title','Ranked pairs'))]:
        d.text(x,51,letter,10.4,bold=True)
        d.text(x+4,51,heading,8.5,ha='left')
    d.at(21.6,27.1,1.18)
    d.graph(spec,out,'graph')
    d.at(68.0,27.1,1.19)
    d.neighbors(out,score=False)
    d.at()
    d.text(21.6,4.1,f"{len(spec['positions'])} authors, {len(out['train'])} links",7.5)
    value=sum((Fraction(1,k) for k in out['shared'].values()), Fraction())
    formula=f"S({u}, {v}) = {value}"
    if Fraction(f'{float(value):.2f}')!=value:formula+=f" ≈ {float(value):.2f}"
    elif value.denominator!=1:formula+=f" = {float(value):.2f}"
    d.text(68,4.1,formula,7.7)
    # The tie order is fixed before any labels are read, including the top-five cutoff.
    ordered=out["order"]
    keep=set(out["test"])
    n=len(ordered)
    l,r=106.8,w-2.8
    b,t=10.6,46.8
    ax=d.fig.add_axes([l/w,b/h,(r-l)/w,(t-b)/h])
    ax.spines[['top','right']].set_visible(False)
    rule=d.v.get('axis_pt',.65)
    ax.spines[['bottom','left']].set_linewidth(rule)
    ax.spines[['bottom','left']].set_color(INK)
    ax.tick_params(width=rule,length=2.5,pad=2.2,labelsize=d.v.get('tick_pt',6.9),colors=INK)
    ax.set_xlim(.25,n+.7)
    peak=max(out['score'].values())
    step=next(s for s in (.05,.1,.2,.25,.5,1,2,5,10) if peak/s<=4.6)
    yticks=[i*step for i in range(1+int(peak*1.05/step))]
    ax.set_yticks(yticks,[f"{q:g}" for q in yticks])
    ax.set_ylim(-.06*peak,1.20*peak)
    dx=5 if n<=28 else (10 if n<60 else 20)
    xt=[1]+list(range(dx,n+1,dx)) if n>=9 else [1,3,5]
    ax.set_xticks(xt)
    for lab in [*ax.get_xticklabels(),*ax.get_yticklabels()]:
        lab.set_fontfamily(d.number)
    rank_label="Rank (ties by pair ID)" if out['cutoff']['last']>5 else "Rank"
    ax.set_xlabel(rank_label,labelpad=1.9,fontsize=7.6,fontfamily=d.font,color=INK)
    ax.set_ylabel("Score",labelpad=1.8,fontsize=7.6,fontfamily=d.font,color=INK)
    if n>5:
        ax.axvline(5.5,lw=.55,ls=(0,(4.5,3.5)),color=INK,zorder=0)
    ms=min(4.1,(r-l)*2.8/(n+1)*.75)
    for observed in (False,True):
        ranks=[j for j,e in enumerate(ordered,1) if (e in keep)==observed]
        scores=[out["score"][ordered[j-1]] for j in ranks]
        color=d.r if observed else INK
        ax.plot(ranks,scores,ls='none',marker='s' if observed else 'o',ms=ms if observed else ms*.87,
                mfc=color if observed else WHITE,mec=color,mew=.7,label='New link' if observed else 'No new link',zorder=3)
    if any(v>.63*peak for v in (out['score'][e] for e in ordered[int(n*.54):])):
        ax.set_ylim(-.06*peak,1.58*peak)
    handles,labels=ax.get_legend_handles_labels()
    legend=ax.legend(handles[::-1],labels[::-1],loc='upper right',frameon=False,
              borderaxespad=.18,borderpad=.15,labelspacing=.42,handletextpad=.3,
              handlelength=1.1,prop={'family':d.font,'size':7.05})
    label_outcomes(d,ax,ordered,keep,out['score'],legend,ms)
    return d.fig


def label_outcomes(d,ax,ordered,keep,scores,legend,mark_size):
    """Place short labels in free space. Never nudge or reorder the points."""
    from matplotlib.transforms import Bbox
    fig=d.fig
    fig.canvas.draw()
    renderer=fig.canvas.get_renderer()
    px=fig.dpi/72
    # Only this panel and its own marks participate in these checks.
    pad=(mark_size/2+1.5)*px
    protect=[]
    for i,e in enumerate(ordered,1):
        x,y=ax.transData.transform((i,scores[e]))
        protect.append(Bbox.from_extents(x-pad,y-pad,x+pad,y+pad))
    if len(ordered)>5:
        x=ax.transData.transform((5.5,0))[0]
        protect.append(Bbox.from_extents(x-1.2*px,ax.bbox.y0,x+1.2*px,ax.bbox.y1))
    protect.append(legend.get_window_extent(renderer).padded(px))
    fig._nfa_guards=protect[:]
    if len(keep)>7 or len(ordered)>32:return
    for j,e in enumerate(ordered,1):
        if e not in keep:continue
        a=ax.annotate('–'.join(e),(j,scores[e]),xytext=(0,0),textcoords='offset points',
                      va='center',ha='center',fontsize=6.9,fontfamily=d.font,color=INK)
        for dx,dy in [(0,9),(6,9),(-5,9),(0,-9),(-6,-9),(6,-9),(12,0),(-12,0),(9,9),(-9,-9)]:
            a.set_position((dx,dy))
            b=a.get_window_extent(renderer).padded(.65*px)
            if not ax.bbox.contains(b.x0,b.y0) or not ax.bbox.contains(b.x1,b.y1):continue
            if not any(b.overlaps(old) for old in protect):
                protect.append(b)
                a._nfa_outcome=True
                break
        else:a.remove()



def symmetric(n,gap):return [(n-1-2*i)*gap/2 for i in range(n)]


def draw(spec,style,variant,out):
    if spec['kind']=='links' and variant=='A':return plot_links(spec,style,out)
    stages=spec['stages'];n=len(stages)
    cols={'A':n,'B':math.ceil(n/2),'C':1}[variant]
    rows=math.ceil(n/cols)
    w=style['width_mm']
    # A and B need space for the visual evidence: ask for double-column use if necessary.
    if cols>1:w=max(w,cols*42.0)
    if variant=='B':w=min(w,cols*68)
    if variant=='C':w=94 if w>=110 else w
    cell=w/cols
    hcell={'A':51,'B':57,'C':39}[variant]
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
            d.text(6.5,cy+7,name,8.3,ha='left')
            d.text(6.5,cy-.25,detail,7.35,INK,ha='left')
            if icon=='future':
                d.line([(6.5,cy-6.5),(11,cy-6.5)],d.r,1.35)
                d.text(12.2,cy-6.5,'Hit',7.15,ha='left')
                d.line([(20.7,cy-6.5),(25.2,cy-6.5)],d.r,1.15,(0,(2,1.35)))
                d.text(26.4,cy-6.5,'Miss',7.15,ha='left')
            if i<n-1 and spec['kind']!='links':d.arrow((9,cy-7),(9,cy-17))
            d.at(w*.753,cy,1.05)
        else:
            top=cy+hcell/2-3.4
            d.text(cx-cell/2+2.25,top,chr(97+i),10.1,bold=True)
            d.text(cx-cell/2+6.5,top,name,8.15,ha='left')
            if icon=='future':
                bb=cy-hcell/2+4.4
                d.line([(cx-16.6,bb),(cx-12.6,bb)],d.r,1.5)
                d.text(cx-11,bb,str(len(out['hit']))+(' hit' if len(out['hit'])==1 else ' hits'),7.4,INK,ha='left')
                d.line([(cx+.6,bb),(cx+4.6,bb)],d.r,1.15,(0,(2,1.35)))
                misses=len(out['test'])-len(out['hit'])
                d.text(cx+6,bb,str(misses)+(' miss' if misses==1 else ' misses'),7.4,INK,ha='left')
            else:d.text(cx,cy-hcell/2+4.4,detail,7.55,INK)
            if col<count-1 and spec['kind']!='links':
                half=max(1.78,min(7,(cell-36)/2-1.9))
                d.arrow((cx+cell/2-half,cy),(cx+cell/2+half,cy),INK,1,8)
            d.at(cx,cy+.1,min(1.29,(cell-8.5)/34))
        if icon=='text':
            d.rect(-14,-7,28,14,WHITE,d.c,.74)
            d.text(0,0,spec.get('operations',{}).get(str(i+1),'Step '+str(i+1)),8.2,d.c,bold=True)
        else:d.icon(icon,spec,out)
    return d.fig
