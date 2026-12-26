"""T21 adaptation. Usage: python routes.py [T21.csv] [output_basename]

Specific to this synthetic example. Original coordinates are held fixed.
Style reference: PRL001, G. Li et al., Fig. 1, arXiv:0908.3869v1, p. 1.
The artwork is drawn entirely from T21.csv and its calculated paths.
"""
from pathlib import Path
import sys, csv, json, hashlib
import numpy as np
import networkx as nx
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import FancyArrowPatch
from matplotlib.lines import Line2D
INK, MUTED, LIGHT = '#1b3346','#617585','#cdd9df'
BLUE, RED, GREEN, GOLD, PURPLE, SKY = '#296499','#d45432','#108477','#d99930','#815ca4','#58aac9'
STYLE = {'font.family':'DejaVu Sans','font.size':10,'text.color':INK,'axes.labelcolor':INK,
         'axes.edgecolor':MUTED,'axes.spines.right':False,'axes.spines.top':False,
         'axes.linewidth':.7,'axes.titlesize':11,'axes.titleweight':'medium','axes.titlepad':9,
         'xtick.color':INK,'ytick.color':INK,'xtick.labelsize':9,'ytick.labelsize':9,
         'xtick.major.size':3,'ytick.major.size':3,'legend.frameon':False,'legend.fontsize':9,
         'figure.facecolor':'white','svg.fonttype':'none','pdf.fonttype':42}

def _graph(rows,directed=False):
    g=nx.DiGraph() if directed else nx.Graph()
    for r in rows:
        g.add_edge(r['source'],r['target'])
    return g

def _attr(rows,field):
    return {r[k]:r[k+'_'+field] for r in rows for k in ['source','target']}

def _xy(rows):
    x,y=_attr(rows,'x'),_attr(rows,'y')
    return {u:np.array([float(x[u]),float(y[u])]) for u in x}

def _fig(h=4.5,w=7.2):
    return plt.figure(figsize=(w,h))

def _net(f,p=(.035,.115,.93,.85),equal=True):
    ax=f.add_axes(p)
    ax.axis('off')
    if equal: ax.set_aspect('equal')
    return ax

def _edges(a,p,e,c=LIGHT,lw=1,alpha=1,z=1,ls='solid'):
    a.add_collection(LineCollection([(p[u],p[v]) for u,v in e],colors=c,linewidths=lw,alpha=alpha,zorder=z,linestyles=ls,capstyle='round'))

def _dots(a,p,n,c=BLUE,s=42,z=3,rim='white',lw=.7):
    pts=np.array([p[u] for u in n])
    if pts.size:
        return a.scatter(*pts.T,c=c,s=s,zorder=z,edgecolors=rim,linewidths=lw)

def _arrow(a,p,q,c=MUTED,lw=.95,rad=0,trim=6,ms=9,alpha=1,z=2):
    a.add_patch(FancyArrowPatch(p,q,arrowstyle='-|>',shrinkA=trim,shrinkB=trim,
        color=c,linewidth=lw,mutation_scale=ms,connectionstyle=f'arc3,rad={rad}',alpha=alpha,zorder=z))

def _label(a,u,pt,c='white',s=8):
    a.text(*pt,str(u),ha='center',va='center',color=c,fontsize=s,zorder=6,weight='medium')

# Use T21's projection, drawing helpers and palette. The black branch is shared.
BLUE, RED = '#1c6195', '#c74c24'
BG = '#95a6b3'
GRAY = '#d5dfe5'

def analyze(source):
    with source.open(encoding='utf-8-sig',newline='') as handle:
        rows=list(csv.DictReader(handle))
    pairs={(r['start'],r['goal']) for r in rows}
    if len(pairs)!=1: raise ValueError('Expected a single start and goal.')
    s,t=pairs.pop()
    g=_graph(rows)
    p=_xy(rows)
    assert g.number_of_edges()==len(rows) and not nx.number_of_selfloops(g)
    for row in rows:
        for end in ('source','target'):
            xy=np.array([float(row[end+'_x']),float(row[end+'_y'])])
            assert np.all(np.isfinite(xy)) and np.array_equal(p[row[end]],xy)
    assert s in g and t in g and nx.is_connected(g)
    d={u:float(np.linalg.norm(p[u]-p[t])) for u in g}
    h=nx.single_source_shortest_path_length(g,t)
    order=lambda u:(d[u],int(u))
    greedy=[s]
    while greedy[-1]!=t:
        u=greedy[-1]
        v=min(g[u],key=order)
        if d[v]>=d[u]:
            raise ValueError(f'Greedy route stalled at node {u}.')
        greedy.append(v)
    # Each optimal hop must reduce graph distance by one. Count all shortest
    # continuations via their acyclic subgraph, without materializing every path.
    counts={t:1}
    for u in sorted(g,key=h.get):
        if u!=t:
            counts[u]=sum(counts[v] for v in g[u] if h[v]==h[u]-1)
    penalty=[1+h[v]-h[u] for u,v in zip(greedy,greedy[1:])]
    if sum(penalty)!=1: raise ValueError('This example illustrates precisely one extra hop.')
    ix=penalty.index(1)
    fork=greedy[ix]
    shortest=greedy[:ix+1]
    while shortest[-1]!=t:
        u=shortest[-1]
        shortest.append(min((v for v in g[u] if h[v]==h[u]-1),key=int))
    assert len(shortest)==h[s]+1 and counts[fork]==1
    assert set(greedy[ix+1:-1]).isdisjoint(shortest[ix+1:-1])
    result=dict(dataset='Synthetic demonstration',sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        vertices=len(g),edges=len(g.edges),start=s,goal=t,directed=False,
        shortest_path_count=counts[s],shortest_path_count_after_prefix=counts[fork],
        selection='Minimum hops with longest greedy prefix, then smallest numerical node ID.',
        greedy_rule='Choose the Euclidean-nearest neighbor to the target, ties by numeric ID. Stop without a strict improvement.',
        shortest=shortest,greedy=greedy,excess_per_greedy_edge=penalty,
        fork=fork,remaining_hops_on_greedy=[h[u] for u in greedy],
        choices=[dict(node=u,distance_to_target=d[u],hops_to_target=h[u]) for u in [fork,*sorted(g[fork],key=order)]])
    return g,p,d,h,result

