"""Optimal binary prefix code for the public stop/query address, then one answer."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, permutations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory


@cache
def trees(n):
    if n == 1:
        return {(0,)}
    return {
        tuple(sorted(i + 1 for i in l + r))
        for k in range(1, n)
        for l in trees(k)
        for r in trees(n - k)
    }


def count(t):
    classes = defaultdict(Counter)
    for m in range(64):
        if m.bit_count() != 3:
            continue
        for a, b in combinations(range(len(t)), 2):
            v = tuple(m >> k & 1 for j, k in enumerate(t) if j not in (a, b))
            classes[v][m] += 1
    assert max(map(len, classes.values())) <= 2
    freq = Counter()
    for c in classes.values():
        u, v = min(c), max(c)
        freq[u ^ v] += sum(c.values())
    assert sum(freq.values()) == 1100
    return freq


def evaluate(freq):
    best = 10**9
    selected = None
    for order in permutations(range(6)):
        weights = [0] * 7
        weights[0] = freq[0]
        for x, w in freq.items():
            if x:
                k = next(j for j in order if x >> j & 1)
                weights[k + 1] += w
        costs = [(v, i) for i, v in enumerate(weights) if v]
        costs.sort(reverse=True)
        for lengths in trees(len(costs)):
            cost = 1100 - weights[0] + sum(w * t for (w, _), t in zip(costs, lengths))
            item = [cost, order, weights, [(i, t) for (_, i), t in zip(costs, lengths)]]
            if cost < best or cost == best and item < selected:
                best = cost
                selected = item
    return selected


def run(times, inputs):
    with TemporaryDirectory() as d:
        path = Path(d) / "fibre"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).with_name("fibre.cpp"),
                "-o",
                path,
            ]
        )
        *seq, n = check_output([path], text=True).splitlines()
    out = []
    for w in seq:
        f = count(list(map(int, w)))
        ans = evaluate(f)
        out.append([ans[0], w, sorted(f.items()), ans[1:]])
    return {
        "test": int(n),
        "legal": len(seq),
        "histogram": sorted(Counter(x[0] for x in out).items()),
        "best": min(out),
        "quiet": max(x[2][0][1] for x in out),
    }
