"""Reusable network science figures. Call draw("T11", list(csv.DictReader(file))).
Requires matplotlib, numpy, scipy and networkx. CSV identifiers are strings.
For vector output, use fig.savefig("plot.svg", bbox_inches="tight").
"""
import numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl
from matplotlib.patches import Circle, PathPatch, FancyArrowPatch, Arc, Polygon, Rectangle
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D
from matplotlib.path import Path
from matplotlib.colors import LinearSegmentedColormap, Normalize
import networkx as nx
from scipy.spatial import ConvexHull, distance
from scipy.cluster.hierarchy import linkage, dendrogram
from scipy.sparse.csgraph import reverse_cuthill_mckee
from scipy.sparse import csr_matrix
from collections import Counter, defaultdict

INK, MUTED, LIGHT = '#212121','#5e6063','#cfd0d0'
BLUE, RED, GREEN, GOLD, PURPLE, SKY = '#285f87','#b73848','#218376','#c59632','#7562a2','#58aac9'
COL = [BLUE, RED, GREEN, GOLD, PURPLE, SKY, '#bc5e8b','#66973c']
SEA = LinearSegmentedColormap.from_list('ocean',['#f7fbfc','#b6e0de','#44abac','#256797','#152d59'])
HEAT = LinearSegmentedColormap.from_list('fire',['#e4edf1','#ffda90','#e97237','#a22949','#501c4d'])
TAU = 2*np.pi
STYLE = {'font.family':'sans-serif','font.sans-serif':['Liberation Sans','Arial','DejaVu Sans'],'font.size':10,'text.color':INK,'axes.labelcolor':INK,
         'axes.edgecolor':MUTED,'axes.spines.right':False,'axes.spines.top':False,
         'axes.linewidth':.7,'axes.titlesize':11,'axes.titleweight':'medium','axes.titlepad':9,
         'xtick.color':INK,'ytick.color':INK,'xtick.labelsize':9,'ytick.labelsize':9,
         'xtick.major.size':3,'ytick.major.size':3,'legend.frameon':False,'legend.fontsize':9,
         'figure.facecolor':'white','svg.fonttype':'none','pdf.fonttype':42}

def draw(code, rows, family="default"):
    """Create a figure without changing the calling program's plotting defaults."""
    code = str(code).upper()
    if code not in {f'T{n}' for n in range(11,41)}:
        raise ValueError('Expected T11 through T40')
    with mpl.rc_context(STYLE):
        if code=='T21':return _T21(list(rows),family)
        return globals()['_'+code](list(rows))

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

def _groups(labels):
    return {v:[u for u in labels if labels[u]==v] for v in sorted(set(labels.values()))}

def _circle(n,r=1,offset=0):
    t=np.arange(n)*TAU/n+offset
    return r*np.column_stack([np.cos(t),np.sin(t)])

def _fig(h=4.5,w=7.2):
    return plt.figure(figsize=(w,h))

def _net(f,p=(.035,.115,.93,.85),equal=True):
    ax=f.add_axes(p)
    ax.axis('off')
    if equal: ax.set_aspect('equal')
    return ax

def _fit(a,pos,pad=.09):
    x,y=np.array(list(pos.values())).T
    dx=max(.1,np.ptp(x))*pad
    dy=max(.1,np.ptp(y))*pad
    a.set(xlim=(x.min()-dx,x.max()+dx),ylim=(y.min()-dy,y.max()+dy))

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

def _key(f,*pairs,ncol=None,y=.022):
    hs=[]
    for label,c,*kind in pairs:
        if kind and kind[0]=='x': hs.append(Line2D([],[],color=c,marker='x',ms=7,ls='',label=label))
        elif kind: hs.append(Line2D([],[],color=c,lw=1.9,ls=kind[0],label=label))
        else: hs.append(Line2D([],[],color=c,marker='o',ms=7,ls='',label=label,markeredgewidth=0))
    f.legend(handles=hs,ncols=ncol or len(hs),loc='lower center',bbox_to_anchor=(.5,y),
             borderaxespad=0,columnspacing=1.7,handlelength=1.4,handletextpad=.55)

def _bar(f,cmap,lo,hi,label,p=(.87,.255,.019,.50)):
    b=f.colorbar(mpl.cm.ScalarMappable(norm=Normalize(lo,hi),cmap=cmap),cax=f.add_axes(p))
    b.set_label(label,labelpad=7)
    b.outline.set_visible(False)
    return b

def _hull(a,points,c,pad=.06):
    ring=(np.asarray(points)[:,None,:]+_circle(32,pad)).reshape(-1,2)
    a.add_patch(Polygon(ring[ConvexHull(ring).vertices],facecolor=mpl.colors.to_rgba(c,.07),
        edgecolor=mpl.colors.to_rgba(c,.45),linewidth=.85,zorder=0))

def _panel(a,label):
    a.set_title(label,loc='left',fontsize=10.5)

def _spread(p,dmin):
    # Resolve collisions in schematic layouts without moving measured coordinates.
    x=np.array(list(p.values()),float)
    for _ in range(60):
        diff=x[:,None,:]-x[None,:,:]
        d=np.linalg.norm(diff,axis=-1)
        factor=np.maximum(0,dmin/np.maximum(d,1e-6)-1)
        step=np.sum(diff*factor[:,:,None],axis=1)*.32
        x+=step
        if np.max(abs(step))<1e-5: break
    return dict(zip(p,x))

def _T11(rows):
    """Block-aware layout. Group membership is provided, not inferred."""
    g=_graph(rows)
    lab=_attr(rows,'group')
    groups=_groups(lab)
    f=_fig()
    a=_net(f)
    p={}
    for j,((group,ns),center) in enumerate(zip(groups.items(),_circle(len(groups),1,.28))):
        center=center*[1.64,1.09]
        sub=nx.Graph()
        sub.add_nodes_from(sorted(ns))
        sub.add_edges_from(g.subgraph(ns).edges)
        # Virtual springs keep disconnected pieces from overwhelming the layout.
        parts=sorted((sorted(x) for x in nx.connected_components(sub)),key=len,reverse=True)
        for i,part in enumerate(parts[1:]): sub.add_edge(parts[0][i%len(parts[0])],part[0])
        local=_spread(nx.spring_layout(sub,seed=j+21,scale=.51 if len(groups)>4 else .60,iterations=160),.168)
        p.update({u:center+local[u]*[1.20,.95] for u in ns})
        _hull(a,[p[u] for u in ns],COL[j%8],.13)
    pal={g:COL[i%8] for i,g in enumerate(groups)}
    _edges(a,p,g.edges,[pal[lab[u]] if lab[u]==lab[v] else MUTED for u,v in g.edges],.78,.42)
    _dots(a,p,g,[pal[lab[u]] for u in g],[14+g.degree(u)*7 for u in g])
    _fit(a,p,.068)
    _key(f,*[(f'{k}  (n = {len(v)})',pal[k]) for k,v in groups.items()])
    return f

