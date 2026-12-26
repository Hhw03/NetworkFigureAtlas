"""Replot T71–T100 from a list of CSV row dictionaries.

Use draw("T71", list(csv.DictReader(file))) and call savefig on the result.
Numeric fields can be strings. Categories preserve their first appearance.
"""

import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import PercentFormatter, MaxNLocator
from scipy.stats import gaussian_kde, rankdata
from scipy.spatial.distance import cdist

BLUE, RED, TEAL, GOLD, PURPLE, GRAY = (
    "#364778",
    "#b63048",
    "#007a70",
    "#ad7829",
    "#8065a4",
    "#7d8b9d",
)
INK, LIGHT = "#222222", "#dddddd"
COLORS = [BLUE, RED, TEAL, GOLD, PURPLE, GRAY, "#ad5281", "#425759"]
DIV = LinearSegmentedColormap.from_list("div", [BLUE, "#f8f8f5", RED])
SEQ = LinearSegmentedColormap.from_list("seq", ["#f1f7f6", "#8ed0c1", "#28869d", "#193864"])
STYLE = {
    "font.family": "sans-serif",
    "font.sans-serif": ["Liberation Sans", "Arial", "DejaVu Sans"],
    "font.size": 11,
    "text.color": INK,
    "axes.labelcolor": INK,
    "axes.edgecolor": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "axes.labelsize": 12,
    "axes.spines.right": False,
    "axes.spines.top": False,
    "axes.linewidth": 0.85,
    "axes.axisbelow": True,
    "axes.titlelocation": "left",
    "axes.titlesize": 12,
    "legend.frameon": False,
    "legend.fontsize": 10.5,
    "legend.handletextpad": 0.55,
    "legend.columnspacing": 1.35,
    "lines.linewidth": 1.45,
    "grid.color": LIGHT,
    "grid.linewidth": 0.42,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "figure.constrained_layout.h_pad": 0.09,
    "figure.constrained_layout.w_pad": 0.10,
}


def draw(code, rows, family="default"):
    """Return a figure without writing files or changing the caller's style."""
    if code not in [f"T{i}" for i in range(71, 101)]:
        raise ValueError(f"Unknown benchmark recipe {code}")
    if not rows:
        raise ValueError("Expected a non-empty CSV")
    with mpl.rc_context(STYLE):
        return globals()["plot_" + code](rows)


def panel(height=4.25, **kw):
    return plt.subplots(figsize=(6.55, height), layout="constrained", **kw)


def col(rows, key):
    return np.array([float(r[key]) for r in rows])


def labels(rows, key):
    return list(dict.fromkeys(r[key] for r in rows))


def groups(rows, key):
    for j, name in enumerate(labels(rows, key)):
        yield name, [r for r in rows if r[key] == name], COLORS[j % len(COLORS)]


def ordered(rows, key):
    return sorted(rows, key=lambda r: float(r[key]))


def top(ax, cols=3, **kwargs):
    ax.legend(
        loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=cols, borderaxespad=0.15, **kwargs
    )


def tag(ax, x, y, text, **kw):
    return ax.text(x, y, text, transform=ax.transAxes, **kw)


def cmbar(fig, ax, im, label, **kw):
    cb = fig.colorbar(im, ax=ax, shrink=0.91, aspect=24, pad=0.035, **kw)
    cb.set_label(label, fontsize=11)
    cb.outline.set_visible(False)
    cb.ax.tick_params(labelsize=10, length=2)
    return cb


def table(rows, row, column, key, sort=False):
    names, cols = labels(rows, row), labels(rows, column)
    if sort:
        if sort != "columns":
            names.sort(key=float)
        cols.sort(key=float)
    values = {(r[row], r[column]): float(r[key]) for r in rows}
    return names, cols, np.array([[values.get((i, j), np.nan) for j in cols] for i in names])


def ranked(rows):
    """Cumulative counts at distinct thresholds, including the empty selection."""
    values, index = np.unique(-col(rows, "score"), return_inverse=True)
    pos = np.r_[0.0, np.cumsum(np.bincount(index, weights=col(rows, "positive")))]
    neg = np.r_[0.0, np.cumsum(np.bincount(index, weights=col(rows, "negative")))]
    if min(pos[-1], neg[-1]) <= 0:
        raise ValueError("Positive and negative samples are both required")
    return -values, pos, neg


def plot_T71(rows):
    fig, ax = panel()
    for val in (0.2, 0.4, 0.6, 0.8):
        r = np.linspace(val / (2 - val), 1, 120)
        p = val * r / (2 * r - val)
        ax.plot(r, p, color="#cbd2db", lw=1, ls="--")
        ax.text(1.018, p[-1], f"{val:.1f}", fontsize=9.5, color=GRAY, va="center")
    ax.text(1.019, 0.965, r"$F_1$", color=GRAY, fontsize=10)
    for name, rs, c in groups(rows, "method"):
        _, tp, fp = ranked(rs)
        r, p = tp / tp[-1], tp / np.maximum(tp + fp, 1)
        ap = np.sum(np.diff(r) * p[1:])
        ax.step(r, p, where="pre", color=c, label=f"{name}  {ap:.3f}")
    ax.set(
        xlim=(0, 1.08),
        ylim=(0, 1.02),
        xlabel="Recall",
        ylabel="Precision",
        xticks=np.linspace(0, 1, 6),
    )
    top(ax, title="Average precision", title_fontsize=10)
    return fig


