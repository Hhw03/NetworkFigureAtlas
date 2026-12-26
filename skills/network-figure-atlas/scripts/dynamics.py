"""Replay a dynamics gallery recipe using rows from csv.DictReader.

Each branch expects the column names from the matching example CSV. Rows
represent observations, histogram bins, or summaries as documented in metadata.
All calculations use the supplied data and are deterministic. No simulation or
file I/O occurs inside draw(). Values in T55 marked nan are obstacles.
"""

import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from matplotlib.colors import LinearSegmentedColormap, LogNorm

B = "#1f425e"
R = "#b73738"
T = "#00867c"
V = "#986819"
K = "#212121"
G = "#666666"
C = [B, R, T, V]
CM = LinearSegmentedColormap.from_list(
    "water", ["#f5f9fc", "#c3e5e7", "#5ab6b5", "#197d99", "#163e74", "#20233f"]
)
STYLE = {
    "font.family": "STIXGeneral",
    "font.size": 10.5,
    "mathtext.fontset": "stix",
    "axes.labelsize": 11.5,
    "axes.titlesize": 11.5,
    "axes.titleweight": "medium",
    "xtick.labelsize": 9.5,
    "ytick.labelsize": 9.5,
    "legend.fontsize": 9.4,
    "legend.frameon": False,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": K,
    "text.color": K,
    "axes.labelcolor": K,
    "xtick.color": K,
    "ytick.color": K,
    "axes.linewidth": 0.85,
    "axes.labelpad": 5.0,
    "lines.linewidth": 1.35,
    "lines.markersize": 4.0,
    "svg.fonttype": "none",
    "pdf.fonttype": 42,
    "figure.facecolor": "white",
    "axes.prop_cycle": mpl.cycler(color=C),
    "axes.axisbelow": True,
    "axes.grid": False,
    "legend.handlelength": 2.2,
    "legend.handletextpad": 0.65,
    "xtick.direction": "in",
    "ytick.direction": "in",
    "xtick.major.pad": 4,
    "ytick.major.pad": 4,
    "figure.constrained_layout.h_pad": 0.09,
    "figure.constrained_layout.w_pad": 0.12,
}


def _panels(ratio=(1,), height=4.02):
    fig, axs = plt.subplots(
        len(ratio),
        1,
        figsize=(6.35, height),
        layout="constrained",
        sharex=True,
        gridspec_kw={"height_ratios": ratio},
        squeeze=False,
    )
    axes = list(axs[:, 0])
    for ax in axes:
        ax.margins(x=0.035, y=0.09)
    return fig, *axes


def _legend(ax, ncols=2):
    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, 1.014),
        ncol=ncols,
        borderaxespad=0,
        columnspacing=1.5,
        labelspacing=0.45,
    )


def _ref(ax, y):
    ax.axhline(y, color=G, lw=1, ls=(0, (4, 3)), zorder=0)


def _summary(x, y, n=14):
    bins = np.geomspace(x.min() * 0.999, x.max() * 1.001, n + 1)
    groups = np.digitize(x, bins)
    rows = []
    for j in np.unique(groups):
        yy = y[groups == j]
        rows.append(
            (np.exp(np.mean(np.log(x[groups == j]))), np.mean(yy), *np.percentile(yy, [25, 75]))
        )
    return np.array(rows).T


def _degree_ticks(ax):
    from matplotlib.ticker import LogLocator, StrMethodFormatter, NullFormatter

    ax.xaxis.set_major_locator(LogLocator(base=10, subs=(1, 2, 3, 5, 7)))
    ax.xaxis.set_major_formatter(StrMethodFormatter("{x:g}"))
    ax.xaxis.set_minor_formatter(NullFormatter())


def _integer(ax, axis="x"):
    getattr(ax, axis + "axis").set_major_locator(MaxNLocator(integer=True, nbins=8))


def _cbar(fig, ax, mappable, label):
    cb = fig.colorbar(mappable, ax=ax, pad=0.03, aspect=21)
    cb.set_label(label, labelpad=7)
    cb.outline.set_linewidth(0.55)
    return cb


