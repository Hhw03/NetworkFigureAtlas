"""Rebuild the two data figures on the front page, using the bundled Atlas.

python examples/showcase.py --out outputs/showcase --strict-fonts
"""
import argparse
import csv
from pathlib import Path
import sys

import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
from scipy.optimize import brentq

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent / 'skills/network-figure-atlas/scripts'))
import basics
from calibrate import select
from framework import resolve_fonts
from paper import finish

BLUE, RED, GREEN = '#146BB0', '#CB422E', '#008474'
WIDTH = 180 / 25.4


def heading(fig, pos, tag, text, scale):
    x, y = pos
    fig.text(x, y, tag, fontsize=scale['heading_pt'] + 2.7, weight='bold', va='baseline')
    fig.text(x + .029, y, text, fontsize=scale['heading_pt'] + 1.0, va='baseline')


def fit_network(ax, edge, groups):
    """Rotate the spring layout to the long axis, then clear nodes from edges.

    Distances are in approximate printer points. No group labels enter the
    objective. Displacements are penalized to keep the spring layout legible.
    """
    from scipy.optimize import minimize

    xy = np.asarray(np.vstack([layer.get_offsets() for layer in groups]), dtype=float)
    lookup = {tuple(point): i for i, point in enumerate(xy)}
    u, v = np.array([[lookup[tuple(p)] for p in seg] for seg in edge.get_segments()]).T
    origin = xy - xy.mean(axis=0)
    _, basis = np.linalg.eigh(origin.T @ origin)
    pos = origin @ basis[:, ::-1]
    # Orient the lowest numbered vertex of the example to the left.
    if pos[0, 0] > 0:
        pos[:, 0] *= -1
    pos = (pos - pos.min(axis=0)) / np.maximum(np.ptp(pos, axis=0), 1e-8) * [244, 125]
    i, j = np.triu_indices(len(xy), 1)
    node, seg = np.where((np.arange(len(xy))[:, None] != u) &
                         (np.arange(len(xy))[:, None] != v))
    left, right = u[seg], v[seg]

    def objective(flat):
        p = flat.reshape(-1, 2)
        grad = p - pos
        cost = .5 * np.sum(grad ** 2)
        for points, starts, ends, spacing, weight in [
                (i, j, None, 16., 6.), (node, left, right, 5.4, 12.)]:
            delta = p[points] - p[starts]
            if ends is not None:
                vec = p[ends] - p[starts]
                t = (np.sum(delta * vec, axis=1) / np.maximum(
                    np.sum(vec * vec, axis=1), 1e-9)).clip(0, 1)[:, None]
                delta -= t * vec
            dist = np.sqrt(np.sum(delta ** 2, axis=1) + 1e-10)
            slack = np.minimum(0., dist - spacing)
            cost += .5 * weight * np.sum(slack ** 2)
            g = (weight * slack / dist)[:, None] * delta
            np.add.at(grad, points, g)
            np.add.at(grad, starts, -g if ends is None else (t - 1) * g)
            if ends is not None:
                np.add.at(grad, ends, -t * g)
        return cost, grad.ravel()

    result = minimize(objective, pos.ravel(), jac=True, method='L-BFGS-B')
    if not result.success:
        raise RuntimeError(result.message)
    p = result.x.reshape(-1, 2)
    edge.set_segments(np.stack([p[u], p[v]], axis=1))
    offset = 0
    for layer in groups:
        count = len(layer.get_offsets())
        layer.set_offsets(p[offset:offset+count])
        offset += count
    ax.set_xlim(p[:, 0].min() - 6, p[:, 0].max() + 6)
    ax.set_ylim(p[:, 1].min() - 6, p[:, 1].max() + 6)
    print('Minimum node separation (pt)', np.linalg.norm(p[i] - p[j], axis=1).min())