def plot_T72(rows):
    fig, ax = panel()
    for name, rs, c in groups(rows, "method"):
        _, tp, fp = ranked(rs)
        x, y = fp / fp[-1], tp / tp[-1]
        # A small positive x substitutes for zero only to clip the first step on log axes.
        ax.step(np.maximum(x, 1e-7), y, where="post", label=name, color=c)
    chance = np.geomspace(1e-4, 0.1, 128)
    ax.plot(chance, chance, color=GRAY, ls="--", lw=1.3)
    ax.set(
        xscale="log",
        xlim=(1e-4, 0.1),
        ylim=(0, 1.02),
        xlabel="False positive rate",
        ylabel="True positive rate",
    )
    ax.grid()
    top(ax)
    return fig


def plot_T73(rows):
    rows = ordered(rows, "left")
    fig, (ax, hist) = panel(4.65, nrows=2, sharex=True, gridspec_kw={"height_ratios": [3.2, 1]})
    n, p, h = (col(rows, k) for k in ("count", "mean_score", "positive"))
    lo, hi = col(rows, "left"), col(rows, "right")
    keep = n > 0
    n, p, h = n[keep], p[keep], h[keep]
    y, z = h / n, 1.96
    centre = (h + 0.5 * z * z) / (n + z * z)
    radius = z * np.sqrt(n * y * (1 - y) + z * z / 4) / (n + z * z)
    ax.plot([0, 1], [0, 1], color=GRAY, lw=1.3, ls="--", label="Perfect calibration")
    ax.vlines(p, y, p, color=GOLD, lw=3, alpha=0.7)
    ax.errorbar(
        p,
        y,
        yerr=np.maximum(0, [y - centre + radius, centre + radius - y]),
        color=BLUE,
        fmt="o-",
        mec="white",
        capsize=2.5,
        elinewidth=1.1,
        label="95% Wilson interval",
    )
    tag(ax, 0.035, 0.895, f"ECE = {np.average(abs(y-p), weights=n):.3f}", color=INK)
    ax.set(ylim=(-0.03, 1.04), xlim=(0, 1), ylabel="Observed frequency")
    ax.grid(axis="y")
    hist.bar(lo, col(rows, "count"), hi - lo, align="edge", color=TEAL, edgecolor="white", lw=0.9)
    hist.set(xlabel="Predicted link probability", ylabel="Pairs")
    hist.yaxis.set_major_locator(MaxNLocator(3, integer=True))
    top(ax)
    return fig


def plot_T74(rows):
    fig, ax = panel()
    score, tp, fp = ranked(rows)
    cost_fp, cost_fn = float(rows[0]["fp_cost"]), float(rows[0]["fn_cost"])
    n = tp[-1] + fp[-1]
    x = score[::-1]
    a = fp[:0:-1] * cost_fp / n
    b = (tp[-1] - tp[:0:-1]) * cost_fn / n
    best = np.argmin(a + b)
    ax.stackplot(
        x, a, b, colors=[BLUE, RED], alpha=0.72, labels=["False links", "Missed links"], step="pre"
    )
    ax.step(x, a + b, color=INK, where="pre", lw=1.6)
    ax.axvline(x[best], color=INK, ls="--", lw=1.1)
    ax.scatter(x[best], a[best] + b[best], s=56, color=INK, edgecolor="white", zorder=4)
    ax.set(
        xlim=(x.min(), x.max()),
        ylim=(0, 1.08 * max(a + b)),
        xlabel="Decision threshold",
        ylabel="Mean cost per candidate",
    )
    ax.plot([], [], color=INK, label=f"Minimum at {x[best]:.2f}")
    top(ax)
    return fig