def _T12(rows):
    g=_graph(rows)
    p=_xy(rows)
    eb=nx.edge_betweenness_centrality(g)
    top=sorted(eb,key=eb.get,reverse=True)[:6]
    f=_fig(4.1)
    a=_net(f,[.02,.09,.54,.82])
    _edges(a,p,g.edges,LIGHT,1.15)
    _edges(a,p,top,[RED]+[BLUE]*(len(top)-1),[1+3.0*eb[e]/max(eb.values()) for e in top])
    _dots(a,p,g,MUTED,42)
    nodes=set(sum(top,()))
    _dots(a,p,nodes,INK,188)
    for u in nodes: _label(a,u,p[u],s=7)
    _fit(a,p,.095)
    b=f.add_axes([.675,.19,.285,.7])
    b.barh(range(len(top)),[eb[e] for e in top],height=.58,color=[RED]+[BLUE]*(len(top)-1))
    b.set_yticks(range(len(top)),[u+'–'+v for u,v in top])
    b.invert_yaxis()
    b.set_xlabel('Edge betweenness')
    b.tick_params(axis='y',length=0)
    b.spines['left'].set_visible(False)
    b.xaxis.set_major_locator(mpl.ticker.MaxNLocator(4))
    return f

def _T13(rows):
    g=_graph(rows)
    c=nx.core_number(g)
    groups=_groups(c)
    f=_fig(4.9)
    a=_net(f,[.035,.025,.75,.95])
    pos={}
    r=.12
    colors={}
    for j,(k,ns) in enumerate(reversed(groups.items())):
        r=max(r+.42,len(ns)*.104/TAU)
        colors[k]=COL[[1,3,2,0,4,5][j%6]]
        ns.sort(key=lambda u:-g.degree(u))
        pos.update(zip(ns,_circle(len(ns),r,.44*j)))
        a.add_patch(Circle((0,0),r,fill=False,ec=colors[k],alpha=.52,ls='--',lw=.8))
    _edges(a,pos,g.edges,MUTED,.6,.29)
    _dots(a,pos,g,[colors[c[u]] for u in g],43)
    a.set(xlim=(-r*1.07,r*1.07),ylim=(-r*1.07,r*1.07))
    f.legend(handles=[Line2D([],[],marker='o',ls='',color=colors[k],label=f'{k}    ({len(ns)})') for k,ns in reversed(groups.items())],
             loc='center left',bbox_to_anchor=(.774,.5),title='Shell  (n)',labelspacing=1.15)
    return f

def _T14(rows):
    g=_graph(rows)
    u=rows[0]['ego']
    first=set(g[u])
    second={v for w in first for v in g[w]}-first-{u}
    groups=sorted(nx.connected_components(g.subgraph(first)),key=lambda v:(-len(v),min(v)))
    ns=[v for x in groups for v in sorted(x)]
    pos={u:np.zeros(2),**dict(zip(ns,_circle(len(ns),1)))}
    bearings={v:sum((pos[w] for w in g[v] if w in first),np.zeros(2)) for v in second}
    order=sorted(second,key=lambda v:(np.mod(np.arctan2(*bearings[v][::-1]),TAU),v))
    pos.update(zip(order,_circle(len(order),1.95)))
    f=_fig(4.75)
    a=_net(f,[.02,.11,.96,.86])
    for r in [1,1.95]: a.add_patch(Circle((0,0),r,fill=False,ec=LIGHT,ls='--'))
    for k,vs in enumerate(groups):
        _hull(a,[pos[x] for x in vs],GREEN,.13)
    _edges(a,pos,g.subgraph(pos).edges,LIGHT,.83)
    _edges(a,pos,g.subgraph(first).edges,GREEN,1.6)
    _edges(a,pos,g.edges(u),BLUE,1.05,.72)
    _dots(a,pos,second,MUTED,37)
    _dots(a,pos,first,GREEN,96)
    _dots(a,pos,[u],RED,380)
    _label(a,u,pos[u])
    a.set(xlim=(-2.1,2.1),ylim=(-2.1,2.1))
    _key(f,('Ego',RED),(f'One hop  (n = {len(first)})',GREEN),(f'Two hops  (n = {len(second)})',MUTED))
    return f

def _T15(rows):
    g=_graph(rows)
    left=sorted({r['source'] for r in rows})
    right=sorted({r['target'] for r in rows})
    p={u:(i,y) for i,grp in enumerate([left,right]) for u,y in zip(grp,np.linspace(1,0,len(grp)))}
    f=_fig()
    a=_net(f,[.06,.15,.35,.71],False)
    _panel(a,'a   Bipartite ties')
    _edges(a,p,g.edges,MUTED,1.05,.63)
    for i,grp in enumerate([left,right]):
        _dots(a,p,grp,COL[i],95)
        for u in grp: a.text(i+.115*(2*i-1),p[u][1],u,ha='left' if i else 'right',va='center',fontsize=9)
    a.set(xlim=(-.31,1.31),ylim=(-.057,1.057))
    b=_net(f,[.50,.15,.46,.71])
    _panel(b,'b   Shared neighbors')
    h=nx.bipartite.weighted_projected_graph(g,left)
    q=dict(zip(left,_circle(len(left),1,np.pi/2)))
    _edges(b,q,h.edges,BLUE,[h[u][v]['weight']*1.5 for u,v in h.edges],.55)
    _dots(b,q,left,BLUE,370)
    for u in left: _label(b,u,q[u])
    b.set(xlim=(-1.2,1.2),ylim=(-1.2,1.2))
    _key(f,('Set A',BLUE),('Set B',RED),('One shared node',BLUE,'-'))
    return f

