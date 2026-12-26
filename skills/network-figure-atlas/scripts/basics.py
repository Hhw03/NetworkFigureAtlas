import numpy as np
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, ListedColormap
from matplotlib.lines import Line2D
from matplotlib.collections import LineCollection
from matplotlib.patches import Rectangle

# 修改这一组参数可统一更换字体、颜色与线宽
ink, blue, red, green, gold, purple = (
    "#202020",
    "#2b5c89",
    "#b7433a",
    "#168373",
    "#b48421",
    "#725695",
)
colors = [blue, red, green, purple, gold, ink]
STYLE = {
        "font.family":"sans-serif", "font.sans-serif":["Liberation Sans","Arial","DejaVu Sans"],
        "font.size": 10,
        "axes.edgecolor": ink,
        "axes.labelcolor": ink,
        "text.color": ink,
        "xtick.color": ink,
        "ytick.color": ink,
        "axes.linewidth": 0.85,
        "axes.spines.right": False,
        "axes.spines.top": False,
        "lines.linewidth": 1.3,
        "legend.frameon": False,
        "legend.fontsize": 9,
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
        "axes.titlelocation": "left",
        "axes.titleweight": "normal",
        "axes.titlesize": 11,
        "axes.titlepad": 11,
    }


def T01(rows):
    groups = {}
    for r in rows:
        for k in ("u", "v"):
            if groups.setdefault(r[k], r["group_" + k]) != r["group_" + k]:
                raise ValueError("同一节点的社团标记不一致")
    import networkx as nx
    # Use edges alone for layout. Group assignments only affect colour and matrix order.
    G = nx.Graph()
    G.add_nodes_from(sorted(groups))
    G.add_edges_from(sorted(tuple(sorted([r["u"],r["v"]])) for r in rows))
    pos=nx.spring_layout(G,seed=39,iterations=220,weight=None)
    labs=sorted(set(groups.values()))
    nodes=sorted(G,key=lambda u:(groups[u],-G.degree(u),u))
    pal=[colors[k%len(colors)] for k in range(len(labs))]
    group={u:labs.index(groups[u]) for u in G}
    f,(a,b)=plt.subplots(1,2,figsize=(7,3.32),width_ratios=[1.1,1],layout="constrained")
    a.set_aspect("equal")
    a.axis("off")
    a.add_collection(LineCollection([(pos[u],pos[v]) for u,v in G.edges],linewidths=.56,colors="#979797",alpha=.68))
    for i,lab in enumerate(labs):
        members=[u for u in G if groups[u]==lab]
        a.scatter(*np.array([pos[u] for u in members]).T,s=29,c=pal[i],lw=.45,edgecolor='white',zorder=3)
    a.margins(.055)
    n=len(nodes)
    mat=nx.to_numpy_array(G,nodelist=nodes)
    row,col=np.nonzero(mat)
    block=np.array([group[u] for u in nodes])
    b.set_aspect("equal")
    b.set(xlim=(-.5,n-.5),ylim=(n-.5,-.5))
    b.scatter(col,row,s=max(.07,(155/n)**2),marker='s',lw=0,c=[pal[block[i]] if block[i]==block[j] else ink for i,j in zip(row,col)])
    limits=np.cumsum([0]+[int(sum(block==i)) for i in range(len(labs))])-.5
    for t in limits[1:-1]:
        b.axhline(t,lw=.46,c='#999999')
        b.axvline(t,lw=.46,c='#999999')
    cent=(limits[1:]+limits[:-1])/2
    b.set_xticks(cent,labs,rotation=45 if max(map(len,labs))>4 else 0)
    b.set_yticks(cent,labs)
    b.tick_params(length=0)
    for labels in [b.get_xticklabels(),b.get_yticklabels()]:
        for tick,c in zip(labels,pal):tick.set_color(c)
    b.spines[:].set_visible(True)
    b.spines[:].set_linewidth(.55)
    for ax,letter in [(a,'a'),(b,'b')]:
        ax.text(-.08,1.03,letter,transform=ax.transAxes,weight='bold',fontsize=12)
    return f