def plot_T75(rows):
    fig = plt.figure(figsize=(6.55, 4.35), layout="constrained")
    methods = list(groups(rows, "method"))
    gs = fig.add_gridspec(
        1 + len(methods), 1, height_ratios=[6] + [0.62] * len(methods), hspace=0.035
    )
    main = fig.add_subplot(gs[0])
    main.plot([0, 1], [0, 1], color=GRAY, ls="--", lw=1.2)
    main.tick_params(labelbottom=False)
    for j, (name, rs, c) in enumerate(methods):
        rs = ordered(rs, "rank")
        hit = col(rs, "hit")
        x = np.arange(1, len(hit) + 1) / len(hit)
        main.step(np.r_[0, x], np.r_[0, np.cumsum(hit) / sum(hit)], where="post", color=c)
        ax = fig.add_subplot(gs[j + 1], sharex=main)
        ax.vlines(x[hit == 1], 0, 1, colors=c, lw=1.15)
        ax.set(ylim=(0, 1), yticks=[])
        ax.set_ylabel(name, rotation=0, va="center", ha="right", color=c, fontsize=11)
        ax.spines[["left", "bottom"]].set_visible(False)
        ax.tick_params(bottom=False, labelbottom=False)
    main.set(xlim=(0, 1), ylim=(0, 1.02), ylabel="Fraction of positives found")
    main.grid(axis="y")
    ax.tick_params(bottom=True, labelbottom=True)
    ax.spines["bottom"].set_visible(True)
    ax.set_xlabel("Fraction of ranked pairs inspected")
    ax.xaxis.set_major_formatter(PercentFormatter(1))
    return fig


def plot_T76(rows):
    fig, ax = panel()
    methods, levels, mat = table(rows, "method", "missing_fraction", "ap")
    ix = np.argsort(np.array(levels, float))
    x = np.asarray(levels, float)[ix]
    ranks = rankdata(-mat[:, ix], axis=0, method="average")
    for j, (name, y) in enumerate(zip(methods, ranks)):
        c = COLORS[j % len(COLORS)]
        ax.plot(x, y, "o-", ms=7, mec="white", color=c, lw=2)
        ax.annotate(
            name, (x[-1], y[-1]), xytext=(8, 0), textcoords="offset points", va="center", color=c
        )
    ax.set(
        xlabel="Fraction of edges withheld",
        ylabel="Rank by average precision",
        xlim=(x[0] - 0.02 * np.ptp(x), x[-1] + 0.27 * np.ptp(x)),
        xticks=x,
        yticks=np.arange(1, len(methods) + 1),
        ylim=(len(methods) + 0.5, 0.5),
    )
    ax.xaxis.set_major_formatter(PercentFormatter(1))
    ax.grid(axis="x")
    return fig


def plot_T77(rows):
    fig, ax = panel(4.55)
    bins = labels(rows, "low_bin")
    bins.extend(k for k in labels(rows, "high_bin") if k not in bins)
    gains = np.full((len(bins), len(bins)), np.nan)
    for r in rows:
        if int(r["count"]) >= 30:
            gains[bins.index(r["low_bin"]), bins.index(r["high_bin"])] = 100 * (
                float(r["recall"]) - float(r["reference"])
            )
    limit = max(1, np.nanmax(abs(gains)))
    im = ax.imshow(gains, cmap=DIV, vmin=-limit, vmax=limit, aspect="auto")
    for i, j in zip(*np.where(np.isfinite(gains))):
        v = gains[i, j]
        ax.text(
            j,
            i,
            f"{v:+.1f}",
            color="white" if abs(v) > 0.64 * limit else INK,
            ha="center",
            va="center",
            fontsize=10.5,
        )
    ax.set(
        xticks=range(len(bins)),
        xticklabels=bins,
        yticks=range(len(bins)),
        yticklabels=bins,
        xlabel="Higher endpoint degree",
        ylabel="Lower endpoint degree",
    )
    ax.tick_params(length=0, labelsize=10)
    ax.spines[:].set_visible(False)
    cmbar(fig, ax, im, "Recall gain (pp)")
    return fig


def plot_T78(rows):
    fig, ax = panel()
    x = np.linspace(0, 1, 240)
    data = []
    for name, rs, c in groups(rows, "sample"):
        s = col(rs, "score")
        if np.ptp(s) == 0:
            raise ValueError("Kernel density requires variation within each group")
        kde = gaussian_kde(s, bw_method=0.22)
        y = kde(x) + kde(-x) + kde(2 - x)
        data.append((name, y, np.median(s), c))
    ymax = max(d[1].max() for d in data)
    for j, (name, y, med, c) in enumerate(data):
        base = len(data) - 1 - j
        y = 1.50 * y / ymax
        ax.fill_between(x, base, base + y, color="white", zorder=3 * j)
        ax.fill_between(x, base, base + y, color=c, alpha=0.55, zorder=3 * j + 1)
        ax.plot(x, base + y, color=c, lw=1.45, zorder=3 * j + 2)
        ax.vlines(med, base, base + np.interp(med, x, y), color=INK, lw=1.1, zorder=3 * j + 2)
    ax.set(
        xlim=(0, 1),
        ylim=(0, len(data) + 0.65),
        yticks=np.arange(len(data)) + 0.06,
        yticklabels=[d[0] for d in data[::-1]],
        xlabel="Link score",
    )
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    return fig


