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
    "#213548",
    "#2865AC",
    "#D95843",
    "#188777",
    "#DC9933",
    "#7958A8",
)
colors = [blue, red, green, purple, gold, ink]
mpl.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.edgecolor": ink,
        "axes.labelcolor": ink,
        "text.color": ink,
        "xtick.color": ink,
        "ytick.color": ink,
        "axes.linewidth": 0.85,
        "axes.spines.right": False,
        "axes.spines.top": False,
        "lines.linewidth": 1.7,
        "legend.frameon": False,
        "legend.fontsize": 9,
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
        "axes.titlelocation": "left",
        "axes.titleweight": "bold",
        "axes.titlesize": 11,
        "axes.titlepad": 11,
    }
)


def T01(rows):
    groups = {}
    for r in rows:
        for k in ("u", "v"):
            if groups.setdefault(r[k], r["group_" + k]) != r["group_" + k]:
                raise ValueError("同一节点的社团标记不一致")
    nodes = sorted(groups, key=lambda x: (groups[x], str(x)))
    ids = {x: i for i, x in enumerate(nodes)}
    labs = sorted(set(groups.values()))
    group = np.array([labs.index(groups[x]) for x in nodes])
    n = len(nodes)
    pal = [colors[k % len(colors)] for k in range(len(labs))]
    xy = np.empty((n, 2))
    rng = np.random.default_rng(19)
    # 固定社团中心，按向日葵螺旋安排社团内节点，避免随机遮挡
    for k in range(len(labs)):
        a = 2 * np.pi * k / len(labs) + np.pi / 2
        jj = np.where(group == k)[0]
        t = np.arange(len(jj)) + 0.5
        rad = min(0.71, 2.4 / len(labs)) * np.sqrt(t / len(jj))
        xy[jj] = [np.cos(a), np.sin(a)] + np.column_stack(
            [np.cos(t * 2.4), np.sin(t * 2.4)]
        ) * rad[:, None]
    f, (a, b) = plt.subplots(1, 2, figsize=(7.3, 3.55), layout="constrained")
    for r in rows:
        i, j = ids[r["u"]], ids[r["v"]]
        linked = group[i] == group[j]
        c = pal[group[i]] if linked else ink
        a.plot(*xy[[i, j]].T, color=c, lw=0.8, alpha=0.34 if linked else 0.44)
        b.scatter([i, j], [j, i], s=max(2, 11500 / n**2), color=c, marker="s", lw=0)
    a.scatter(*xy.T, c=[pal[k] for k in group], s=55, ec="white", lw=0.85, zorder=3)
    a.axis("off")
    a.set_aspect("equal")
    a.margins(0.08)
    for k, c in enumerate(pal):
        j = np.where(group == k)[0]
        b.add_patch(
            Rectangle(
                (j[0] - 0.5, j[0] - 0.5),
                len(j),
                len(j),
                fill=False,
                ec=c,
                lw=1.35,
                clip_on=False,
            )
        )
    b.set(xlim=(-0.5, n - 0.5), ylim=(n - 0.5, -0.5), aspect="equal")
    b.axis("off")
    a.set_title("a   Community structure")
    b.set_title("b   Adjacency matrix")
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
            color=colors[k % 6],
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
    a.set_title("a   Raw curves")
    b.set(xlabel=r"$(p-p_c)L^{1/\nu}$", ylabel=r"$mL^{\beta/\nu}$")
    b.set_title("b   Scaling collapse")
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
    b.fill_between(a, lo - y, hi - y, color=blue, alpha=0.16, lw=0)
    b.plot(a, m - y, "o-", ms=3, c=blue, lw=1)
    b.set(xlabel="Mean degree", ylabel="Residual")
    for panel in (ax, b):
        panel.axvline(1, ls="--", color="#768291", lw=0.9, zorder=0)
    return f



def T06(rows):
    datasets = list(dict.fromkeys(r["dataset"] for r in rows))
    names = list(dict.fromkeys(r["method"] for r in rows))
    f, axes = plt.subplots(
        1,
        len(datasets),
        figsize=(3.65 * len(datasets), 3.6),
        sharey=True,
        squeeze=False,
        layout="constrained",
    )
    f.get_layout_engine().set(wspace=0.08)
    for a, ds in zip(axes[0], datasets):
        a.set_yscale("log")
        for j, name in enumerate(names):
            pts = sorted(
                (float(r["recall"]), float(r["qps"]))
                for r in rows
                if r["dataset"] == ds and r["method"] == name
            )
            if not pts:
                continue
            if any(not 0 <= r <= 1 or q <= 0 for r, q in pts):
                raise ValueError("recall 应在 0 到 1 之间，qps 应为正数")
            a.plot(
                *zip(*pts),
                marker="os^Dvp"[j % 6],
                ms=4.7,
                label=name,
                color=colors[j % 6],
                mfc="white"
            )
        a.set_title(ds)
        a.set_xlabel("Recall@10")
        a.xaxis.set_major_formatter(mpl.ticker.PercentFormatter(1, 0))
        a.grid(axis="y", alpha=0.2)
        a.axvline(0.99, color=ink, alpha=0.55, lw=1, ls="--")
    axes[0, 0].set_ylabel("Queries per second")
    handle = {s: h for ax in axes[0] for h, s in zip(*ax.get_legend_handles_labels())}
    f.legend(
        handle.values(),
        handle.keys(),
        loc="outside lower center",
        ncols=min(4, len(names)),
    )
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
    cm = LinearSegmentedColormap.from_list(
        "sea", ["#f4f8f7", "#9bdacc", "#299692", "#123c5e"]
    )
    m = a.imshow(A, aspect="auto", cmap=cm)
    for i, j in np.ndindex(A.shape):
        z = A[i, j]
        if not np.isfinite(z):
            continue
        win = z == np.nanmax(A[i])
        a.text(
            j,
            i,
            f"{z:.3f}",
            ha="center",
            va="center",
            color="white" if m.norm(z) > 0.56 else ink,
            weight="bold" if win else "normal",
        )
        if win:
            a.add_patch(
                Rectangle(
                    (j - 0.469, i - 0.445), 0.938, 0.89, fill=False, ec=gold, lw=2
                )
            )
    a.set_xticks(range(len(M)), M)
    a.xaxis.tick_top()
    a.set_yticks(range(len(D)), D)
    a.tick_params(length=0, pad=7)
    a.spines[:].set_visible(False)
    f.colorbar(m, ax=a, pad=0.04, label="Score")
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
    a.fill_between(t, c, d, where=d > c, color="#f8d9d1", interpolate=True, lw=0)
    for v, col, m, l in [(d, red, "o", "Demand"), (c, blue, "s", "Capacity")]:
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
            f"t = {cross:.2f}",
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
            x, y + rng.uniform(-0.18, 0.18, len(x)), s=12, alpha=0.28, color=blue, lw=0
        )
        a.plot([lo, hi], [y, y], color=ink, lw=2.7)
        a.scatter(x.mean(), y, c=red, s=55, marker="D", ec="white", zorder=4)
    a.set_yticks(range(len(groups)), groups)
    a.invert_yaxis()
    a.set_xlabel("Paired score difference  (full − ablated)")
    a.set_title("Mean effect and 95% bootstrap interval")
    a.spines["left"].set_visible(False)
    a.tick_params(axis="y", length=0)
    return f



def draw(code, rows):
    return {'T01': T01, 'T02': T02, 'T03': T03, 'T04': T04, 'T05': T05, 'T06': T06, 'T07': T07, 'T08': T08, 'T09': T09, 'T10': T10}[code](rows)