def T02(rows):
    f, a = plt.subplots(figsize=(6.4, 4.0), layout="constrained")
    pos = {}
    seg = [[], [], [], []]
    for r in rows:
        for k in ("u", "v"):
            pos[r[k]] = [float(r["x_" + k]), float(r["y_" + k])]
        seg[int(r["route"])].append([pos[r["u"]], pos[r["v"]]])
    for k, (name, c, ls) in enumerate(
        zip(
            ["", "Route A", "Route B", "Shared"],
            ["#c5cfd6", blue, red, ink],
            ["-", "-", "--", "-"],
        )
    ):
        if seg[k]:
            a.add_collection(
                LineCollection(
                    seg[k], colors=c, lw=2.8 if k else 1.1, ls=ls, label=name
                )
            )
            if k:
                a.scatter(
                    *np.array(seg[k]).reshape(-1, 2).T,
                    s=105,
                    color=c,
                    zorder=4,
                    ec="white",
                )
    a.scatter(
        *np.array(list(pos.values())).T, color="#b1bdc7", ec="white", s=62, zorder=3
    )
    a.set_aspect("equal")
    a.margins(0.07)
    a.axis("off")
    a.legend(loc="lower center", bbox_to_anchor=(0.5, 1), ncols=3)
    return f



def T03(rows):
    x, y, z, b = np.array([[float(r[k]) for k in ['x', 'y', 'response', 'boundary']] for r in rows]).T
    X, i = np.unique(x, return_inverse=True)
    Y, j = np.unique(y, return_inverse=True)
    if len(set(zip(i, j))) != len(X) * len(Y) or len(x) != len(X) * len(Y):
        raise ValueError("网格须完整且无重复")
    Z = np.empty((len(Y), len(X)))
    Z[j, i] = z
    f, a = plt.subplots(figsize=(5.9, 3.9), layout="constrained")
    cmap = LinearSegmentedColormap.from_list(
        "phase", ["#193e70", "#4797be", "#fffbe9", "#efad6c", "#b53830"]
    )
    m = a.pcolormesh(X, Y, Z, shading="nearest", cmap=cmap, rasterized=False)
    a.contour(
        X,
        Y,
        Z,
        levels=np.linspace(z.min(), z.max(), 6)[1:-1],
        colors="white",
        linewidths=0.8,
    )
    a.plot(
        X,
        [b[i == k][0] for k in range(len(X))],
        color=ink,
        ls="--",
        lw=2,
        label="Theory",
    )
    a.set(
        xlabel=r"Parameter $\alpha$",
        ylabel=r"Parameter $\beta$",
        xlim=(X.min(), X.max()),
        ylim=(Y.min(), Y.max()),
    )
    a.legend(facecolor="white", frameon=True, edgecolor="none")
    f.colorbar(m, ax=a, pad=0.04, label="Response")
    return f



def T04(rows):
    pc, inv_nu, beta_nu = 0.50, 0.75, 0.15
    f, (a, b) = plt.subplots(1, 2, figsize=(7.4, 3.55), layout="constrained")
    n, p, m = np.array([[float(r[k]) for k in ['L', 'p', 'observable']] for r in rows]).T
    for k, L in enumerate(np.unique(n)):
        j = np.where(n == L)[0]
        j = j[np.argsort(p[j])]
        kw = dict(
            color=[ink,red,blue,green,purple,gold][k%6],
            marker="os^Dvp"[k % 6],
            ms=4,
            mfc="white",
            lw=1.15,
            label=f"$L={L:g}$",
        )
        a.plot(p[j], m[j], **kw)
        b.plot((p[j] - pc) * L**inv_nu, m[j] * L**beta_nu, **kw)
    a.axvline(pc, lw=1, color=ink, ls=":", zorder=0)
    a.set(xlabel="$p$", ylabel="$m$")
    a.set_title("(a)",loc="left",pad=5)
    b.set(xlabel=r"$(p-p_c)L^{1/\nu}$", ylabel=r"$mL^{\beta/\nu}$")
    b.set_title("(b)",loc="left",pad=5)
    a.legend(loc="upper left", fontsize=8)
    return f



def T05(rows):
    a, y, m, lo, hi = np.array(
        sorted([list(map(float, [r[k] for k in ['degree', 'theory', 'mean', 'low', 'high']])) for r in rows])
    ).T
    if np.any(lo > m) or np.any(m > hi):
        raise ValueError("区间必须包含均值")
    f, (ax, b) = plt.subplots(
        2,
        1,
        sharex=True,
        figsize=(5.9, 4.4),
        height_ratios=(3, 1),
        layout="constrained",
    )
    ax.plot(a, y, c=ink, label="Theory", lw=2.1)
    ax.errorbar(
        a,
        m,
        yerr=[m - lo, hi - m],
        fmt="o",
        color=red,
        mfc="white",
        ms=4,
        capsize=1.8,
        elinewidth=0.9,
        label="Observations",
    )
    ax.legend(loc="upper left")
    ax.set_ylabel("Giant component fraction")
    b.axhline(0, color=ink, lw=0.85)
    b.errorbar(a,m-y,yerr=[m-lo,hi-m],fmt="o",mfc="white",ms=3.3,c=red,elinewidth=.7,capsize=1.4)
    b.set(xlabel="Mean degree", ylabel="Residual")
    for panel in (ax, b):
        panel.axvline(1, ls="--", color="#768291", lw=0.9, zorder=0)
    return f



