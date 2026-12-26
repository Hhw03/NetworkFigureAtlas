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
from matplotlib.lines import Line2D
INK, MUTED, LIGHT = '#222222','#2d2d2d','#cccccc'
STYLE = {'font.family':'sans-serif','font.sans-serif':['Liberation Sans','Arial','DejaVu Sans'],'font.size':10,'text.color':INK,'axes.labelcolor':INK,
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

def _net(f,p=(.035,.115,.93,.85),equal=True):
    ax=f.add_axes(p)
    ax.axis('off')
    if equal: ax.set_aspect('equal')
    return ax

def _edges(a,p,e,c=LIGHT,lw=1,alpha=1,z=1,ls='solid'):
    a.add_collection(LineCollection([(p[u],p[v]) for u,v in e],colors=c,linewidths=lw,alpha=alpha,zorder=z,linestyles=ls,capstyle='round'))

def _dots(a,p,n,c=INK,s=42,z=3,rim='white',lw=.7):
    pts=np.array([p[u] for u in n])
    if pts.size:
        return a.scatter(*pts.T,c=c,s=s,zorder=z,edgecolors=rim,linewidths=lw)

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
    # For this one case, keep spatial coordinates and number the two alternatives.
    f=plt.figure(figsize=(7.1,3.34))
    a=_net(f,[.02,.106,.445,.842])
    b=f.add_axes([.607,.217,.367,.666])
    gr,sp=r['greedy'],r['shortest']
    s,t,root=gr[0],gr[-1],r['fork']
    ix=gr.index(root)
    left,right=gr[ix+1],sp[ix+1]
    hot,base='#B1333E','#1A1A1A'
    a.set(xlim=(-.045,1.052),ylim=(-.04,1.049))
    for x,label in [(.015,'a'),(.512,'b')]:
        f.text(x,.925,label,fontsize=12,weight='bold')
    _edges(a,p,g.edges,'#bebfc0',.48)
    _dots(a,p,g,'#838687',11,lw=.38)
    for nodes,col,mark,ls in [(sp,base,'s','-'),(gr[ix:],hot,'o','--')]:
        arr=np.array([p[u] for u in nodes])
        a.plot(*arr.T,'-',c='white',lw=3,zorder=3)
        a.plot(*arr.T,ls=ls,marker=mark,ms=4.2,mew=.52,mec='white',c=col,lw=1.6,zorder=4)
    for u,tag in [(s,'S'),(t,'T'),(root,root),(left,left),(right,right)]:
        xy=p[u]
        a.scatter(*xy,s=134 if u!=right else 95,c=hot if u==left else base,
             marker='s' if u==right else 'o',ec='white',lw=.6,zorder=6)
        a.text(*xy,str(tag),va='center',ha='center',color='white',size=7.15,zorder=7)
    b.set(xlim=(.522,.955),ylim=(2.68,5.45),xticks=[.55,.65,.75,.85,.95],
          yticks=[3,4,5],xlabel='Euclidean distance to T',ylabel='Minimum hops to T')
    b.set_title('Neighbors of node '+str(root),size=9.4,pad=4)
    for u in g[root]:
        if u not in (left,right):b.plot(d[u],h[u],'o',color='#8e9091',markersize=4.6,mew=0)
    for u,col,marker in [(left,hot,'o'),(right,base,'s')]:
        b.plot(d[u],h[u],marker=marker,color=col,ms=5)
        b.annotate(f'{u}  ({d[u]:.3f}, {h[u]})',(d[u],h[u]),xytext=(6,5),
                   textcoords='offset points',size=8.25,color=col)
    handles=[Line2D([],[],color=base,marker='s',ms=4.1,lw=1.45,label=f'Shortest path ({len(sp)-1} hops)'),
             Line2D([],[],color=hot,marker='o',ls='--',ms=4.1,lw=1.45,label=f'Greedy routing ({len(gr)-1} hops)')]
    f.legend(handles=handles,ncols=2,loc='lower center',bbox_to_anchor=(.5,-.013),columnspacing=2.7)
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