def plot_T79(rows):
    fig, ax = panel()
    _, methods, times = table(rows, "task", "method", "seconds")
    times[(times <= 0) | ~np.isfinite(times)] = np.inf
    if not np.all(np.isfinite(times.min(axis=1))):
        raise ValueError("Each task needs at least one positive runtime")
    ratios = times / times.min(axis=1)[:, None]
    xmax = 2 ** max(2, np.ceil(np.log2(np.max(ratios[np.isfinite(ratios)]))))
    for j, name in enumerate(methods):
        x = np.unique(np.r_[1, ratios[:, j][np.isfinite(ratios[:, j])], xmax])
        y = (ratios[:, j, None] <= x).mean(axis=0)
        ax.step(x, y, where="post", color=COLORS[j % len(COLORS)], label=name)
    ax.set_xscale("log", base=2)
    ax.set(
        xticks=2 ** np.arange(0, np.log2(xmax) + 1),
        xlim=(1, xmax),
        ylim=(0, 1.03),
        xlabel="Time relative to the fastest solver",
        ylabel="Fraction of tasks solved",
    )
    ax.xaxis.set_major_formatter(mpl.ticker.StrMethodFormatter("{x:g}×"))
    ax.grid()
    top(ax, 4)
    return fig


def plot_T80(rows):
    fig, ax = panel()
    a, b = col(rows, "estimate"), col(rows, "reference")
    x, y = (a + b) / 2, a - b
    mu, sd = y.mean(), y.std(ddof=1)
    ax.axhspan(mu - 1.96 * sd, mu + 1.96 * sd, color=BLUE, alpha=0.065)
    ax.scatter(x, y, s=19, color=BLUE, alpha=0.65, edgecolor="white", linewidth=0.35)
    ax.axhline(0, color=GRAY, lw=0.9)
    for k, label in [(-1.96, "Lower"), (0, "Bias"), (1.96, "Upper")]:
        v = mu + k * sd
        ax.axhline(v, color=RED if k == 0 else INK, lw=1.25, ls="-" if k == 0 else "--")
        ax.text(
            0.99,
            v,
            f"{label} {v:+.2f}",
            transform=ax.get_yaxis_transform(),
            va="center",
            ha="right",
            bbox={"fc": "white", "ec": "none", "pad": 2},
            fontsize=10,
        )
    ax.set(
        xlabel="Mean of estimated and reference degree",
        ylabel="Estimated − reference degree",
        xlim=(min(x) - 0.035 * np.ptp(x), max(x) + 0.31 * np.ptp(x)),
    )
    return fig


def plot_T81(rows):
    fig, ax = panel()
    x, y, t = col(rows, "bytes_per_vector"), col(rows, "recall"), col(rows, "latency_ms")
    order = np.lexsort((-y, x))
    best = order[np.r_[True, np.diff(np.maximum.accumulate(y[order])) > 0]]
    ax.plot(x[best], y[best], color=INK, lw=1.25, zorder=1, label="Memory–recall frontier")
    im = ax.scatter(x, y, c=t, cmap="viridis_r", s=52, lw=0.65, edgecolors="white", zorder=2)
    ax.scatter(x[best], y[best], s=66, facecolors="none", edgecolors=INK, lw=1, zorder=3)
    ax.set(xlabel="Index memory (bytes / vector)", ylabel="Recall@10")
    ax.grid()
    ax.legend(loc="lower right")
    cmbar(fig, ax, im, "Latency (ms)")
    return fig


def plot_T82(rows):
    fig, ax = panel()
    deadline = float(rows[0]["deadline_ms"])
    for name, rs, c in groups(rows, "method"):
        x = np.sort(col(rs, "latency_ms"))
        y = np.arange(len(x), 0, -1) / len(x)
        ax.step(x, y, where="pre", color=c, label=name, lw=1.65)
    ax.axvline(deadline, ls="--", lw=1.3, color=INK, label=f"{deadline:g} ms limit")
    ax.set(
        xscale="log",
        yscale="log",
        xlabel="Query latency (ms)",
        ylabel="Fraction at or above latency",
    )
    ax.grid()
    top(ax, 4)
    return fig


def plot_T83(rows):
    fig, ax = panel()
    names, stages, t = table(rows, "configuration", "stage", "microseconds")
    order = np.argsort(t.sum(axis=1))
    x = np.arange(len(names))
    left = np.zeros_like(x, float)
    for j, stage in enumerate(stages):
        v = t[order, j]
        ax.barh(
            x,
            v,
            height=0.66,
            left=left,
            color=[BLUE, TEAL, GOLD, RED, PURPLE, GRAY][j % 6],
            label=stage,
            edgecolor="white",
            linewidth=0.65,
        )
        left += v
    for i, val in enumerate(left):
        ax.text(val + 0.015 * max(left), i, f"{val:.0f}", va="center", fontsize=10)
    ax.set(
        yticks=x,
        yticklabels=np.array(names)[order],
        xlim=(0, 1.13 * max(left)),
        xlabel="Mean time per query (µs)",
    )
    ax.invert_yaxis()
    ax.grid(axis="x")
    ax.tick_params(axis="y", length=0)
    top(ax, len(stages))
    return fig