def _note(ax, message, x=0.04, y=0.94, ha="left", color=K):
    ax.text(x, y, message, ha=ha, va="top", transform=ax.transAxes, fontsize=10, color=color)


def draw(code, rows, family="default"):
    """Build a Matplotlib Figure from a recipe code such as T41 and CSV rows."""
    with mpl.rc_context(STYLE):
        return _draw(int(str(code).replace("T", "")), list(rows))


def _draw(i, rows):
    def cols(names):
        return np.array([[float(row[k]) for k in names.split()] for row in rows]).T

    if i in (46, 48, 49, 51, 52, 57, 61, 69):
        fig, a, b = _panels((1.75, 1) if i != 61 else (1.2, 1), 4.52)
    elif i == 66:
        fig, a, b, c = _panels((1.45, 1, 1), 4.85)
    elif i == 67:
        fig, axs = plt.subplots(1, 3, figsize=(6.8, 2.99), layout="constrained")
    else:
        fig, a = _panels()
    if i == 41:
        x, n = cols("degree count")
        a.loglog(x, n / n.sum(), ".", color="#929699", ms=5, label="Individual degrees")
        edges = np.unique(np.round(np.geomspace(1, x.max() + 1, 26)))
        counts = np.histogram(x, bins=edges, weights=n)[0]
        centers = np.sqrt(edges[:-1] * (edges[1:] - 1))
        p = counts / n.sum() / np.diff(edges)
        a.plot(
            centers[p > 0], p[p > 0], "-o", c=B, mfc="white", mew=1.3, label="Log-binned density"
        )
        a.set(xlabel=r"Degree, $k$", ylabel=r"Probability, $P(k)$")
        _legend(a)
    elif i == 42:
        x, n, m = cols("degree count_A count_B")
        for k, (count, color) in enumerate(zip([n, m], C)):
            surv = count[::-1].cumsum()[::-1] / count.sum()
            ok = surv > 0
            a.step(x[ok], surv[ok], where="pre", c=color, label=["Sample A", "Sample B"][k], lw=1.7)
        a.set(
            xscale="log",
            yscale="log",
            xlabel=r"Degree, $k$",
            ylabel=r"Tail probability, $P(K\geq k)$",
        )
        _legend(a)
    elif i == 43:
        x, y = cols("degree neighbor_mean")
        k, avg, lo, hi = _summary(x, y)
        a.fill_between(k, lo, hi, color=B, alpha=0.17, label="Interquartile range")
        a.plot(k, avg, "-o", color=B, mfc="white", mew=1.4, label="Bin mean")
        a.set(xscale="log", xlabel=r"Degree, $k$", ylabel=r"Mean neighbor degree, $k_{\rm nn}$")
        if x.max() / x.min() < 5:
            a.set_xscale("linear")
            _integer(a)
        else:
            _degree_ticks(a)
        _legend(a)
    elif i == 44:
        x, d, m, lo, hi = cols("threshold density null_mean q05 q95")
        a.fill_between(x, lo, hi, color=T, alpha=0.22, label="Null 5–95%")
        a.plot(x, m, "--", color=T, label="Null mean", lw=1.6)
        a.plot(x, d, "-o", color=B, mfc="white", mew=1.2, label="Observed")
        a.set(
            xlabel=r"Degree threshold, $k$", ylabel=r"Rich-club density, $\phi(>k)$", ylim=(0, None)
        )
        _integer(a)
        _legend(a, 3)
    elif i == 45:
        x, y = cols("degree clustering")
        scaling = "log" if x.max() / x.min() > 8 else "linear"
        h = a.hexbin(
            x,
            y,
            xscale=scaling,
            gridsize=(23, 14),
            mincnt=1,
            cmap="Blues",
            norm=LogNorm(vmin=0.4),
            linewidths=0.25,
            edgecolors="#6495B5",
        )
        k, avg, _, _ = _summary(x, y)
        a.plot(k, avg, "-o", color=R, mfc="white", mew=1.4, label="Mean per bin")
        a.set(xlabel=r"Degree, $k$", ylabel=r"Local clustering, $C_i$")
        cb = _cbar(fig, a, h, "Nodes per bin")
        ticks = [v for v in (1, 3, 10, 30, 100, 300, 1000, 3000, 10000) if v <= h.norm.vmax]
        cb.set_ticks(ticks, labels=[str(v) for v in ticks])
        _legend(a, 1)
        if scaling == "linear":
            _integer(a)
        else:
            _degree_ticks(a)
    elif i == 46:
        k, n, f = cols("core shell_size edges_fraction")
        a.bar(k, n, width=0.77, fc=B)
        a.set_ylabel("Nodes in shell")
        b.fill_between(k, 0, f, color=T, alpha=0.14, step="post")
        b.step(k, f, where="post", color=T)
        b.plot(k, f, "o", c=T)
        b.set(xlabel=r"Core index, $k$", ylabel="Edge fraction", ylim=(0, 1.12), yticks=[0, 0.5, 1])
        _integer(b)
    elif i == 47:
        x, cl, sc, dist, sd = cols("p clustering c_sd path l_sd")
        for y, err, color, mkr, name in zip(
            [cl, dist], [sc, sd], C, ["o", "s"], ["Clustering, $C/C_0$", "Path length, $L/L_0$"]
        ):
            a.fill_between(x, np.maximum(0, y - err), y + err, color=color, alpha=0.17)
            a.plot(x, y, "-" + mkr, color=color, mfc="white", mew=1.3, label=name)
        a.set(
            xscale="log",
            xlabel=r"Rewiring probability, $p$",
            ylabel="Ratio to regular lattice",
            ylim=(0, 1.12),
        )
        _legend(a)
    elif i == 48:
        e, ipr = cols("eigenvalue ipr")
        a.hist(e, bins=42, density=True, color=B, rwidth=0.92)
        a.set_ylabel("Spectral density")
        b.scatter(e, ipr, s=12, c=V, alpha=0.72, edgecolors="none")
        _ref(b, 1 / len(e))
        b.set(yscale="log", xlabel=r"Adjacency eigenvalue, $\lambda$", ylabel="IPR")
    elif i == 49:
        t, p, n = cols("time return_prob volume")
        a.loglog(t, p, c=B, label="Return probability")
        a.axhline(1 / n[0], c=R, ls="--", lw=1.4, label=r"Uniform limit, $1/N$")
        a.set_ylabel(r"$P_{\mathrm{return}}(t)$")
        _legend(a)
        exponent = -2 * np.gradient(np.log(p), np.log(t))
        b.plot(t, exponent, c=T)
        b.set(xlabel=r"Walk length, $t$", ylabel=r"Effective $d_s$", ylim=(-0.08, None))
        b.yaxis.set_major_locator(MaxNLocator(integer=True, nbins=4))
    elif i == 50:
        d, t, h, N = cols("start time hits total")
        for dist, color in zip(np.unique(d), C):
            ok = d == dist
            a.step(
                np.r_[1, t[ok]],
                np.r_[0, np.cumsum(h[ok]) / N[ok]],
                where="post",
                c=color,
                label=f"$x_0={dist:g}$",
            )
        a.set(
            xscale="log",
            xlabel=r"Time, $t$",
            ylabel=r"First-passage CDF, $P(T\leq t)$",
            ylim=(0, 1.04),
        )
        _legend(a, 3)
    elif i == 51:
        time, x, p = cols("time site mass")
        t, ti = np.unique(time, return_inverse=True)
        u, xi = np.unique(x, return_inverse=True)
        mat = np.full((len(t), len(u)), np.nan)
        mat[ti, xi] = p
        image = a.pcolormesh(u, t, mat, cmap=CM, shading="nearest", norm=mpl.colors.PowerNorm(0.47))
        a.set_ylabel(r"Time, $t$")
        _cbar(fig, [a, b], image, "Probability mass")
        for idx, color in zip([len(t) // 10, len(t) // 2, len(t) - 1], C):
            b.plot(u, mat[idx], c=color, lw=1.65, label=f"$t={t[idx]:g}$")
        b.set(xlabel=r"Lattice site, $x$", ylabel="Mass", ylim=(0, None))
        _legend(b, 3)
    elif i == 52:
        x, y = cols("time msd")
        a.loglog(x, y, c=B)
        a.set_ylabel(r"MSD, $\langle\Delta x^2\rangle$")
        alpha = np.gradient(np.log(y), np.log(x))
        _ref(b, 1)
        b.fill_between(x, 1, alpha, where=alpha > 1, interpolate=True, color=R, alpha=0.17)
        b.fill_between(x, 1, alpha, where=alpha <= 1, interpolate=True, color=T, alpha=0.20)
        b.plot(x, alpha, c=K)
        b.set(
            xlabel=r"Lag time, $t$",
            ylabel=r"Local $\alpha$",
            ylim=(min(-0.04, alpha.min() - 0.04), max(1.12, alpha.max() + 0.1)),
        )
    elif i == 53:
        x, y, g, alpha = cols("center density gaussian alpha2")
        ok = y > 0
        a.semilogy(x[ok], y[ok], "o", mfc="white", mew=1.25, ms=4.4, c=B, label="Empirical density")
        a.plot(x, g, "--", c=R, lw=1.7, label="Gaussian")
        a.set(
            xlabel=r"Standardized displacement, $z$",
            ylabel=r"Density, $p(z)$",
            ylim=(y[ok].min() * 0.57, None),
        )
        a.set_xlim(-max(abs(x[ok])) - 0.25, max(abs(x[ok])) + 0.25)
        _note(a, rf"$\alpha_2 = {alpha[0]:.3f}$")
        _legend(a)
    elif i == 54:
        d, r, t = cols("distance rate mfpt")
        for j, (dist, color) in enumerate(zip(np.unique(d), C)):
            ok = d == dist
            x, y = r[ok], t[ok]
            a.loglog(x, y, c=color, label=f"$d={dist:.2f}$")
            ix = np.argmin(y)
            a.plot(x[ix], y[ix], "o", mfc="white", mew=1.8, c=color, ms=6)
        a.set(xlabel=r"Resetting rate, $r$", ylabel=r"Mean first-passage time, $\langle T\rangle$")
        _legend(a, 3)
    elif i == 55:
        x, y, p = cols("x y probability")
        u, xi = np.unique(x, return_inverse=True)
        v, yi = np.unique(y, return_inverse=True)
        z = np.full((len(v), len(u)), np.nan)
        z[yi, xi] = p
        cm = CM.with_extremes(bad="#333740")
        im = a.pcolormesh(u, v, np.ma.masked_invalid(z), shading="nearest", cmap=cm, vmin=0, vmax=1)
        a.contour(
            u,
            v,
            z,
            levels=np.arange(0.1, 1, 0.1),
            colors=[K] * 4 + ["white"] * 5,
            linewidths=0.88,
            alpha=0.88,
        )
        _cbar(fig, a, im, "Probability of reaching right first")
        a.set(xlabel="Horizontal position", ylabel="Vertical position", aspect="equal")
        for sp in a.spines.values():
            sp.set_visible(False)
    elif i == 56:
        t, S, I, A = cols("time susceptible infected removed")
        a.stackplot(
            t,
            S,
            I,
            A,
            colors=["#87B8D5", "#D96741", "#74BAA9"],
            labels=["Susceptible", "Infected", "Removed"],
        )
        peak = np.argmax(I)
        a.axvline(t[peak], ls="--", color=K, lw=1.1)
        a.plot(t[peak], S[peak] + I[peak] / 2, "o", c=K, mec="white", ms=6)
        _note(a, rf"$I_{{\max}}={I[peak]:.1%}$".replace("%", r"\%"), 0.96, 0.19, "right")
        a.set(
            xlim=(t[0], t[-1]),
            ylim=(0, 1),
            ylabel="Population fraction",
            xlabel=r"Time, $t$ (recovery units)",
        )
        _legend(a, 3)
    elif i == 57:
        t, lo, q1, m, q3, hi, s = cols("step q10 q25 median q75 q90 survival")
        a.fill_between(t, lo, hi, color=B, alpha=0.15, label="10–90%")
        a.fill_between(t, q1, q3, color=B, alpha=0.30, label="25–75%")
        a.plot(t, m, c=B, label="Median")
        a.set(ylabel="Prevalence", ylim=(-0.008, None))
        _legend(a, 3)
        b.fill_between(t, 0, s, color=T, alpha=0.15)
        b.plot(t, s, c=T)
        b.set(
            xlim=(0, t.max()),
            ylim=(0, 1.09),
            ylabel="Survival",
            xlabel="Time step",
            yticks=[0, 0.5, 1],
        )
    elif i == 58:
        t, s = cols("duration size")
        vals = np.unique(t)
        vals = vals[np.unique(np.round(np.geomspace(1, len(vals), 10)).astype(int) - 1)]
        groups = [s[t == j] for j in vals]
        centers = vals
        widths = centers * min(0.23, np.min(np.diff(np.log(centers))) * 0.66)
        a.boxplot(
            groups,
            positions=centers,
            showfliers=False,
            patch_artist=True,
            widths=widths,
            manage_ticks=False,
            boxprops=dict(facecolor="#A4CCDC", edgecolor=B),
            medianprops=dict(color=K, lw=1.5),
            whiskerprops=dict(color=B),
            capprops=dict(color=B),
        )
        a.plot(centers, list(map(np.median, groups)), "-o", color=R, ms=4.3, lw=1.4)
        a.set_xscale("log")
        a.set_xticks(centers, [f"{v:g}" for v in vals])
        a.xaxis.set_minor_locator(mpl.ticker.NullLocator())
        a.set_xlim(0.77 * vals[0], 1.27 * vals[-1])
        a.set(yscale="log", xlabel="Duration (generations)", ylabel="Avalanche size")
    elif i == 59:
        t, x, y, z = cols("round low medium high")
        bottom = np.zeros_like(t)
        for row, color, label in zip(
            [x, y, z], [B, T, "#E79D45"], ["Low degree", "Medium degree", "High degree"]
        ):
            a.bar(t, row, bottom=bottom, width=0.78, fc=color, label=label)
            bottom += row
        _integer(a)
        a.set(xlabel="Activation round", ylabel="Newly active nodes")
        _legend(a, 3)
    elif i == 60:
        x, r, f, d = cols("removed random fixed adaptive")
        for y, c, ls, name in zip(
            [r, f, d], [B, T, R], ["-", "--", "-."], ["Random", "Initial degree", "Updated degree"]
        ):
            area = np.sum(np.diff(x) * (y[:-1] + y[1:]) / 2)
            a.plot(x, y, ls, c=c, label=f"{name}  ({area:.2f})", lw=1.9)
        a.set(
            xlim=(0, 1),
            ylim=(0, 1.04),
            xlabel="Fraction of nodes removed",
            ylabel="Largest component fraction",
        )
        a.legend(loc="upper right", title="Removal order  (AUC)", title_fontsize=10)
    elif i == 61:
        x, m, s = cols("mean_degree giant susceptibility")
        ic = x[np.argmax(s)]
        for ax in (a, b):
            ax.axvline(1, ls="--", lw=1.25, color=G)
            ax.axvline(ic, ls=":", lw=1.4, color=R)
        a.plot(x, m, c=B)
        a.set(ylabel="Giant fraction", ylim=(0, 1.02))
        _note(a, r"$\langle k\rangle_c=1$", 0.04, 0.93)
        b.fill_between(x, 0, s, color=R, alpha=0.12)
        b.plot(x, s, c=R)
        b.plot(ic, s.max(), "o", c=R, ms=5.5)
        b.set(
            xlabel=r"Mean degree, $\langle k\rangle$",
            ylabel=r"Finite-cluster $\chi$",
            ylim=(0, None),
            xlim=(0, x[-1]),
        )
    elif i == 62:
        L, p, se, nu = cols("L threshold se nu")
        x = L ** (-1 / nu[0])
        design = np.column_stack([np.ones_like(x), x])
        W = design / se[:, None]
        cov = np.linalg.inv(W.T @ W)
        beta = cov @ W.T @ (p / se)
        xx = np.linspace(0, max(x) * 1.03, 201)
        D = np.column_stack([np.ones_like(xx), xx])
        m = D @ beta
        band = 1.96 * np.sqrt(np.sum(D * (D @ cov), axis=1))
        a.fill_between(xx, m - band, m + band, color=B, alpha=0.16, label="95% confidence")
        a.plot(xx, m, c=B, label="Fit", lw=1.6)
        a.errorbar(
            x,
            p,
            yerr=se,
            fmt="o",
            color=B,
            capsize=3,
            mfc="white",
            ms=5.4,
            mew=1.3,
            label="Estimate ± SE",
        )
        a.plot(0, beta[0], "D", c=R, label=r"$L\to\infty$", ms=6)
        a.set(
            xlabel=rf"Inverse size, $L^{{-1/\nu}}$  ($\nu={nu[0]:.2f}$)",
            ylabel=r"Pseudocritical point, $p_c(L)$",
        )
        a.ticklabel_format(axis="y", useOffset=False)
        _legend(a, 4)
    elif i == 63:
        x, up, down = cols("field forward reverse")
        area = np.sum(np.diff(x) * (abs(up - down)[1:] + abs(up - down)[:-1]) / 2)
        a.fill_between(x, up, down, color="#A1B8C7", alpha=0.25)
        for y, c, label, d in zip([up, down], C, ["Increasing field", "Decreasing field"], [1, -1]):
            a.plot(x, y, c=c, lw=1.95, label=label)
            overlap = np.where(abs(up - down) > 0.002)[0]
            if len(overlap) > 5:
                k = overlap[len(overlap) // 2]
                j = k + d * max(2, len(overlap) // 7)
                a.annotate(
                    "",
                    (x[j], y[j]),
                    (x[k], y[k]),
                    arrowprops=dict(arrowstyle="-|>", color=c, mutation_scale=17, lw=1.9),
                )
        a.set(xlabel=r"External field, $h$", ylabel=r"Response, $m$")
        _note(a, rf"Area $= {area:.3f}$")
        _legend(a)
    elif i == 64:
        r, x, z = cols("r x z")
        a.scatter(r, x, s=0.76, c="#154E78", alpha=0.71, edgecolors="none")
        a.set(
            xlim=(r.min(), r.max()),
            ylim=(0, 1.02),
            xlabel=r"Map parameter, $r$",
            ylabel=r"Asymptotic state, $x$",
        )
        _note(a, f"$z={z[0]:g}$")
    elif i == 65:
        x, y = cols("state potential")
        turn = np.diff(np.sign(np.diff(y)))
        left, right = np.flatnonzero(turn > 0) + 1
        top = np.flatnonzero(turn < 0)[0] + 1
        a.fill_between(x, y, y[top], where=(y < y[top]), color=B, alpha=0.10)
        a.plot(x, y, c=B, lw=2.35)
        a.plot(x[[left, right]], y[[left, right]], "o", ms=6, mew=1.55, c=B, label="Stable")
        a.plot(x[top], y[top], "o", ms=6, mew=1.55, mfc="white", c=R, label="Unstable")
        a.hlines(y[top], x[left], x[top], color=G, lw=1, ls="--")
        a.annotate(
            "",
            (x[left], y[top]),
            (x[left], y[left]),
            arrowprops=dict(arrowstyle="<->", color=R, lw=1.4),
        )
        a.text(
            x[left],
            y[top] + 0.028,
            rf"$\Delta U={y[top]-y[left]:.3f}$",
            ha="center",
            va="bottom",
            color=R,
        )
        a.set(
            xlim=(x.min(), x.max()),
            ylim=(y.min() - 0.085, max(0.33, y[top] + 0.22)),
            xlabel=r"State, $x$",
            ylabel=r"Potential, $U(x)$",
        )
        _legend(a)
    elif i == 66:
        t, x = cols("time value")
        window = min(200, max(8, len(t) // 4))
        xs = np.lib.stride_tricks.sliding_window_view(x, window)
        u, v = xs[:, :-1], xs[:, 1:]
        u = u - u.mean(axis=1, keepdims=True)
        v = v - v.mean(axis=1, keepdims=True)
        corr = (u * v).sum(axis=1) / np.sqrt((u**2).sum(axis=1) * (v**2).sum(axis=1))
        a.plot(t, x, c="#496583", lw=0.7)
        b.plot(t[window - 1 :], xs.var(axis=1, ddof=1), c=V, lw=1.45)
        c.plot(t[window - 1 :], corr, c=T, lw=1.45)
        a.set_xlim(t.min(), t.max())
        for ax, label in zip((a, b, c), ["State", "Variance", "Lag-1 ACF"]):
            ax.set_ylabel(label)
            ax.yaxis.set_major_locator(MaxNLocator(3))
        c.set_xlabel("Time step")
        b.set_ylim(bottom=0)
    elif i == 67:
        t, j, phase = cols("time oscillator phase")
        for ax, k in zip(axs, np.unique(t)):
            ok = t == k
            z = np.exp(1j * phase[ok])
            mean = z.mean()
            pos = z * (1 + 0.095 * np.sin(2.4 * j[ok]))
            ax.add_patch(plt.Circle((0, 0), 1, fc="#F3F8FA", ec="#7891A5", lw=1))
            ax.axhline(0, ls=":", color="#B9CDD8", lw=0.85, xmin=0.08, xmax=0.92)
            ax.axvline(0, ls=":", color="#B9CDD8", lw=0.85, ymin=0.08, ymax=0.92)
            ax.scatter(pos.real, pos.imag, c=B, s=12, alpha=0.68, edgecolors="none")
            ax.annotate(
                "",
                (mean.real, mean.imag),
                (0, 0),
                arrowprops=dict(
                    arrowstyle="-|>", color=R, lw=2.25, mutation_scale=13, shrinkA=0, shrinkB=0
                ),
            )
            ax.plot(0, 0, "o", ms=3.4, c=R)
            ax.set(xlim=(-1.2, 1.2), ylim=(-1.2, 1.2), aspect="equal")
            ax.text(
                0.5,
                1.048,
                f"$t={k:g}$",
                transform=ax.transAxes,
                ha="center",
                va="bottom",
                fontsize=11.5,
            )
            ax.text(
                0.5,
                -0.052,
                f"$R={abs(mean):.2f}$",
                transform=ax.transAxes,
                ha="center",
                va="top",
                color=R,
                fontsize=11.5,
            )
            ax.axis("off")
    elif i == 68:
        w, y = cols("natural observed")
        a.plot([w.min(), w.max()], [w.min(), w.max()], "--", color=G, lw=1.4, label="Uncoupled")
        a.scatter(
            w, y, color=B, s=22, alpha=0.80, edgecolors="white", linewidths=0.28, label="Coupled"
        )
        a.set(
            xlabel=r"Natural frequency, $\omega_i$", ylabel=r"Mean rotation rate, $\bar{\Omega}_i$"
        )
        a.legend(loc="upper left")
    elif i == 69:
        unit, t = cols("unit time")
        groups = np.unique(unit)
        a.vlines(t, unit - 0.40, unit + 0.40, color="#194E74", lw=0.9)
        a.set(ylim=(unit.min() - 1, unit.max() + 1), ylabel="Unit index")
        bins = np.linspace(0, 1, 81)
        hits = np.histogram(t, bins)[0]
        b.bar(
            bins[:-1],
            hits / np.diff(bins) / len(groups),
            width=np.diff(bins) * 0.93,
            align="edge",
            color=T,
        )
        b.set(xlim=(0, 1), xlabel="Time (s)", ylabel="Rate (Hz)")
    elif i == 70:
        from scipy.spatial.distance import cdist

        t, x, y = cols("time x y")
        points = np.column_stack([x, y])
        D = cdist(points, points)
        np.fill_diagonal(D, np.nan)
        thresh = np.nanquantile(D, 0.08)
        grid = np.ma.masked_where(D > thresh, D)
        im = a.imshow(
            grid,
            extent=(t.min() - 0.5, t.max() + 0.5, t.min() - 0.5, t.max() + 0.5),
            origin="lower",
            interpolation="nearest",
            cmap=LinearSegmentedColormap.from_list("recur", ["#112E4C", "#17618A", "#599FAE"]),
            vmin=0,
            vmax=thresh,
        )
        _cbar(fig, a, im, "Distance within recurrence threshold")
        a.set(xlabel=r"Time, $t_i$", ylabel=r"Time, $t_j$")
        for sp in a.spines.values():
            sp.set_visible(True)
    else:
        raise ValueError(f"Unknown dynamics recipe T{i}")
    return fig