def community(path):
    # T01 builds the force layout from edges alone and orders the matrix
    # by recorded group, decreasing degree, then vertex ID.
    with path.open(encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r['u'], r['v'] = int(r['u']), int(r['v'])
    if sorted({r[k] for r in rows for k in ('group_u', 'group_v')}) != ['A', 'B']:
        raise ValueError('This two-colour example expects groups A and B.')
    keys = {tuple(sorted((r['u'], r['v']))) for r in rows}
    if len(keys) != len(rows) or any(u == v for u, v in keys):
        raise ValueError('Use one row per undirected edge, without self loops.')

    dims = select('Nature Communications')['values']
    fig = basics.draw('T01', rows)
    fig.set_layout_engine('none')
    fig.set_size_inches(WIDTH, 2.84)
    network, matrix = fig.axes
    for ax in fig.axes:
        for t in list(ax.texts):
            t.remove()
    network.set_position([.012, .139, .542, .726])
    matrix.set_position([.605, .130, .372, .735])
    edge, group_a, group_b = network.collections
    edge.set_alpha(1)
    edge.set_color('black')
    edge.set_linewidth(dims['edge_pt'] * .67)
    for layer, colour in zip((group_a, group_b), (BLUE, RED)):
        layer.set_facecolor(colour)
        layer.set_linewidth(.48)
        layer.set_sizes([dims['plain_pt'] ** 2])
    fit_network(network, edge, (group_a, group_b))
    handles = [Line2D([], [], marker='o', lw=0, ms=5.6, color=color,
                      label='Group ' + group) for group, color in zip(('A', 'B'), (BLUE, RED))]
    fig.legend(handles=handles, frameon=False, loc='center', bbox_to_anchor=(.277, .063),
               ncols=2, handletextpad=.18, columnspacing=1.2, fontsize=dims['heading_pt'])

    marker = matrix.collections[0]
    x, y = marker.get_offsets().T
    groups = (x > matrix.lines[1].get_xdata()[0]).astype(int)
    rows_id = (y > matrix.lines[1].get_xdata()[0]).astype(int)
    marker.set_facecolor(['black' if i != j else (BLUE, RED)[i] for i, j in zip(rows_id, groups)])
    n = int(np.diff(matrix.get_xlim())[0])
    marker.set_sizes([(.89 * fig.get_figheight() * .735 * 72 / n) ** 2])
    for line in matrix.lines:
        line.set_color('black')
        line.set_linewidth(dims['axis_pt'])
    for ticks in (matrix.get_xticklabels(), matrix.get_yticklabels()):
        for t, colour in zip(ticks, (BLUE, RED)):
            t.set_fontsize(dims['heading_pt'])
            t.set_color(colour)
    matrix.tick_params(pad=3.3)
    heading(fig, (.016, .924), 'a', 'Friendship network', dims)
    heading(fig, (.565, .924), 'b', 'Adjacency matrix', dims)
    return finish(fig, 'default', dims)


def limit(c):
    """Positive solution of S = 1 - exp(-c S) above the threshold."""
    if c <= 1:
        return 0
    return brentq(lambda s: -np.expm1(-c * s) - s, 1e-12, 1.0)


def percolation(path):
    data = np.genfromtxt(path, delimiter=',', names=True)
    dims = select('PRL')['values']
    fig, (a, b) = plt.subplots(1, 2, figsize=(WIDTH, 2.72))
    fig.subplots_adjust(left=.093, right=.977, wspace=.30, top=.855, bottom=.191)
    sizes = np.unique(data['n'])
    if len(sizes) != 3:
        raise ValueError('Expected three simulated sizes.')
    for ax, tag, offset, title, y in [
            (a, 'a', .012, 'Largest component', 1),
            (b, 'b', .512, 'Second-largest component', 2)]:
        heading(fig, (offset, .930), tag, title, dims)
        ax.axvline(1, color='black', lw=dims['axis_pt'] * 1.25, dashes=(3.5, 3.5))
        for n, color, mark in zip(sizes, (BLUE, GREEN, RED), ('o', '^', 's')):
            group = data[data['n'] == n]
            ax.errorbar(group['c'], group[f's{y}'], yerr=group[f'se{y}'],
                        label=rf'$N = {int(n)}$', color=color, marker=mark,
                        ms=3.35, mfc='white', mew=.75, elinewidth=.75, capsize=0,
                        lw=0 if y == 1 else dims['curve_pt'], zorder=4)
        ax.set_xlabel(r'Expected degree, $c$', labelpad=1.6)
        ax.set_ylabel(r'Node fraction, $S_{%d}$' % y, labelpad=2)
        ax.set_xticks(np.arange(0, 2.41, .4))
        ax.set_xlim(-.04, 2.44)
        ax.tick_params(labelsize=dims['tick_pt'] + .6, length=2.8)
        if y == 1:
            c = np.linspace(0, 2.4, 601)
            ax.plot(c, [limit(v) for v in c], color='black', lw=1.05, label=r'$N \to \infty$')
            ax.set_ylim(-.02, 1)
            ax.set_yticks(np.arange(0, 1.01, .2))
            lines, names = ax.get_legend_handles_labels()
            order = [1, 2, 3, 0]
            ax.legend([lines[i] for i in order], [names[i] for i in order], loc='upper left',
                      frameon=False, fontsize=8.15, handlelength=1.8, labelspacing=.24,
                      borderaxespad=.54, handletextpad=.55)
        else:
            ax.set_ylim(-.002, .106)
            ax.set_yticks(np.arange(0, .101, .02))
    return finish(fig, 'physics', dims)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--edges', type=Path, default=BASE / 'community/karate.csv')
    parser.add_argument('--simulation', type=Path, default=BASE / 'percolation/components.csv')
    parser.add_argument('--strict-fonts', action='store_true')
    args = parser.parse_args()
    fonts = resolve_fonts(args.strict_fonts)
    print(fonts)
    mpl.rcParams.update({'font.family': fonts['label'], 'font.size': 8.6,
                         'mathtext.fontset': 'stix', 'pdf.fonttype': 42,
                         'svg.fonttype': 'none', 'svg.hashsalt': 'atlas',
                         'savefig.facecolor': 'white'})
    for name, make, src in [('community', community, args.edges),
                             ('percolation', percolation, args.simulation)]:
        fig = make(src)
        folder = args.out / name
        folder.mkdir(exist_ok=True, parents=True)
        fig.savefig(folder / 'figure.png', dpi=244)
        fig.savefig(folder / 'figure.svg', metadata={'Date': None})
        fig.savefig(folder / 'figure.pdf', metadata={'CreationDate': None})
        plt.close(fig)


if __name__ == '__main__':
    main()