def plot_T84(rows):
    fig, ax = panel()
    for name, rs, c in groups(rows, "search"):
        _, budget, d = table(rs, "query", "evaluations", "distance_ratio", sort="columns")
        x = np.array(budget, float)
        q25, med, q75 = np.quantile(np.minimum.accumulate(d, axis=1), [0.25, 0.5, 0.75], axis=0)
        ax.fill_between(x, q25, q75, color=c, alpha=0.14, step="post", linewidth=0)
        ax.step(x, med, color=c, where="post", label=name)
    ax.axhline(1, color=GRAY, ls="--", lw=1.1)
    ax.set(xlabel="Distance evaluations", ylabel="Best distance / exact distance")
    ax.set_xscale("log", base=2)
    ax.xaxis.set_major_formatter(mpl.ticker.StrMethodFormatter("{x:g}"))
    ax.grid(axis="y")
    top(ax)
    return fig


def plot_T85(rows):
    fig, axes = panel(4.05, ncols=2)
    for name, rs, c in groups(rows, "algorithm"):
        _, threads, t = table(rs, "repeat", "threads", "seconds", sort="columns")
        x = np.array(threads, float)
        base = t[:, np.flatnonzero(x == 1)[0], None]
        y = np.median(base / t, axis=0)
        for j, ax in enumerate(axes):
            ax.plot(x, y if j == 0 else y / x, "o-", color=c, mec="white", ms=6, label=name)
    axes[0].plot([1, max(x)], [1, max(x)], "--", lw=1.15, color=GRAY)
    axes[1].axhline(1, ls="--", lw=1.15, color=GRAY)
    axes[0].set_ylabel("Speedup")
    axes[1].set_ylabel("Parallel efficiency")
    axes[1].yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    axes[0].legend(loc="upper left", fontsize=9.5)
    for ax in axes:
        ax.set(xlabel="Worker threads", ylim=(0, None))
        ax.grid(axis="y")
    return fig


def plot_T86(rows):
    fig, (ax, summary) = panel(4.45, ncols=2, sharey=True, gridspec_kw={"width_ratios": [4.8, 1.2]})
    src, dst, scores = table(rows, "source", "target", "auc")
    scores = scores[:, [dst.index(s) for s in src]]
    diff = 100 * (scores - np.diag(scores)[None, :])
    np.fill_diagonal(diff, np.nan)
    m = np.nanmean(diff, axis=1)
    lim = max(abs(diff[np.isfinite(diff)]))
    ax.imshow(diff, aspect="auto", cmap=DIV, vmin=-lim, vmax=lim)
    for (i, j), v in np.ndenumerate(diff):
        ax.text(
            j,
            i,
            f"{v:+.1f}" if np.isfinite(v) else "—",
            fontsize=10.25,
            va="center",
            ha="center",
            color="white" if abs(v) > 0.63 * lim else INK,
        )
    x = np.arange(len(src))
    ax.set(
        xticks=x,
        xticklabels=src,
        yticks=x,
        yticklabels=src,
        xlabel="Target domain",
        ylabel="Training domain",
    )
    ax.tick_params(length=0, labelsize=10)
    ax.spines[:].set_visible(False)
    summary.barh(x, m, color=np.where(m < 0, BLUE, RED), height=0.6)
    summary.axvline(0, lw=1, color=INK)
    summary.tick_params(axis="y", length=0)
    summary.spines["left"].set_visible(False)
    summary.xaxis.set_major_locator(MaxNLocator(3))
    summary.set_xlabel("Mean (pp)", fontsize=10.5)
    ax.set_title("AUC change from target-only training (pp)", fontsize=11.5)
    return fig


def plot_T87(rows):
    fig, ax = panel()
    _, names, s = table(rows, "split", "method", "score")
    lo, hi = (rankdata(-s, axis=1, method=m) for m in ["min", "max"])
    probs = np.array(
        [(((lo <= k) & (hi >= k)) / (hi - lo + 1)).mean(axis=0) for k in range(1, len(names) + 1)]
    )
    rank = (lo + hi).mean(axis=0) / 2
    order = np.argsort(rank)
    x = np.arange(len(names))
    left = np.zeros(len(names))
    cmap = LinearSegmentedColormap.from_list("rank", [BLUE, "#67b7b1", "#f4deb4", RED])
    for k, p in enumerate(probs):
        width = p[order]
        ax.barh(
            x,
            width,
            left=left,
            color=cmap(k / max(1, len(names) - 1)),
            height=0.7,
            edgecolor="white",
            lw=0.7,
            label=str(k + 1),
        )
        for j, w in enumerate(width):
            if w > 0.12:
                ax.text(
                    left[j] + w / 2,
                    j,
                    f"{w:.0%}",
                    va="center",
                    ha="center",
                    fontsize=9.6,
                    color="white" if k in (0, len(names) - 1) else INK,
                )
        left += width
    ax.set(
        yticks=x,
        yticklabels=np.array(names)[order],
        xlim=(0, 1),
        xlabel="Fraction of repeated splits",
    )
    ax.invert_yaxis()
    ax.tick_params(axis="y", length=0)
    ax.xaxis.set_major_formatter(PercentFormatter(1))
    top(ax, len(names), title="Rank")
    return fig