def _T16(rows):
    g=_graph(rows,True)
    root=next(u for u,d in g.in_degree if d==0)
    depth=nx.single_source_shortest_path_length(g,root)
    children=list(g[root])
    leaves=[u for u in nx.dfs_preorder_nodes(g,root) if g.out_degree(u)==0]
    angle={u:i*TAU/len(leaves) for i,u in enumerate(leaves)}
    f=_fig(5.1)
    a=_net(f,[.015,.01,.955,.98])
    col={root:INK}
    for j,u in enumerate(children):
        col.update({x:COL[j%8] for x in nx.descendants(g,u)|{u}})
    for v in nx.dfs_postorder_nodes(g,root):
        if v not in angle:
            angle[v]=np.mean([angle[w] for w in g[v]])
    rad=max(depth.values())
    p={}
    for u in g:
        r=depth[u]
        vec=np.array([np.cos(angle[u]),np.sin(angle[u])])
        p[u]=r*vec
        if u!=root:
            a.plot(*np.stack([(r-1)*vec,p[u]]).T,c=col[u],lw=1.4)
        if g.out_degree(u) and r:
            lo,hi=np.degrees([min(angle[v] for v in g[u]),max(angle[v] for v in g[u])])
            a.add_patch(Arc((0,0),2*r,2*r,theta1=lo,theta2=hi,ec=col[u],lw=1.4))
        if u in leaves:
            if r<rad: a.plot(*np.stack([p[u],rad*vec]).T,ls=':',lw=.78,c=MUTED)
            deg=np.degrees(angle[u])
            flip=90<deg<270
            a.text(*((rad+.18)*vec),u,ha='right' if flip else 'left',va='center',fontsize=7.5,
                   rotation=deg+180*flip,rotation_mode='anchor',color=col[u])
    _dots(a,p,g,[col[u] for u in g],[62 if u==root else 20 for u in g])
    bound=rad+1.0
    a.set(xlim=(-bound,bound),ylim=(-bound,bound))
    return f

def _T17(rows):
    g=_graph(rows,True)
    f=_fig(4.2)
    a=_net(f,[.03,.145,.94,.85],False)
    for r in rows: g[r['source']][r['target']]['duration']=float(r['duration'])
    layers=list(nx.topological_generations(g))
    p={}
    for j,layer in enumerate(layers):
        ys=(np.arange(len(layer))-.5*(len(layer)-1))
        p.update({v:(j,y) for v,y in zip(sorted(layer),ys)})
    path=nx.dag_longest_path(g,weight='duration')
    pe=set(zip(path,path[1:]))
    for u,v in g.edges:
        hot=(u,v) in pe
        _arrow(a,p[u],p[v],RED if hot else '#a4b5bf',2.1 if hot else .94,trim=10,ms=12 if hot else 9,z=2 if hot else 1)
    _dots(a,p,g,[RED if v in path else BLUE for v in g],342)
    for v in g: _label(a,v,p[v])
    h=max(map(len,layers))*.5
    for j in range(len(layers)):
        a.text(j,h+.12,str(j),ha='center',fontsize=9,color=MUTED)
    a.set(xlim=(-.35,len(layers)-.65),ylim=(-h,h+.52))
    length=sum(g[u][v]['duration'] for u,v in pe)
    _key(f,('Dependency',MUTED,'-'),(f'Critical path  ({length:g} time units)',RED,'-'))
    return f

def _T18(rows):
    stages=sorted({int(r['time']) for r in rows})
    membership={t:{r['node']:r['group'] for r in rows if int(r['time'])==t} for t in stages}
    f=_fig(4.1)
    a=_net(f,[.05,.045,.90,.9],False)
    labels=sorted({r['group'] for r in rows})
    color={k:COL[i%8] for i,k in enumerate(labels)}
    n=len(membership[stages[0]])
    gap=.04*n
    start={}
    for j,t in enumerate(stages):
        k=Counter(membership[t].values())
        y=0
        for group in labels:
            start[j,group]=y
            if k[group]:
                a.add_patch(Rectangle((j-.065,y),.13,k[group],fc=color[group],zorder=3))
                _label(a,group,(j,y+k[group]/2),s=9)
            y+=k[group]+gap
        a.text(j,y-gap+n*.05,'$t = '+str(t)+'$',ha='center',fontsize=10)
    for j,(t,t2) in enumerate(zip(stages,stages[1:])):
        change=Counter((g,membership[t2][u]) for u,g in membership[t].items())
        offsets=start.copy()
        for (g,h),count in sorted(change.items()):
            x,X=j+.065,j+.935
            y,Y=offsets[j,g],offsets[j+1,h]
            mid=j+.5
            pts=[(x,y),(mid,y),(mid,Y),(X,Y),(X,Y+count),(mid,Y+count),(mid,y+count),(x,y+count),(x,y)]
            a.add_patch(PathPatch(Path(pts,[1,4,4,4,2,4,4,4,79]),fc=color[g],ec='none',alpha=.44))
            offsets[j,g]+=count
            offsets[j+1,h]+=count
    a.set(xlim=(-.18,len(stages)-.82),ylim=(-n*.01,n+gap*(len(labels)-1)+.15*n))
    return f

def _T19(rows):
    f=_fig()
    a=f.add_axes([.115,.155,.84,.51])
    b=f.add_axes([.115,.70,.84,.235],sharex=a)
    ids=sorted({r['node'] for r in rows})
    events={v:[float(r['time']) for r in rows if r['node']==v] for v in ids}
    ts=[t for e in events.values() for t in e]
    a.eventplot(list(events.values()),lineoffsets=range(len(ids)),linelengths=.76,linewidths=1.06,colors=BLUE)
    a.set(ylim=(-1,len(ids)),xlim=(0,max(ts)*1.01),xlabel='Time',ylabel='Node')
    a.set_yticks(range(0,len(ids),4),ids[::4])
    b.hist(ts,bins=35,color=GREEN,rwidth=.88)
    b.set_ylabel('Events')
    b.tick_params(axis='x',labelbottom=False,length=0)
    b.spines['bottom'].set_visible(False)
    return f

def _T20(rows):
    f=_fig(5.05)
    a=_net(f,[.015,.015,.97,.96],False)
    layers=sorted({r['layer'] for r in rows})
    nodes=sorted({r[k] for r in rows for k in ['source','target']})
    def transform(x,y,h): return (x+.46*y,h+.305*y)
    pos={}
    for j,name in enumerate(layers):
        g=_graph([r for r in rows if r['layer']==name])
        c=COL[j%8]
        plane=[transform(x,y,j) for x,y in [(-1.2,-1.13),(1.2,-1.13),(1.2,1.13),(-1.2,1.13)]]
        a.add_patch(Polygon(plane,fc=mpl.colors.to_rgba(c,.05),ec=mpl.colors.to_rgba(c,.48),lw=.8))
        p={u:transform(x,y,j) for u,(x,y) in zip(nodes,_circle(len(nodes),1,.22))}
        if j:
            for v in nodes:
                a.plot(*np.stack([pos[v],p[v]]).T,c=MUTED,alpha=.4,lw=.7,ls='--',zorder=0)
        _edges(a,p,g.edges,c,1.3,.72)
        _dots(a,p,nodes,[c if u in g else LIGHT for u in nodes],74)
        a.text(1.93,j,name,ha='left',va='center',fontsize=11,color=c)
        pos=p
    a.set(xlim=(-1.92,2.93),ylim=(-.48,len(layers)-.51))
    return f