def T06(rows,family="default"):
    datasets=list(dict.fromkeys(r["dataset"] for r in rows))
    methods=list(dict.fromkeys(r["method"] for r in rows))
    points=[(float(r["recall"]),float(r["qps"])) for r in rows]
    if not all(0<=x<=1 and y>0 and np.isfinite(y) for x,y in points):
        raise ValueError("Require recall in [0,1] and positive finite throughput")
    # The error rate separates 99%, 99.5% and 99.9%; retain every measured point.
    use_tail=family in ("default","benchmark") and all(.5<=x<1 for x,_ in points) and max(x for x,_ in points)>=.99
    f,axs=plt.subplots(1,len(datasets),figsize=(3.3*len(datasets),2.85),sharex=True,sharey=True,squeeze=False,layout='constrained')
    handles={}
    for i,(a,ds) in enumerate(zip(axs[0],datasets)):
        for j,m in enumerate(methods):
            pts=sorted(xy for r,xy in zip(rows,points) if r["dataset"]==ds and r["method"]==m)
            if not pts:continue
            x,y=map(np.array,zip(*pts))
            h,=a.plot(1-x if use_tail else x,y,marker="os^DvP"[j%6],ms=[4.3,3.6,4.3,4.9,4.3,4.3][j%6],lw=1.25,mew=1.00,
                      ls=['-',(0,(4,2)),(0,(6,2,1,2)),(0,(1.3,1.45)),'-','--'][j%6],
                      c=[ink,"#B43D46","#098374","#344387",purple,gold][j%6],
                      mfc=["white","#B43D46","white","white","white","white"][j%6],
                      zorder=[5,6,4,3,7,8][j%6],label=m)
            handles[m]=h
        a.set_yscale("log")
        a.set_title(ds,loc="center",fontsize=10,pad=5)
        a.set_xlabel("$1-$Recall@10" if use_tail else "Recall@10")
        if use_tail:a.set_xscale("log")
        else:a.xaxis.set_major_formatter(mpl.ticker.PercentFormatter(1,decimals=None))
        if min(x for x,_ in points)<.99<max(x for x,_ in points):
            a.axvline(.01 if use_tail else .99,color="#777777",lw=.7,ls=(0,(3,3)),zorder=0)
        a.tick_params(which="both",direction="in",right=True,top=True)
        a.spines[:].set_visible(True)
        a.margins(x=.055,y=.09)
    if use_tail:axs[0,0].invert_xaxis()
    axs[0,0].set_ylabel("Queries per second")
    f.legend([handles[m] for m in methods],methods,ncols=min(4,len(methods)),loc="outside upper center",handlelength=1.7)
    return f

def T07(rows):
    D, M = [list(dict.fromkeys(r[k] for r in rows)) for k in ("dataset", "method")]
    A = np.full((len(D), len(M)), np.nan)
    for r in rows:
        i, j = D.index(r["dataset"]), M.index(r["method"])
        if np.isfinite(A[i, j]):
            raise ValueError("每个数据集与算法组合只应有一个分数")
        A[i, j] = float(r["score"])
    f, a = plt.subplots(
        figsize=(max(5, 0.88 * len(M) + 1.6), max(3.6, 0.4 * len(D) + 1.1)),
        layout="constrained",
    )
    # Use ink weight for the row maximum. Avoid a rainbow behind three-digit scores.
    a.set(xlim=(-.5,len(M)-.5),ylim=(len(D)-.5,-.5))
    for i,j in np.ndindex(A.shape):
        val=A[i,j]
        best=np.isfinite(val) and val==np.nanmax(A[i])
        if best:a.add_patch(Rectangle((j-.48,i-.43),.96,.86,color="#dceae7",lw=0))
        a.text(j,i,f"{val:.3f}" if np.isfinite(val) else "–",ha="center",va="center",
               color=ink if best else "#484848",weight="bold" if best else "normal")
    a.set_xticks(range(len(M)),M)
    a.xaxis.tick_top()
    a.set_yticks(range(len(D)),D)
    a.tick_params(length=0,pad=6)
    a.spines[:].set_visible(False)
    for i in [-.5,len(D)-.5]:a.axhline(i,color=ink,lw=.85,clip_on=False)
    return f

