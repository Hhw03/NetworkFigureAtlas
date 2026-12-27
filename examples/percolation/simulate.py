"""Sample coupled G(n, p) trajectories and write component fractions.

Use --out to choose a new location. Only simulate.py requires RNG calls.
"""
import argparse
import csv
from pathlib import Path

import numpy as np

SEED = 31827
SIZES = (128, 512, 2048)
TRIALS = 256
C = np.array([i / 20 for i in range(49) if i % 2 == 0 or 14 < i < 28])


def trajectory(n, grid, rng):
    # First sample the graph at the largest p. Binomial edge count plus a
    # uniform subset of pairs gives the Bernoulli law on unordered pairs.
    assert 0 <= grid[0] <= grid[-1] <= n - 1 and np.all(np.diff(grid) > 0)
    total = n * (n - 1) // 2
    m = rng.binomial(total, grid[-1] / (n - 1))
    pairs = rng.choice(total, size=m, replace=False, shuffle=True)
    # Random activation times, conditional on each edge being present at p_max.
    # The pairs already form a random permutation, independent of these times.
    stops = np.searchsorted(np.sort(rng.uniform(0, grid[-1], size=m)), grid)
    hi = ((1 + np.sqrt(8 * pairs + 1)) / 2).astype(int)
    lo = pairs - hi * (hi - 1) // 2
    assert np.all((lo >= 0) & (lo < hi) & (hi < n))
    events = iter(zip(lo.tolist(), hi.tolist()))
    parent = list(range(n))
    size = np.ones(n + 1, dtype=np.int64)  # trailing 0 for a connected graph
    size[-1] = 0

    def root(v):
        while parent[v] != v:
            parent[v] = parent[parent[v]]
            v = parent[v]
        return v

    results = []
    seen = 0
    for stop in stops:
        for _ in range(seen, stop):
            u, v = map(root, next(events))
            if u != v:
                if size[u] < size[v]:
                    u, v = v, u
                parent[v] = u
                size[u] += size[v]
                size[v] = 0
        seen = stop
        second, first = np.partition(size, -2)[-2:]
        results.append((first / n, second / n))
    return results


def simulate(out):
    rng = np.random.default_rng(SEED)
    with out.open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['n', 'c', 'trials', 's1', 's2', 'se1', 'se2'])
        for n in SIZES:
            y = np.array([trajectory(n, C, rng) for _ in range(TRIALS)])
            assert np.all(y[:, :, 0] >= y[:, :, 1])
            assert np.all(np.diff(y[:, :, 0], axis=1) >= 0)
            means = y.mean(axis=0)
            se = y.std(axis=0, ddof=1) / np.sqrt(TRIALS)
            for c, (a, b), (sa, sb) in zip(C, means, se):
                writer.writerow([n, c, TRIALS, a, b, sa, sb])
            print(f'n={n}, peak of mean S2 at c={C[means[:, 1].argmax()]}', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    simulate(parser.parse_args().out)