def _T21(rows,family="default"):
    g=_graph(rows)
    p=_xy(rows)
    s,t=rows[0]['start'],rows[0]['goal']
    if s==t or t not in p or s not in p:raise ValueError("Specify distinct existing start and goal nodes")
    for row in rows:
        if (row['start'],row['goal'])!=(s,t):raise ValueError("Specify only one routing task per input")
        for col in ('source','target'):
            xy=[float(row[col+'_x']),float(row[col+'_y'])]
            if not np.isfinite(xy).all() or not np.array_equal(p[row[col]],xy):raise ValueError("Check node coordinates")
    hops=nx.single_source_shortest_path_length(g,t)
    if s not in hops:raise ValueError("Source and target are disconnected.")
    greedy=[s]
    dist=lambda u:np.linalg.norm(p[u]-p[t])
    while greedy[-1]!=t:
        v=min(g[greedy[-1]],key=lambda u:(dist(u),str(u)))
        if dist(v)>=dist(greedy[-1]): break
        greedy.append(v)
    # Keep the longest optimal greedy prefix. Break remaining ties by distance, then ID.
    short=[s]
    while short[-1]!=t:
        u=short[-1]
        choices=[v for v in g[u] if hops[v]==hops[u]-1]
        short.append(min(choices,key=lambda v:(dist(v),str(v))))
    # Highlight the first local decision which sacrifices a hop. The second
    # panel uses all neighbors, not just the two alternatives in the picture.
    excess=[1+hops[v]-hops[u] for u,v in zip(greedy,greedy[1:])]
    index=next((i for i,e in enumerate(excess) if e>0),len(greedy)-1)
    key=greedy[index]
    same=greedy==short
    fmt=family in ('physics','letter','benchmark')
    f=plt.figure(figsize=(6.95,3.32))
    a=_net(f,[.02,.10,.435,.85])
    b=f.add_axes([.598,.228,.37,.626])
    hot,base='#b1333e','#1a1a1a'
    _edges(a,p,g.edges,'#bcbfc1',.54)
    _dots(a,p,g,'#85898b',11,lw=.25)
    for seq,c,ls,marker in [(short,base,'-','s'),(greedy[index:],hot,'--','o')]:
        if len(seq)<2:continue
        x,y=np.array([p[v] for v in seq]).T
        a.plot(x,y,ls,color='white',lw=3.3,zorder=3)
        a.plot(x,y,ls,color=c,lw=1.55,marker=marker,ms=4.8,mew=.6,mec='white',zorder=4)
    for u,txt in [(s,'S'),(t,'T')]:
        _dots(a,p,[u],base,143,z=6,lw=.65)
        a.text(*p[u],txt,ha='center',va='center',size=7.8,color='white',zorder=7)
    if key==s and not same:
        a.scatter(*p[key],s=213,facecolors='none',edgecolors=hot,linewidths=1.25,zorder=8)
    elif not same:
        a.scatter(*p[key],s=110,facecolors='white',edgecolors=hot,linewidths=1.35,zorder=8)
        a.scatter(*p[key],s=13,color=base,lw=0,zorder=9)
    _fit(a,p,.06)
    f.text(.007,.936,'a',weight='bold',fontsize=12)
    f.text(.518,.936,'b',weight='bold',fontsize=12)
    if fmt or same or index==len(greedy)-1:
        b.plot(range(len(short)),[hops[v] for v in short],'-s',color=base,ms=4.2,lw=1.1)
        b.plot(range(len(greedy)),[hops[v] for v in greedy],'--o',mfc="white",color=hot,ms=4,lw=1.1)
        b.set(xlabel='Steps taken',ylabel='Hops remaining to T')
        for axis in (b.xaxis,b.yaxis):axis.set_major_locator(mpl.ticker.MaxNLocator(6,integer=True))
        if not same:b.axvline(index,lw=.7,color='.55',ls=':',zorder=0)
        if greedy[-1]!=t:b.annotate('trapped',(len(greedy)-1,hops[greedy[-1]]),xytext=(-3,9),ha='right',textcoords='offset points',color=hot,size=8)
        b.margins(.09,.15)
    else:
        v,w=greedy[index+1],short[index+1]
        nbrs=sorted(g[key])
        b.scatter([dist(u) for u in nbrs],[hops[u] for u in nbrs],color='#909090',s=21,lw=0)
        for u,col,marker,lab in [(w,base,'s','Shortest'),(v,hot,'o','Greedy')]:
            b.scatter(dist(u),hops[u],marker=marker,s=36,c=col,zorder=3)
            left=dist(u)>(min(map(dist,nbrs))+max(map(dist,nbrs)))/2
            b.annotate(lab,(dist(u),hops[u]),xytext=(-5 if left else 5,6),ha='right' if left else 'left',textcoords='offset points',size=8.7,color=col)
        b.set(xlabel='Distance of neighbor to T',ylabel='Hops remaining to T')
        b.set_yticks(sorted(set(hops[u] for u in nbrs)))
        b.margins(x=.095,y=.22)
        b.set_title('Neighbors of node '+str(key),pad=7,fontsize=9.5)
    end='trapped' if greedy[-1]!=t else str(len(greedy)-1)+' hops'
    handles=[Line2D([],[],color=base,marker='s',ms=4,lw=1.4,label='Shortest ('+str(len(short)-1)+' hops)'),
             Line2D([],[],color=hot,marker='o',ls='--',ms=4,lw=1.4,label='Greedy ('+end+')')]
    f.legend(handles=handles,ncols=2,loc='lower center',bbox_to_anchor=(.5,-.01),fontsize=9)
    return f

def _T22(rows):
    g=_graph(rows,True)
    s,t=rows[0]['start'],rows[0]['goal']
    ds=nx.single_source_shortest_path_length(g,s)
    dt=nx.single_source_shortest_path_length(g.reverse(),t)
    layers=defaultdict(list)
    for u in g:
        if u in ds and ds[u]+dt.get(u,np.inf)==ds[t]: layers[ds[u]].append(u)
    h=g.subgraph(sum(list(layers.values()),[]))
    es=[(u,v) for u,v in h.edges if ds[v]==ds[u]+1]
    dag=nx.DiGraph(es)
    fw,bw={s:1},{t:1}
    order=list(nx.topological_sort(dag))
    for u in order[1:]: fw[u]=sum(fw[v] for v in dag.predecessors(u))
    for u in order[::-1][1:]: bw[u]=sum(bw[v] for v in dag.successors(u))
    p={u:(d,y) for d,vs in layers.items() for u,y in zip(sorted(vs),np.arange(len(vs))-(len(vs)-1)/2)}
    f=_fig(4.15)
    a=_net(f,[.04,.19,.92,.72],False)
    w=np.array([fw[u]*bw[v]/fw[t] for u,v in es])
    _edges(a,p,es,SEA(.36+.64*w),.8+10*w,.87)
    _dots(a,p,h,[INK if u in [s,t] else BLUE for u in h],[62+255*fw[u]*bw[u]/fw[t] for u in h])
    for v,l in [(s,'S'),(t,'T')]: _label(a,l,p[v])
    lim=max(map(len,layers.values()))/2
    a.set(xlim=(-.25,ds[t]+.25),ylim=(-lim,lim))
    _panel(a,f'{fw[t]} shortest paths   ·   {ds[t]} hops')
    hs=[Line2D([],[],color=SEA(.36+.64*x),lw=.8+10*x,label=f'{100*x:g}%') for x in [.1,.25,.5]]
    f.legend(handles=hs,ncols=3,title='Fraction of shortest paths',loc='lower center',bbox_to_anchor=(.5,.012))
    return f