def draw_routes(g,p,d,h,r):
    f=_fig(3.93,7.45)
    a=_net(f,[.003,.106,.487,.811])
    b=f.add_axes([.574,.257,.405,.572])
    gr,sp=r['greedy'],r['shortest']
    s,t,root=gr[0],gr[-1],r['fork']
    ix=gr.index(root)
    left,right=gr[ix+1],sp[ix+1]
    a.set(xlim=(-.045,1.052),ylim=(-.04,1.049))
    for x,label,txt in [(.026,'a','Routes on a synthetic network'),(.534,'b',f'Choices at node {root}')]:
        f.text(x,.946,label,fontsize=12,weight='bold',va='center')
        f.text(x+.037,.946,txt,fontsize=10.5,va='center',weight='medium')
    _edges(a,p,g.edges,GRAY,.6)
    _dots(a,p,g,BG,13,lw=.42)
    # Arrows identify travel direction only. The graph is undirected.
    for nodes,col,marker in [(gr[:ix+1],INK,'o'),(sp[ix:],BLUE,'s'),(gr[ix:],RED,'o')]:
        for u,v in zip(nodes,nodes[1:]):
            _edges(a,p,[(u,v)],'white',3.6,z=3.5)
            _edges(a,p,[(u,v)],col,1.95,z=4)
            if np.linalg.norm(p[u]-p[v])>.128:
                tip=p[u]*.39+p[v]*.61
                _arrow(a,p[u],tip,col,1.0,trim=0,ms=9.4,z=4.2)
        for u in nodes[1:-1]:
            a.scatter(*p[u],marker=marker,s=36,facecolor=col,edgecolor='white',linewidth=.65,zorder=4.5)
    colors={s:INK,t:INK,root:INK,left:RED,right:BLUE}
    def selected(ax,node,xy,label):
        col=colors[node]
        sz=203 if ax is b or node in (s,t) else (80 if node==right else 127)
        ax.scatter(*xy,s=sz,c=col,marker='s' if node==right else 'o',ec='white',lw=.65,zorder=5)
        _label(ax,label,xy,s=(7.2 if len(label)>1 else 8.2) if sz>160 else 6.5)
    for u in [s,t,root,left,right]:
        selected(a,u,p[u],{s:'S',t:'T'}.get(u,u))
    xy={u:(d[u],h[u]) for u in [root,*g[root]]}
    b.set(xlim=(.512,.96),ylim=(2.68,5.32),xticks=[.55,.65,.75,.85,.95],
          yticks=[3,4,5],xlabel='Euclidean distance to T',ylabel='Minimum hops to T')
    b.set_axisbelow(True)
    b.grid(axis='y',lw=.6,color=GRAY)
    _dots(b,xy,[u for u in g[root] if u not in (left,right)],BG,s=13,lw=.42)
    for u,col in [(left,RED),(right,BLUE)]:
        _arrow(b,xy[root],xy[u],col,1.5,trim=10.75 if u==right else 9.0,ms=10,z=4)
    for u in [root,left,right]:
        selected(b,u,xy[u],u)
    b.annotate('Current',xy[root],xytext=(0,13),textcoords='offset points',ha='center',size=8,color=INK)
    for u,dy in [(left,13),(right,13)]:
        b.annotate(f'{d[u]:.3f}',xy[u],xytext=(-3 if u==right else 0,dy),textcoords='offset points',ha='center',size=8,color=colors[u])
    labels=[(INK,'o',f'Shared first {ix} hops'),(BLUE,'s',f'Shortest path ({len(sp)-1} hops)'),(RED,'o',f'Greedy routing ({len(gr)-1} hops)')]
    handles=[Line2D([],[],color=c,marker=m,ms=5,lw=1.8,label=label) for c,m,label in labels]
    f.legend(handles=handles,ncols=3,loc='lower center',bbox_to_anchor=(.5,.018),
             borderaxespad=0,columnspacing=1.85,handlelength=2.1,handletextpad=.65)
    return f

if __name__=='__main__':
    here=Path(__file__).resolve().parent
    source=Path(sys.argv[1]) if len(sys.argv)>1 else here/'T21.csv'
    base=Path(sys.argv[2]) if len(sys.argv)>2 else here/'routes'
    base.parent.mkdir(exist_ok=True,parents=True)
    data=analyze(source)
    base.with_suffix('.json').write_text(json.dumps(data[-1],indent=2)+'\n')
    with mpl.rc_context(STYLE):
        fig=draw_routes(*data)
        for ext in ('png','pdf','svg'):
            fig.savefig(base.with_suffix('.'+ext),dpi=240)
        fig.savefig(str(base)+'_small.png',dpi=84)
        plt.close(fig)