def plot_T88(rows):
    fig, ax = panel()
    rs = ordered(rows, "epoch")
    x, a, b = (col(rs, k) for k in ["epoch", "training_loss", "validation_loss"])
    k = np.argmin(b)
    ax.fill_between(x, a, b, color=GOLD, alpha=0.19, lw=0)
    ax.plot(x, a, color=BLUE, label="Training")
    ax.plot(x, b, color=RED, label="Validation")
    ax.axvline(x[k], ls="--", color=INK, lw=1.15, label=f"Selected epoch {x[k]:g}")
    ax.scatter([x[k]], [b[k]], s=57, color=RED, edgecolor="white", zorder=4)
    ax.set(xlim=(x[0], x[-1]), xlabel="Training epoch", ylabel="Binary cross-entropy")
    ax.grid(axis="y")
    top(ax)
    return fig


def plot_T89(rows):
    fig, ax = panel()
    rs = ordered(rows, "step")
    y = 100 * col(rs, "average_precision")
    v = np.r_[y[0], np.diff(y), y[-1]]
    x = np.arange(len(v))
    floor = 5 * np.floor((min(y) - 0.08 * np.ptp(y) - 1) / 5)
    for i, delta in enumerate(v):
        total = i in [0, len(v) - 1]
        start = floor if total else y[i - 1]
        end = delta if total else start + delta
        color = BLUE if total else (TEAL if delta >= 0 else RED)
        ax.bar(i, end - start, bottom=start, width=0.68, color=color)
        if i < len(y):
            ax.plot([i + 0.34, i + 0.66], [end, end], lw=1.05, ls=":", color=INK)
        ax.annotate(
            f"{delta:.1f}" if total else f"{delta:+.1f}",
            (i, max(start, end)),
            xytext=(0, 4),
            textcoords="offset points",
            ha="center",
            fontsize=10,
        )
    ax.set(
        xticks=x,
        xticklabels=[r["component"] for r in rs] + ["Full"],
        ylabel="Average precision (%)",
        ylim=(floor, max(y) + 0.17 * (max(y) - floor)),
    )
    ax.tick_params(axis="x", labelsize=10, length=0)
    ax.grid(axis="y")
    return fig


def plot_T90(rows):
    fig, ax = panel()
    yn, xn, z = table(rows, "log10_decay", "log10_rate", "validation_loss", sort=True)
    x, y = np.array(xn, float), np.array(yn, float)
    im = ax.contourf(x, y, z, levels=15, cmap=SEQ.reversed())
    ax.scatter(*np.meshgrid(x, y), s=4, color="white", alpha=0.62, lw=0)
    i, j = np.unravel_index(np.nanargmin(z), z.shape)
    ax.scatter(
        x[j],
        y[i],
        s=145,
        marker="*",
        color=RED,
        edgecolor="white",
        linewidth=0.85,
        label=f"Best grid point   {z[i,j]:.3f}",
    )
    ax.set(xlabel=r"$\log_{10}$ learning rate", ylabel=r"$\log_{10}$ weight decay")
    cmbar(fig, ax, im, "Validation loss")
    top(ax, 1)
    return fig


def plot_T91(rows):
    fig, ax = panel()
    for i, (name, rs, c) in enumerate(groups(rows, "factor")):
        effects = col(rs, "elementary_effect")
        x, y = np.mean(abs(effects)), effects.std(ddof=1)
        ax.scatter([x], [y], color=c, s=74, lw=0.7, edgecolor="white", zorder=3, label=name)
    xmax, ymax = ax.dataLim.max * 1.12
    d = min(xmax, ymax)
    ax.plot([0, d], [0, d], color=GRAY, lw=1.1, ls="--")
    ax.set(
        xlim=(0, xmax),
        ylim=(0, ymax),
        xlabel=r"Mean absolute elementary effect  $\mu^{*}$",
        ylabel=r"Standard deviation  $\sigma$",
    )
    ax.grid()
    ax.legend(loc="center left", bbox_to_anchor=(1, 0.5), handlelength=1.1, labelspacing=0.95)
    return fig