def _T23(rows):
    g=_graph(rows)
    p=_xy(rows)
    s=rows[0]['start']
    f=_fig(3.42)
    adj=nx.to_numpy_array(g)
    mat=.5*(np.eye(len(g))+adj/adj.sum(axis=1,keepdims=True))
    steps=[1,5,25]
    prob=[np.linalg.matrix_power(mat,t)[list(g).index(s)] for t in steps]
    for i,(t,y) in enumerate(zip(steps,prob)):
        a=_net(f,[.01+i*.332,.275,.314,.625])
        _panel(a,'$t = '+str(t)+'$')
        _edges(a,p,g.edges,LIGHT,.8)
        _dots(a,p,g,HEAT(np.sqrt(y/.5).clip(0,1)),51)
        a.scatter(*p[s],s=99,facecolors='none',edgecolors=INK,lw=1.1,zorder=4)
        _fit(a,p,.075)
    b=f.colorbar(mpl.cm.ScalarMappable(norm=mpl.colors.PowerNorm(.5,0,.5),cmap=HEAT),
                 cax=f.add_axes([.255,.196,.49,.028]),orientation='horizontal',ticks=[0,.02,.10,.25,.5])
    b.outline.set_visible(False)
    b.set_label('Occupation probability')
    return f

def _T24(rows):
    g=_graph([r for r in rows if r['split']=='train'])
    held={frozenset([r['source'],r['target']]) for r in rows if r['split']=='test'}
    p=_xy(rows)
    rank=sorted(((len(set(g[u])&set(g[v])),u,v) for u in sorted(g) for v in sorted(g) if u<v and not g.has_edge(u,v)),
                key=lambda x:(-x[0],x[1],x[2]))[:7]
    cols=[GREEN if frozenset([u,v]) in held else RED for _,u,v in rank]
    f=_fig()
    a=_net(f,[.01,.13,.56,.82])
    _edges(a,p,g.edges,LIGHT,.95)
    _dots(a,p,g,MUTED,39)
    es=[(u,v) for _,u,v in rank]
    _edges(a,p,es,cols,1.9,z=2,ls='dashed')
    us=set(sum(es,()))
    _dots(a,p,us,INK,218)
    for u in us: _label(a,u,p[u],s=7.6)
    _fit(a,p)
    b=f.add_axes([.677,.275,.273,.63])
    b.barh(range(len(rank)),[x[0] for x in rank],height=.52,color=cols)
    b.set_yticks(range(len(rank)),[u+'–'+v for u,v in es])
    b.invert_yaxis()
    b.set_xlabel('Common neighbors')
    b.xaxis.set_major_locator(mpl.ticker.MaxNLocator(4,integer=True))
    b.tick_params(axis='y',length=0)
    b.spines['left'].set_visible(False)
    _key(f,('Observed edge',MUTED,'-'),('Recovered',GREEN,'--'),('False positive',RED,'--'))
    return f

def _T25(rows):
    nodes=sorted({r[k] for r in rows for k in ['source','target']})
    ix={v:i for i,v in enumerate(nodes)}
    mat=np.zeros((len(nodes),)*2,int)
    for r in rows:
        i,j=ix[r['source']],ix[r['target']]
        mat[i,j]=mat[j,i]=int(r['actual'])+int(r['predicted'])*2
    freq=np.bincount(mat[np.triu_indices(len(nodes),1)],minlength=4)
    f=_fig(4.35)
    a=f.add_axes([.04,.17,.475,.76])
    cols=['#eff3f5',GOLD,RED,BLUE]
    a.imshow(np.ma.array(mat,mask=np.eye(len(nodes),dtype=bool)),cmap=mpl.colors.ListedColormap(cols),vmin=0,vmax=3,interpolation='nearest')
    a.axis('off')
    _panel(a,'a   Edge agreement')
    b=f.add_axes([.611,.25,.335,.58])
    conf=freq[[3,1,2,0]].reshape(2,2)
    for (i,j),v in np.ndenumerate(conf):
        b.add_patch(Rectangle((j-.5,i-.5),1,1,fc=cols[3-i-2*j],ec='white',lw=2.5))
        _label(b,v,(j,i),INK if i==j==1 else 'white',15)
    b.set(xticks=[0,1],yticks=[0,1],xticklabels=['Link','Absent'],yticklabels=['Link','Absent'],
          xlim=(-.5,1.5),ylim=(1.5,-.5),xlabel='Prediction',ylabel='Truth',aspect='equal')
    b.spines[:].set_visible(False)
    b.tick_params(length=0)
    _panel(b,'b   Unordered pairs')
    _key(f,('True positive',BLUE),('False positive',RED),('False negative',GOLD),('True negative',cols[0]))
    return f

def _T26(rows):
    g=_graph(rows)
    ks=np.array([(g.degree(u),g.degree(v)) for u,v in g.edges])
    k=ks.max()
    m=np.zeros((k,k))
    for i,j in ks:
        m[i-1,j-1]+=1
        m[j-1,i-1]+=1
    m/=m.sum()
    f=_fig(4.85)
    a=f.add_axes([.165,.14,.49,.722])
    h=a.imshow(m,origin='lower',extent=[.5,k+.5,.5,k+.5],norm=mpl.colors.PowerNorm(.45,vmin=0),cmap=SEA,interpolation='nearest')
    a.plot([1,k],[1,k],color=MUTED,lw=.85,ls='--')
    a.set(xlabel='Endpoint degree  $k$',ylabel="Neighbor degree  $k'$")
    for axis in [a.xaxis,a.yaxis]: axis.set_major_locator(mpl.ticker.MaxNLocator(6,integer=True))
    b=f.add_axes([.165,.874,.49,.095],sharex=a)
    b.bar(np.arange(k)+1,m.sum(0),color=BLUE)
    b.set_axis_off()
    c=f.add_axes([.666,.14,.069,.722],sharey=a)
    c.barh(np.arange(k)+1,m.sum(0),color=BLUE)
    c.set_axis_off()
    b=f.colorbar(h,cax=f.add_axes([.79,.22,.02,.55]))
    b.set_label('Joint probability')
    b.outline.set_visible(False)
    return f

