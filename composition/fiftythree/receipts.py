"""Worst and mean lengths with public receipt classes."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from .common import old


def schedules():
    with TemporaryDirectory() as d:
        path = Path(d) / "receipt"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).parents[1] / "fiftytwo" / "fibre.cpp",
                "-o",
                path,
            ]
        )
        *seq, n = check_output([path], text=True).splitlines()
    assert len(seq) == 112 and int(n) == 601492
    return seq


def frequencies(seq):
    # Each ambiguity is keyed by XOR of its two messages, with zero for stop.
    roots = defaultdict(set)
    counts = defaultdict(Counter)
    for m in range(64):
        if m.bit_count() != 3:
            continue
        row = [(m >> int(j)) & 1 for j in seq]
        for a, b in combinations(range(11), 2):
            v = sum(
                x << (j - (j > a) - (j > b))
                for j, x in enumerate(row)
                if j not in (a, b)
            )
            roots[v].add(m)
            counts[v]["uniform"] += 1
            counts[v]["burst"] += 1 + 9 * (b == a + 1)
            counts[v]["early"] += (11 - a) * (11 - b)
    assert max(map(len, roots.values())) == 2
    return [(v, max(G) ^ min(G), counts[v]) for v, G in roots.items()]


@cache
def forest(n, b):
    if n <= b:
        return ((0,) * n,)
    return tuple(
        sorted(
            {
                tuple(sorted(v[:j] + v[j + 1 :] + (a + 1, a + 1)))
                for v in forest(n - 1, b)
                for j, a in enumerate(v)
            }
        )
    )


@cache
def menus(support):
    if not support:
        return ((),)
    target = 0
    for m in support:
        target |= m
    return tuple(
        (i, *q)
        for i in range(6)
        if target >> i & 1
        for q in menus(tuple(m for m in support if not m >> i & 1))
    )


def prices(freq, b):
    """For each worst-length limit return best summed weighted price and code."""
    actions = {}

    def submit(w, L):
        z = tuple(sorted(L))
        item = (w, z)
        if item < actions.get(worst := max(x + int(a >= 0) for a, x in z), (10**12,)):
            actions[worst] = item

    support = tuple(sorted(m for m in freq if m))
    for q in menus(support):
        weights = Counter()
        for m in support:
            i = next(i for i in q if m >> i & 1)
            weights[i] += freq[m]
        quiet = freq[0]
        for use in (True, False) if quiet and q else (True,):
            h = weights.copy()
            if not use:
                h[q[0]] += quiet
            u = sorted(h, key=lambda k: (-h[k], k))
            stop = int(quiet > 0 and use)
            for depths in forest(len(u) + stop, b):
                for sd in sorted(set(depths)) if stop else [-1]:
                    D = list(depths)
                    L = []
                    cost = sum(h.values())
                    if stop:
                        D.remove(sd)
                        L.append((-1, sd))
                        cost += sd * quiet
                    for a, l in zip(u, D, strict=True):
                        L.append((a, l))
                        cost += l * h[a]
                    submit(cost, L)
    return {
        i: min((z for w, z in actions.items() if w <= i), default=None)
        for i in range(8)
    }


def verify(rows, lens, b, law, group):
    # Canonical forest under b public roots. Only the assigned root is free.
    words = []
    for L in lens.values():
        start = 0
        for a, l in sorted(L, key=lambda p: (p[1], p[0])):
            size = 1 << (7 - l)
            assert start % size == 0 and start + size <= b * 128
            words.append((a, l, start // 128, start % 128 // size))
            start += size
    cost = peak = 0
    for v, m, w in rows:
        L = lens[group(v, m)]
        bill = min(l + (a >= 0) for a, l in L if not m or (a >= 0 and m >> a & 1))
        cost += bill * w[law]
        peak = max(peak, bill)
    return cost, peak


FAMILY = {
    "global": (1, lambda v, m: 0),
    "bit": (2, lambda v, m: 0),
    "trit": (3, lambda v, m: 0),
    "four": (4, lambda v, m: 0),
    "seven": (7, lambda v, m: 0),
    "ambiguous": (1, lambda v, m: int(bool(m))),
    "parity": (1, lambda v, m: v.bit_count() % 2),
    "mass": (1, lambda v, m: v.bit_count()),
}


def run(times, inputs):
    result = {}
    seqs = schedules()
    tape = {seq: frequencies(seq) for seq in seqs}
    for law in ("uniform", "burst", "early"):
        best = {}
        mass = 0
        for seq, rows in tape.items():
            n = sum(w[law] for v, m, w in rows)
            assert not mass or mass == n
            mass = n
            for name, (b, group) in FAMILY.items():
                F = defaultdict(Counter)
                for v, m, w in rows:
                    F[group(v, m)][m] += w[law]
                P = {g: prices(f, b) for g, f in F.items()}
                A = best.setdefault(name, {})
                for k in range(8):
                    if any(p[k] is None for p in P.values()):
                        continue
                    cost = sum(p[k][0] for p in P.values())
                    L = {g: p[k][1] for g, p in P.items()}
                    if k not in A or (cost, seq) < tuple(A[k][:2]):
                        actual, peak = verify(rows, L, b, law, group)
                        assert peak <= k and actual == cost
                        A[k] = [cost, seq, sorted(L.items())]
        out = {
            name: [
                [k, *a]
                for k, a in sorted(A.items())
                if k - 1 not in A or A[k - 1][0] > a[0]
            ]
            for name, A in best.items()
        }
        result[law] = [mass, out]
    assert result["uniform"][1]["global"][-1][1] == old("digits")["best"][0], result[
        "uniform"
    ][1]["global"]
    return result