def plot_T92(rows):
    fig, ax = panel()
    x, y = col(rows, "original_distance"), col(rows, "embedded_distance")
    im = ax.hexbin(x, y, gridsize=(36, 24), mincnt=1, cmap=SEQ, bins="log", linewidths=0.22)
    bins = np.linspace(min(x), max(x), 21)
    xm, ym = [], []
    for a, b in zip(bins, bins[1:]):
        keep = (x >= a) & (x < b)
        if keep.sum() >= 10:
            xm.append(x[keep].mean())
            ym.append(np.median(y[keep]))
    d = min(max(x), max(y))
    ax.plot([0, d], [0, d], ls="--", color=INK, lw=1.1, label="Equal distance")
    ax.plot(xm, ym, "o-", color=RED, mec="white", ms=4, lw=1.5, label="Bin median")
    ax.set(xlabel="Original distance", ylabel="Embedding distance", xlim=(0, None), ylim=(0, None))
    cmbar(fig, ax, im, "Pairs per hexagon")
    top(ax)
    return fig


def plot_T93(rows):
    fig, ax = panel()
    for label, rs, c in groups(rows, "group"):
        x, y, u, v = (col(rs, k) for k in ("x_before", "y_before", "x_after", "y_after"))
        ax.scatter(x, y, facecolors="none", edgecolors=c, s=15, linewidth=0.65, alpha=0.5)
        ax.scatter(u, v, color=c, s=15, linewidth=0, alpha=0.72, label=label)
        a, b = x.mean(), y.mean()
        ax.scatter([a], [b], s=44, color="white", edgecolor=INK, lw=1, zorder=4)
        ax.annotate(
            "",
            xy=(u.mean(), v.mean()),
            xytext=(a, b),
            arrowprops={"arrowstyle": "-|>", "color": INK, "lw": 1.65, "mutation_scale": 14},
        )
    ax.set(xlabel="Aligned coordinate 1", ylabel="Aligned coordinate 2", aspect="equal")
    ax.margins(0.09)
    top(ax, 4, title="Open  ·  before       Filled  ·  after", title_fontsize=10)
    return fig


def plot_T94(rows):
    fig, ax = panel()
    groups_v = labels(rows, "cluster")
    idx = np.array([groups_v.index(r["cluster"]) for r in rows])
    xy = np.column_stack([col(rows, k) for k in rows[0] if k.startswith("feature_")])
    n = np.bincount(idx)
    if len(n) < 2:
        raise ValueError("Silhouette requires at least two clusters")
    d = cdist(xy, xy)
    means = np.column_stack([d[:, idx == j].mean(axis=1) for j in range(len(n))])
    ids = np.arange(len(idx)), idx
    a = means[ids] * n[idx] / np.maximum(n[idx] - 1, 1)
    means[ids] = np.inf
    b = means.min(axis=1)
    s = np.where(n[idx] > 1, (b - a) / np.maximum(np.maximum(a, b), 1e-12), 0)
    start, ticks = 0, []
    for j, size in enumerate(n):
        v = np.sort(s[idx == j])
        ax.fill_betweenx(
            start + np.arange(size), 0, v, color=COLORS[j % len(COLORS)], lw=0, step="mid"
        )
        ticks.append(start + 0.5 * size)
        start += size + max(3, 0.028 * len(s))
    ax.axvline(0, color=INK, lw=1)
    ax.axvline(s.mean(), ls="--", color=INK, lw=1.4, label=f"Mean  {s.mean():.2f}")
    ax.legend(loc="upper right")
    ax.set(
        yticks=ticks,
        yticklabels=groups_v,
        ylim=(-2, start + 0.09 * len(s)),
        xlabel="Silhouette coefficient",
        xlim=(min(-0.1, min(s) - 0.04), 1),
    )
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    return fig


def plot_T95(rows):
    fig, (ax, acc) = panel(4.55, nrows=2, sharex=True, gridspec_kw={"height_ratios": [1.25, 1]})
    for name, rs, c in groups(rows, "layer"):
        sv = np.sort(col(rs, "singular_value"))[::-1]
        y = sv**2 / np.sum(sv**2)
        x = np.arange(1, len(y) + 1)
        k = np.searchsorted(np.cumsum(y), 0.90)
        ax.plot(x, y, color=c, label=f"{name}  ({x[k]})")
        acc.plot(x, np.cumsum(y), color=c)
        acc.scatter(x[k], np.cumsum(y)[k], color=c, edgecolor="white", s=42, zorder=3)
    acc.axhline(0.90, color=GRAY, ls="--", lw=1.1)
    ax.set(xscale="log", yscale="log", ylabel="Energy share")
    acc.set(xlabel="Singular value rank", ylabel="Cumulative", ylim=(0, 1.055))
    acc.yaxis.set_major_formatter(PercentFormatter(1))
    for a in [ax, acc]:
        a.grid(axis="y")
    top(ax, 3, title="Representation (rank for 90% energy)", title_fontsize=10.5)
    return fig