def _T27(rows):
    g=_graph(rows)
    m=nx.to_numpy_array(g,nodelist=sorted(g))
    perm=reverse_cuthill_mckee(csr_matrix(m),symmetric_mode=True)
    f=_fig(3.86)
    for j,x in enumerate([m,m[np.ix_(perm,perm)]]):
        a=f.add_axes([.035+.49*j,.137,.442,.768])
        a.imshow(x,interpolation='nearest',cmap=mpl.colors.ListedColormap(['#f0f4f6',BLUE]))
        a.axis('off')
        bw=max(abs(np.subtract(*np.nonzero(x))))
        _panel(a,['a   Node ID','b   Reverse Cuthill–McKee'][j])
        a.text(.5,-.048,f'Bandwidth = {bw}',ha='center',va='top',transform=a.transAxes)
    return f

def _T28(rows):
    g=_graph(rows)
    adj=nx.to_numpy_array(g)
    d=distance.pdist(adj,'cosine')
    link=linkage(d,method='average',optimal_ordering=True)
    f=_fig(4.85)
    b=f.add_axes([.204,.768,.44,.189])
    order=dendrogram(link,ax=b,no_labels=True,link_color_func=lambda x: MUTED)['leaves']
    b.set_axis_off()
    a=f.add_axes([.204,.108,.44,.653])
    sim=1-distance.squareform(d)
    a.imshow(sim[np.ix_(order,order)],cmap=SEA,vmin=0,vmax=1,aspect='auto',interpolation='nearest')
    a.set(xticks=[],yticks=[],xlabel='Nodes in cluster order',ylabel='Nodes in cluster order')
    a.spines[:].set_visible(False)
    c=f.add_axes([.068,.108,.129,.653])
    dendrogram(link,ax=c,orientation='left',no_labels=True,link_color_func=lambda x:MUTED)
    c.invert_yaxis()
    c.set_axis_off()
    a.yaxis.set_label_position('right')
    _bar(f,SEA,0,1,'Cosine similarity',(.744,.215,.019,.48))
    return f

def _T29(rows):
    g=_graph(rows)
    names=sorted(g)
    f=_fig(4.17)
    a=_net(f,[.03,.108,.94,.86],False)
    lo=hi=1
    for r in rows:
        i,j=sorted([names.index(r[k]) for k in ['source','target']])
        w=float(r['weight'])
        t=np.linspace(0,np.pi,100)
        height=np.sqrt(j-i)*np.sign(w)
        a.plot((i+j+(j-i)*np.cos(t))/2,height*np.sin(t),c=BLUE if w>0 else RED,lw=.5+2.3*abs(w),alpha=.72)
        hi=max(hi,height)
        lo=max(lo,-height)
    _dots(a,{u:(j,0) for j,u in enumerate(names)},names,INK,244)
    for j,u in enumerate(names): _label(a,u,(j,0),s=7.5)
    a.set(xlim=(-.6,len(names)-.4),ylim=(-lo-.3,hi+.3))
    _key(f,('Positive tie',BLUE,'-'),('Negative tie',RED,'-'))
    return f

def _T30(rows):
    labels=sorted({r[k] for r in rows for k in ['source','target']})
    w=defaultdict(float)
    for r in rows:
        u,v=r['source'],r['target']
        w[u,v]+=float(r['weight'])
        w[v,u]+=float(r['weight'])
    f=_fig(5)
    a=_net(f,[.01,.01,.98,.98])
    pos={}
    gap=.075
    unit=(TAU-len(labels)*gap)/sum(w.values())
    theta=np.pi/2
    def pt(t): return np.array([np.cos(t),np.sin(t)]).T
    for i,u in enumerate(labels):
        start=theta
        for v in reversed(labels[i+1:]+labels[:i]):
            if w[u,v]:
                pos[u,v]=(theta,theta+unit*w[u,v])
                theta+=unit*w[u,v]
        t=np.linspace(start,theta,100)
        a.add_patch(Polygon(np.r_[pt(t)*1.025,pt(t[::-1])*1.093],fc=COL[i%8],ec='none'))
        _label(a,u,pt((start+theta)/2)*1.24,COL[i%8],10)
        theta+=gap
    for i,u in enumerate(labels):
        for v in labels[i+1:]:
            if not w[u,v]: continue
            x,y=pos[u,v]
            X,Y=pos[v,u]
            path=np.vstack([pt(np.linspace(x,y,26)),pt(y)*.32,pt(X)*.32,pt(np.linspace(X,Y,26)),pt(Y)*.32,pt(x)*.32,pt(x)])
            a.add_patch(PathPatch(Path(path,[1]+[2]*25+[4]*3+[2]*25+[4]*3),fc=COL[i%8],alpha=.46,ec='white',lw=.46))
    a.set(xlim=(-1.41,1.41),ylim=(-1.37,1.37))
    return f

def _T31(rows):
    g=_graph(rows,True)
    observed=nx.triadic_census(g)
    labels=list(observed)[3:]
    null=[nx.triadic_census(nx.gnm_random_graph(len(g),g.size(),seed=i,directed=True)) for i in range(100)]
    counts=np.array([[m[k] for k in labels] for m in null])
    lo,hi=np.percentile(counts,[2.5,97.5],axis=0)
    f=_fig(4.29,8.2)
    a=f.add_axes([.094,.34,.886,.607])
    x=np.arange(len(labels))
    a.vlines(x,lo,hi,colors='#87bbcf',lw=5,zorder=1)
    a.scatter(x,counts.mean(0),s=30,marker='_',c=INK,zorder=2)
    a.scatter(x,[observed[k] for k in labels],s=36,c=RED,ec='white',lw=.8,zorder=3)
    a.set(xlim=(-.5,len(x)-.5),xticks=x,xticklabels=labels,ylabel='Induced triad count')
    a.tick_params(axis='x',labelsize=8,length=0,pad=5)
    a.yaxis.set_major_locator(mpl.ticker.MaxNLocator(5,integer=True))
    for j,k in enumerate(labels):
        b=_net(f,[.094+.886*j/len(x),.129,.886/len(x),.143])
        tri=nx.triad_graph(k)
        p=dict(zip(tri,_circle(3,1,np.pi/2)))
        for u,v in tri.edges: _arrow(b,p[u],p[v],INK,.95,.17 if tri.has_edge(v,u) else 0,trim=3.4,ms=7)
        _dots(b,p,tri,BLUE,27,lw=.35)
        b.set(xlim=(-1.44,1.44),ylim=(-1.17,1.43))
    _key(f,('Observed',RED),('Null mean',INK,'-'),('Null 95% interval','#87bbcf','-'))
    return f

