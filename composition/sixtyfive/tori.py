"""Cyclic compatibility of two families of arbitrary optimal square responses."""

from collections import Counter
from fractions import Fraction
from itertools import product

import numpy as np

from ._write import emit

R = range(8)
I = (-1, 0, 1)
GROUP = list(product((1, -1), R))
SITE = {g: i for i, g in enumerate(GROUP)}
PAT = [g + h for g, h in product(GROUP, repeat=2)]
TAG = {g: i for i, g in enumerate(PAT)}


def inv(s, b):
    return s, -s * b % 8


def mul(s, v):
    a, b = GROUP[s]
    c, d = GROUP[v]
    return SITE[a * c, (b + a * d) % 8]


def local():
    box = {
        (x, y): sum(
            1 << (((x + i) % 8) * 8 + (y + j) % 8) for i, j in product(I, repeat=2)
        )
        for x, y in product(R, repeat=2)
    }
    rows = {
        s: [[(3 * t * i + a) % 8, 3 * i % 8, (3 * u * i + b) % 8] for i in I]
        for s in PAT
        for t, a, u, b in [s]
    }
    hits = {f: [] for f in PAT}
    for f, X in rows.items():
        for g, Y in rows.items():
            covered = 0
            for i, j in product(range(3), repeat=2):
                covered |= box[X[i][j], Y[j][i]]
            if covered.bit_count() == 64:
                hits[f].append(g)
    return hits


def key(f, x):
    a, b, c, d = f
    return a, (b + 3 * x * (a - 1)) % 8, c, (d + 3 * x * (c - 1)) % 8


def orbit(f):
    return {
        (a, s * b % 8, c, s * d % 8)
        for g in (f, f[2:] + f[:2])
        for k in range(4)
        for a, b, c, d in [key(g, k)]
        for s in (1, -1)
    }


def trace(hits):
    m = {s: np.zeros((16, 16), dtype=np.int64) for s in PAT}
    for f, edges in hits.items():
        for a, b, c, d in edges:
            m[f][SITE[inv(a, b)], SITE[c, d]] = 1
    out = {}
    for f in PAT:
        mat = np.eye(16, dtype=np.int64)
        for j in R:
            mat = mat @ m[key(f, j)]
        out[f] = int(mat.trace())
    return out


def relation(word, i):
    a, b = GROUP[word[i]]
    return tuple(
        r
        for j in [i - 1, (i + 1) % 8]
        for c, d in [GROUP[word[j]]]
        for r in [a * c, a * (d - b) % 8]
    )


def transitions(mask):
    edges = [[] for _ in range(16)]
    while mask:
        q = mask & -mask
        mask ^= q
        a, b, c, d = PAT[q.bit_length() - 1]
        edges[SITE[inv(a, b)]].append(SITE[c, d])
    return edges


def loops(masks):
    tables = [transitions(m) for m in masks]
    for start in range(16):
        if not tables[0][start]:
            continue
        back = [set() for _ in range(9)]
        back[8].add(start)
        for i in reversed(R):
            back[i] = {
                u
                for u, row in enumerate(tables[i])
                if any(h in back[i + 1] for h in row)
            }

        def dfs(h, s, word, back=back):
            i = len(word)
            if i == 8:
                if s == 0:
                    yield word
                return
            for v in tables[i][h]:
                if v in back[i + 1]:
                    yield from dfs(v, mul(s, v), word + (s,))

        yield from dfs(start, 0, ())


def cap(q):
    z = Counter(q)
    return max(
        8 * z[j] + sum(2 * z[k] for k in z if k // 8 != j // 8 and k % 2 == j % 2)
        for j in range(16)
    )


def run():
    hits = local()
    assert all(f in hits[g] for f in PAT for g in hits[f])
    tr = trace(hits)
    assert all(tr[s] == tr[f] for f in PAT for s in orbit(f))
    reps = [f for f in PAT[1:] if f == min(orbit(f))]
    allow = {
        (f, x): sum(1 << TAG[key(g, -x)] for g in hits[f])
        for f in PAT
        for x in range(4)
    }
    dist = Counter()
    lifted = Counter({64: Fraction(2 * 16**7 - 1)})
    examples = {}
    log = []
    rare = []
    for f in reps:
        threshold = tr[f]
        good = sum(1 << TAG[v] for v in PAT if tr[v] >= threshold)
        gs = [good & allow[key(f, i), 0] for i in R]
        ng = n = 0
        for g in loops(gs):
            if not any(g):
                continue
            ng += 1
            g0 = [relation(g, i) for i in R]
            fs = [1 << TAG[f]]
            for j in range(1, 8):
                allowed = good
                for i, t in enumerate(g0):
                    allowed &= allow[key(t, j), i % 4]
                    if allowed == 1:
                        break
                fs.append(allowed)
            h = cap(g)
            for p in loops(fs):
                level = max(h, cap(p))
                dist[level] += 1
                ties = sum(tr[relation(p, i)] == threshold for i in R) + sum(
                    tr[t] == threshold for t in g0
                )
                lifted[level] += Fraction(16 * len(orbit(f)), ties)
                n += 1
                examples.setdefault(level, [p, g])
                if level <= 40:
                    rare.append([level, p, g])
        log.append([f, threshold, ng, n])
    return {
        "local": sum(map(len, hits.values())),
        "rare": rare,
        "trace": sorted(Counter(tr.values()).items()),
        "cases": log,
        "peaks": sorted(dist.items()),
        "normalized": [
            [d, u.numerator, u.denominator] for d, u in sorted(lifted.items())
        ],
        "examples": sorted(examples.items()),
    }


if __name__ == "__main__":
    emit(run)