def plot_T96(rows):
    fig, ax = panel()
    for name, rs, c in groups(rows, "strategy"):
        _, error, correct = ranked(
            [dict(score=r["confidence"], positive=r["errors"], negative=r["correct"]) for r in rs]
        )
        total = (error + correct)[1:]
        x = total / total[-1]
        y = error[1:] / total
        ax.step(x, y, color=c, where="post", label=name)
    baseline = error[-1] / total[-1]
    ax.axhline(baseline, color=GRAY, ls="--", lw=1.1)
    ax.set(
        xlabel="Coverage of accepted predictions",
        ylabel="Error rate among accepted pairs",
        xlim=(0, 1),
        ylim=(0, None),
    )
    ax.xaxis.set_major_formatter(PercentFormatter(1))
    ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=1))
    ax.grid(axis="y")
    top(ax)
    return fig


def plot_T97(rows):
    fig, ax = panel()
    null, obs = col(rows, "permuted_gain"), float(rows[0]["observed_gain"])
    k = (null >= obs).sum()
    p = (1 + k) / (1 + len(null))
    edges = np.histogram_bin_edges(null, bins=36)
    ax.hist(
        [null[null < obs], null[null >= obs]],
        bins=edges,
        stacked=True,
        color=[BLUE, RED],
        edgecolor="white",
        lw=0.7,
        label=["Below observed", "Upper tail"],
    )
    ax.axvline(obs, ls="--", color=INK, lw=1.45, label=f"Observed  {obs:.3f}")
    ax.margins(y=0.16)
    ax.text(
        0.98 if obs < np.median(null) else 0.025,
        0.925,
        f"One-sided p = {p:.4f}",
        transform=ax.transAxes,
        ha="right" if obs < np.median(null) else "left",
        bbox={"fc": "white", "ec": "none", "pad": 2},
    )
    ax.set(xlabel="Difference in average precision", ylabel="Permutations")
    ax.grid(axis="y")
    top(ax)
    return fig


def plot_T98(rows):
    fig, ax = panel()
    edges = labels(rows, "edge")
    for key, name, c, marker in [
        ("11", "Recovered", TEAL, "o"),
        ("10", "Missed", RED, "x"),
        ("01", "Spurious", BLUE, "+"),
    ]:
        rs = [r for r in rows if str(int(r["truth"])) + str(int(r["predicted"])) == key]
        x = col(rs, "time")
        y = [edges.index(r["edge"]) for r in rs]
        ax.scatter(
            x, y, color=c, marker=marker, s=27 if key == "11" else 46, lw=1.3, label=name, zorder=3
        )
    ax.set(
        yticks=range(len(edges)), yticklabels=edges, xlabel="Observation window", ylabel="Node pair"
    )
    ax.tick_params(axis="y", length=0, labelsize=10)
    ax.grid(axis="y")
    ax.margins(y=0.075)
    ax.invert_yaxis()
    ax.spines["left"].set_visible(False)
    top(ax)
    return fig


def plot_T99(rows):
    fig, (ax, prob) = panel(4.6, nrows=2, sharex=True, gridspec_kw={"height_ratios": [2.3, 1]})
    rs = ordered(rows, "time")
    x, y, est, lo, hi, p = (
        col(rs, k) for k in ("time", "truth", "mean", "lower", "upper", "change_prob")
    )
    ax.fill_between(x, lo, hi, color=BLUE, alpha=0.22, lw=0, label="90% interval")
    ax.plot(x, est, color=BLUE, label="Estimate")
    ax.step(x, y, where="post", color=INK, ls="--", lw=1.6, label="True rate")
    prob.bar(x, p, width=0.92 * min(np.diff(x)), color=TEAL)
    for t in x[1:][np.diff(y) != 0]:
        prob.axvline(t, color=RED, ls="--", lw=1.2)
    ax.set(ylabel="Edge arrivals / step", xlim=(min(x), max(x)))
    prob.set(xlabel="Time step", ylabel="Change\nprobability", ylim=(0, 1.02))
    ax.grid(axis="y")
    top(ax)
    return fig


def plot_T100(rows):
    fig, ax = panel()
    times, obs, values = table(rows, "cohort", "window", "recovered", sort=True)
    _, _, n = table(rows, "cohort", "window", "eligible", sort=True)
    frac = np.divide(values, n, out=np.full_like(n, np.nan), where=n > 0)
    im = ax.imshow(frac, vmin=0, vmax=1, cmap=SEQ, aspect="auto")
    for (i, j), v in np.ndenumerate(frac):
        if np.isfinite(v):
            ax.text(
                j,
                i,
                f"{100*v:.0f}",
                va="center",
                ha="center",
                fontsize=9.7,
                color="white" if v > 0.58 else INK,
            )
    ax.set(
        yticks=range(len(times)),
        yticklabels=times,
        xticks=range(len(obs)),
        xticklabels=obs,
        xlabel="Evaluation window",
        ylabel="First appearance of edge",
    )
    ax.tick_params(length=0)
    ax.spines[:].set_visible(False)
    cb = cmbar(fig, ax, im, "Recovery rate")
    cb.ax.yaxis.set_major_formatter(PercentFormatter(1))
    return fig