def _T32(rows):
    g=_graph(rows,True)
    giant=max(nx.strongly_connected_components(g),key=len)
    seed=sorted(giant)[0]
    src=nx.ancestors(g,seed)-giant
    snk=nx.descendants(g,seed)-giant
    rest=set(g)-src-snk-giant
    groups=[src,giant,snk,rest]
    p={}
    f=_fig(4)
    a=_net(f,[.025,.117,.95,.85])
    for j,(group,xy) in enumerate(zip(groups,[(-1.92,0),(0,0),(1.92,0),(0,-1.43)])):
        if not group: continue
        order=sorted(group,key=lambda v:(-g.degree(v),v))
        idx=np.arange(len(order))
        ang=idx*np.pi*(3-np.sqrt(5))+.8
        radius=.84*np.sqrt((idx+.3)/len(idx))
        disk=np.column_stack([radius*np.cos(ang),radius*np.sin(ang)])
        if j==3: disk=np.column_stack([np.linspace(-.80,.8,len(order)),.115*(-1.)**idx])
        p.update({u:xy+pt for u,pt in zip(order,disk)})
        _hull(a,[p[v] for v in group],COL[j],.165)
    for u,v in g.edges: _arrow(a,p[u],p[v],MUTED,.8,.12 if g.has_edge(v,u) else 0,trim=4.2,ms=8,alpha=.85)
    for j,group in enumerate(groups): _dots(a,p,group,COL[j],69)
    _fit(a,p,.108)
    _key(f,*[(f'{k}  ({len(ns)})',COL[i]) for i,(k,ns) in enumerate(zip(['IN','Largest SCC','OUT','Other'],groups)) if ns])
    return f

def _T33(rows):
    origin=_graph([r for r in rows if r['status']!='added'])
    now=_graph([r for r in rows if r['status']!='removed'])
    old={frozenset(e) for e in origin.edges}
    new={frozenset(e) for e in now.edges}
    p=dict(zip(sorted(origin),_circle(len(origin),1)))
    f=_fig(4.02)
    for j,g in enumerate([origin,now]):
        a=_net(f,[.03+.488*j,.185,.447,.745])
        _panel(a,['a   Ring lattice','b   Rewired graph'][j])
        for u,v in g.edges:
            e=frozenset([u,v])
            added=e in new-old
            removed=e in old-new
            color=RED if added else (BLUE if removed else '#8eaaba')
            d=np.linalg.norm(p[u]-p[v])
            bend=.0 if added or d<1.25*TAU/len(g) else .37
            q=(p[u]+p[v])*.5*(1-bend)
            a.add_patch(PathPatch(Path([p[u],q,p[v]],[1,3,3]),fc='none',ec=color,lw=1.34 if added or removed else .96,alpha=.91))
        _dots(a,p,g,INK,36)
        a.set(xlim=(-1.10,1.10),ylim=(-1.10,1.10))
        a.text(.5,-.025,f'$C$ = {nx.average_clustering(g):.2f}     $L$ = {nx.average_shortest_path_length(g):.2f}',transform=a.transAxes,ha='center',va='top')
    _key(f,('Removed',BLUE,'-'),('Added',RED,'-'),('Retained','#8eaaba','-'),y=.006)
    return f

def _T34(rows):
    g=_graph(rows)
    p=_xy(rows)
    rank=_attr(rows,'rank')
    order=sorted(g,key=lambda u:int(rank[u]))
    f=_fig(3.76)
    for i,k in enumerate([0,round(len(g)*.10),round(len(g)*.25)]):
        h=g.subgraph(order[k:])
        components=sorted(nx.connected_components(h),key=len,reverse=True)
        a=_net(f,[.01+i*.332,.24,.315,.616])
        _panel(a,f'Removed  {k}/{len(g)}')
        _edges(a,p,h.edges,'#aabcc8',.8)
        _dots(a,p,h,[BLUE if u in components[0] else GOLD for u in h],39)
        if k:
            a.scatter(*np.stack([p[v] for v in order[:k]]).T,s=18,marker='x',lw=.98,c=RED,zorder=4)
        _fit(a,p)
        a.text(.5,-.085,'$S/N$ = '+f'{len(components[0])/len(g):.2f}',ha='center',transform=a.transAxes)
    _key(f,('Largest component',BLUE),('Other survivors',GOLD),('Removed nodes',RED,'x'))
    return f

def _T35(rows):
    p={r['node']:np.array([float(r['x']),float(r['y'])]) for r in rows}
    from scipy.spatial import Delaunay
    ids=list(p)
    g=nx.Graph()
    for tri in Delaunay(list(p.values())).simplices:
        for i,j in zip(tri,np.roll(tri,1)):
            u,v=ids[i],ids[j]
            g.add_edge(u,v,weight=np.linalg.norm(p[u]-p[v]))
    tree=nx.minimum_spanning_tree(g)
    f=_fig(4.57)
    a=f.add_axes([.107,.211,.85,.743])
    a.set_aspect('equal')
    _edges(a,p,g.edges,'#c3d2db',.81)
    _edges(a,p,tree.edges,BLUE,1.9)
    _dots(a,p,tree,[RED if tree.degree(v)>2 else INK for v in tree],38)
    _fit(a,p,.043)
    a.set(xlabel='East  (km)',ylabel='North  (km)')
    _key(f,('Delaunay edge','#b2c3ce','-'),('Minimum spanning tree',BLUE,'-'),('Branch point',RED),y=.004)
    return f

def _T36(rows):
    groups=defaultdict(list)
    p={}
    for r in rows:
        groups[r['hyperedge']].append(r['node'])
        p[r['node']]=[float(r['x']),float(r['y'])]
    f=_fig(4.02)
    a=_net(f,[.025,.115,.451,.766])
    _panel(a,'a   Hyperedges')
    for i,k in enumerate(sorted(groups)):
        _hull(a,[p[v] for v in groups[k]],COL[i%8],.18)
    _dots(a,p,p,INK,244)
    for v in p: _label(a,v,p[v],s=7.6)
    _fit(a,p,.112)
    b=f.add_axes([.582,.183,.374,.688])
    _panel(b,'b   Incidence')
    ids=sorted(p)
    for j,k in enumerate(sorted(groups)):
        b.scatter([ids.index(v) for v in groups[k]],[j]*len(groups[k]),color=COL[j%8],s=65,zorder=4)
    b.set(xticks=np.arange(len(ids)),xticklabels=ids,yticks=np.arange(len(groups)),yticklabels=sorted(groups),
          xlim=(-.46,len(ids)-.54),ylim=(len(groups)-.35,-.65),xlabel='Node')
    b.tick_params(length=0,labelsize=8)
    b.spines[:].set_visible(False)
    b.grid(c='#e5ecef',lw=.8,zorder=0)
    return f