def T08(rows):
    f, axes = plt.subplots(1, 3, figsize=(8.4, 3), layout="constrained")
    P = {}
    for r in rows:
        for k in ("u", "v"):
            P[r[k]] = [float(r["x_" + k]), float(r["y_" + k])]
    for a, key, title in zip(
        axes,
        ["truth", "observed", "predicted"],
        ["a   Ground truth", "b   Observed", "c   Inferred"],
    ):
        for r in rows:
            if not int(r[key]):
                continue
            c = ink
            style = "-"
            if key == "predicted" and not int(r["truth"]):
                c = red
                style = "--"
            elif key == "predicted" and not int(r["observed"]):
                c = green
            a.plot(
                *zip(P[r["u"]], P[r["v"]]),
                color=c,
                lw=1.85 if c != ink else 1.1,
                ls=style,
                alpha=0.98 if c != ink else 0.65,
            )
        a.scatter(*np.array(list(P.values())).T, c=blue, ec="white", s=65, zorder=3)
        a.set_title(title)
        a.set_aspect("equal")
        a.margins(0.08)
        a.axis("off")
    f.legend(
        [Line2D([], [], color=green), Line2D([], [], ls="--", color=red)],
        ["Recovered edge", "False positive"],
        ncols=2,
        loc="outside lower center",
    )
    return f



def T09(rows):
    t, d, c = np.array(sorted([tuple(float(r[k]) for k in ['time', 'demand', 'capacity']) for r in rows])).T
    if np.any(np.diff(t) <= 0):
        raise ValueError("时间值不能重复")
    f, a = plt.subplots(figsize=(6.6, 3.75), layout="constrained")
    a.margins(x=.04,y=.12)
    for v, col, m, l in [(d, red, "o", "Demand"), (c, ink, "s", "Capacity")]:
        a.plot(t, v, color=col, marker=m, mfc="white", ms=4.3, label=l)
    gap = d - c
    rising = np.flatnonzero((gap[:-1] < 0) & (gap[1:] >= 0))
    if len(rising):
        i = rising[0]
        cross = t[i] - gap[i] * np.diff(t)[i] / np.diff(gap)[i]
        v = np.interp(cross, t, d)
        a.axvline(cross, color=ink, ls="--", lw=1, zorder=0)
        a.plot(cross, v, "o", color=ink, ms=6)
        a.annotate(
            f"$t_\\times \\simeq {cross:.2f}$",
            (cross, v),
            xytext=(8, -25),
            textcoords="offset points",
            weight="bold",
        )
    a.set(xlabel="Month", ylabel="Reports per month (thousands)")
    a.legend(ncols=2, loc="upper left")
    return f



def T10(rows):
    rng = np.random.default_rng(907)
    if len(set((r["dataset"], r["run"]) for r in rows)) != len(rows):
        raise ValueError("每个数据集内的配对编号应唯一")
    groups = list(dict.fromkeys(r["dataset"] for r in rows))
    f, a = plt.subplots(
        figsize=(6.4, max(3.6, 0.42 * len(groups) + 0.9)), layout="constrained"
    )
    a.axvline(0, lw=1, ls="--", color=ink)
    for y, g in enumerate(groups):
        x = np.array(
            [float(r["full"]) - float(r["ablated"]) for r in rows if r["dataset"] == g]
        )
        if len(x) < 2:
            raise ValueError("每组至少需要两个观测对")
        means = np.concatenate(
            [rng.choice(x, (100, len(x))).mean(axis=1) for _ in range(50)]
        )
        lo, hi = np.quantile(means, [0.025, 0.975])
        a.scatter(
            x, y + rng.uniform(-0.18, 0.18, len(x)), s=12, alpha=0.48, color="#929292", lw=0
        )
        a.plot([lo, hi], [y, y], color=ink, lw=2.7)
        a.scatter(x.mean(), y, c=red, s=55, marker="D", ec="white", zorder=4)
    a.set_yticks(range(len(groups)), groups)
    a.invert_yaxis()
    a.set_xlabel("Paired score difference  (full − ablated)")
    a.set_title("Mean difference (95% bootstrap CI)",fontsize=10,pad=7)
    a.spines["left"].set_visible(False)
    a.tick_params(axis="y", length=0)
    return f



def draw(code, rows, family="default"):
    if code not in {f"T{i:02d}" for i in range(1,11)}:raise ValueError(code)
    with mpl.rc_context(STYLE):
        if code=='T06':return T06(rows,family)
        return globals()[code](rows)