def _T37(rows):
    g=_graph(rows)
    p=_xy(rows)
    ks=sorted(set(dict(g.degree()).values())|{0})
    ks=[k for k in ks if sum(d>k for _,d in g.degree())>=3]
    threshold=int(rows[0]['threshold'])
    club={v for v in g if g.degree(v)>threshold}
    f=_fig(4.02)
    a=_net(f,[.012,.135,.473,.79])
    _panel(a,f'a   Degree > {threshold}')
    _edges(a,p,g.edges,LIGHT,.75)
    _edges(a,p,g.subgraph(club).edges,RED,1.85)
    _dots(a,p,g,[RED if u in club else BLUE for u in g],[15+6*g.degree(u) for u in g])
    _fit(a,p)
    b=f.add_axes([.60,.237,.365,.615])
    _panel(b,'b   Induced density')
    phi=[nx.density(g.subgraph([u for u in g if g.degree(u)>k])) for k in ks]
    b.plot(ks,phi,'o-',c=BLUE,ms=4,lw=1.45,drawstyle='steps-post')
    b.axvline(threshold,c=RED,ls='--',lw=1.1)
    b.scatter(threshold,nx.density(g.subgraph(club)),s=52,c=RED,zorder=5)
    b.set(xlabel='Degree threshold  $k$',ylabel=r'$\phi(k)$',ylim=(0,1.05))
    b.xaxis.set_major_locator(mpl.ticker.MaxNLocator(4,integer=True))
    b.yaxis.grid(color=LIGHT,lw=.55)
    _key(f,('High-degree node',RED),('Other node',BLUE),('Induced edge',RED,'-'),y=.001)
    return f

def _T38(rows):
    g=_graph(rows)
    adj=nx.to_numpy_array(g)
    d=adj.sum(axis=1)**-.5
    val,vec=np.linalg.eigh(np.eye(len(g))-d[:,None]*adj*d[None,:])
    lab=_attr(rows,'group')
    groups=sorted(set(lab.values()))
    f=_fig(4.2)
    a=f.add_axes([.110,.24,.40,.64])
    _panel(a,'a   Spectral embedding')
    p={u:v for u,v in zip(g,vec[:,1:3])}
    _edges(a,p,g.edges,LIGHT,.45,.62)
    _dots(a,p,g,[COL[groups.index(lab[u])%8] for u in g],36)
    _fit(a,p,.10)
    a.set(xlabel='$v_2$',ylabel='$v_3$')
    b=f.add_axes([.656,.24,.307,.64])
    _panel(b,'b   Low eigenvalues')
    m=min(12,len(val))
    b.plot(np.arange(m)+1,val[:m],'-o',color=INK,ms=4,lw=1.35)
    i=np.argmax(np.diff(val[:m]))+1
    b.axvspan(i,i+1,fc=GOLD,alpha=.22,ec='none')
    b.set(xlabel='Index  $i$',ylabel=r'$\lambda_i$',xticks=[1,3,6,9,12])
    _key(f,*[(g,COL[j%8]) for j,g in enumerate(groups)],('Largest shown gap',GOLD,'-'),y=.011)
    return f

def _T39(rows):
    f=_fig(4.07)
    a=f.add_axes([.092,.26,.863,.696])
    names=sorted({r[k] for r in rows for k in ['source','target']})
    start=rows[0]['start']
    events=sorted((float(r['time']),r['source'],r['target']) for r in rows)
    tmax=max(e[0] for e in events)*1.03
    arrivals={start:0}
    a.hlines(range(len(names)),0,tmax,color=LIGHT,lw=1)
    for t,u,v in events:
        y,Y=names.index(u),names.index(v)
        transmitted=arrivals.get(u,np.inf)<t and v not in arrivals
        if transmitted: arrivals[v]=t
        c=RED if transmitted else '#97acb9'
        _arrow(a,(t,y),(t,Y),c,1.52 if transmitted else .87,trim=1.4,ms=9.6 if transmitted else 7.5,z=4)
        a.scatter(t,y,s=18,c=c,edgecolors='white',lw=.45,zorder=5)
    for u,t in arrivals.items():
        y=names.index(u)
        a.hlines(y,t,tmax,lw=2.45,color=BLUE,zorder=2)
        a.scatter(t,y,s=32,edgecolors='white',lw=.65,c=BLUE,zorder=3)
    a.set(xlim=(-.015*tmax,tmax),ylim=(len(names)-.60,-.4),yticks=np.arange(len(names)),yticklabels=names,xlabel='Time')
    a.spines['left'].set_visible(False)
    a.tick_params(axis='y',length=0)
    _key(f,('Reachable',BLUE,'-'),('First arrival',RED,'-'),('Other contact','#97acb9','-'))
    return f

def _T40(rows):
    g=_graph(rows)
    lab=_attr(rows,'group')
    groups=_groups(lab)
    f=_fig(4.67)
    a=f.add_axes([.114,.219,.84,.735])
    a.axhline(2.5,lw=1,c=MUTED,ls='--')
    for x in [.05,.62,.80]: a.vlines(x,-3,2.5,color=MUTED,lw=.78,ls=':')
    for x in [.30,.75]: a.vlines(x,2.5,8,color=MUTED,lw=.78,ls=':')
    zmax=3.6
    for j,(k,vs) in enumerate(groups.items()):
        part=[]
        kin=[]
        for u in vs:
            n=Counter(lab[v] for v in g[u])
            part.append(1-sum((q/g.degree(u))**2 for q in n.values()))
            kin.append(n[k])
        z=(np.array(kin)-np.mean(kin))/(np.std(kin) or 1)
        zmax=max(zmax,max(z)+1.08)
        a.scatter(part,z,s=[19+3.9*g.degree(v) for v in vs],c=COL[j%8],ec='white',lw=.65,alpha=.81)
    a.set(xlim=(-.036,1.013),ylim=(-3,zmax),xlabel='Participation coefficient  $P$',ylabel='Within-module degree  $z$')
    a.text(.14,zmax-.39,'Provincial hubs',ha='center',fontsize=8.5,color=MUTED)
    a.text(.525,zmax-.39,'Connector hubs',ha='center',fontsize=8.5,color=MUTED)
    a.text(.88,zmax-.39,'Kinless hubs',ha='center',fontsize=8.5,color=MUTED)
    _key(f,*[(k,COL[j%8]) for j,k in enumerate(groups)],y=.011)
    return f
