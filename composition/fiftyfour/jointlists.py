"""Colored matchings with a prescribed first receipt and simultaneous fees."""

from collections import Counter
from math import comb, factorial, perm

import numpy as np

from ..fortyseven.common import get
from ._licenses import FIRST, OFFERS, N, classes, panel


def contract(C):
    # Sort for reuse, then compare the entire colored matrix with row
    # and column multiplicities. Refinement colors never justify a merge.
    y = FIRST[0]
    rows = Counter(tuple(r) for a, r in enumerate(C.tolist()) if a != y and any(r))
    raw = [tuple(C[y].tolist()), *rows]
    q = [1, *rows.values()]
    code = [
        (i == 0, q[i], tuple(r.count(k) for k in (3, 1, 2))) for i, r in enumerate(raw)
    ]
    for _ in range(3):
        labels = sorted(set(code))
        rank = [labels.index(c) for c in code]
        targets = [
            tuple(sorted((rank[i], e) for i, e in enumerate(v) if e))
            for v in zip(*raw, strict=True)
        ]
        code = [
            (
                rank[i],
                tuple(sorted((v, t) for v, t in zip(r, targets, strict=True) if v)),
            )
            for i, r in enumerate(raw)
        ]
    order = [
        0,
        *sorted(
            range(1, len(raw)), key=lambda i: (sum(bool(x) for x in raw[i]), code[i])
        ),
    ]
    kinds = Counter(t for t in zip(*(raw[i] for i in order), strict=True) if any(t))
    return tuple(q[i] for i in order), tuple(sorted(kinds.items()))


def matching(counts, cols):
    last = [max(j for j, k in enumerate(t) if k) for t, _ in cols]
    zero = (0,) * len(cols)
    M = {(0, 0, 0, 0, zero): 1}
    trace = []
    for i, r in enumerate(counts):
        step = [
            (j, k, int(t[i] == 1), int(t[i] == 2), int(t[i] == 3))
            for j, (t, k) in enumerate(cols)
            if t[i]
        ]
        for _ in range(r):
            new = M.copy()
            for (p, a, b, h, u), value in M.items():
                for j, sz, x, y, z in step:
                    v = sz - u[j]
                    if not v:
                        continue
                    k = (
                        p + int(i == 0),
                        a + x,
                        b + y,
                        h + z,
                        u[:j] + (u[j] + 1,) + u[j + 1 :],
                    )
                    new[k] = new.get(k, 0) + value * v
            M = new
        trace.append(len(M))
        if i in last:
            merged = Counter()
            for (p, a, b, h, u), value in M.items():
                k = (
                    p,
                    a,
                    b,
                    h,
                    tuple(n if d > i else 0 for n, d in zip(u, last, strict=True)),
                )
                merged[k] += value
            M = dict(merged)
    assert all(v[-1] == zero for v in M)
    return {k[:4]: value for k, value in M.items()}, trace


def placements(k, j, first):
    t = k - 2 * j + first
    return factorial(k - j) * comb(N - 1 - 2 * j + first, t) if t >= 0 else 0


def inverse(M):
    # Shift all three binomial moment variables by -1, once per panel.
    A = {}
    for (p, i, j, h), v in M.items():
        z = i + j + h
        rec = A.setdefault((z, p), Counter())
        for a in range(i + 1):
            t = v * comb(i, a)
            for b in range(j + 1):
                u = t * comb(j, b)
                for c in range(h + 1):
                    rec[a, b, c] += u * comb(h, c) * (-1) ** (z - a - b - c)
    return A


def counts(A, k):
    H = Counter()
    for (j, p), row in A.items():
        n = placements(k, j, p)
        if n:
            for t, v in row.items():
                H[t] += n * v
    assert min(H.values()) >= 0 and sum(H.values()) == perm(N - 1, k)
    return +H


def threshold(M, k, r):
    return sum(
        v
        * placements(k, a + b, p)
        * (-1) ** (a + b)
        * comb(a - 1, r - 1)
        * comb(b - 1, r - 1)
        for (p, a, b, h), v in M.items()
        if not h and min(a, b) >= r
    )


def record(R, offers, Z):
    M, trace = matching(*contract(Z))
    A = inverse(M)
    total = max(i + j + h for p, i, j, h in M)
    private = max(min(i, j) for p, i, j, h in M)
    rare = {}
    for k in range(N):
        H = counts(A, k)
        assert max(sum(t) for t in H) == max(
            (a + b + h for p, a, b, h in M if 2 * (a + b + h) - p <= k), default=0
        )
        G = Counter()
        for (i, j, h), v in H.items():
            G[min(i, j)] += v
        for r in range(1, private + 1):
            m = sum(n for t, n in G.items() if t >= r)
            assert m == threshold(M, k, r)
            if m and r not in rare:
                rare[r] = [k, m]
        if k == 1:
            assert H == Counter(
                (int(j == 1), int(j == 2), int(j == 3))
                for y, j in enumerate(Z[FIRST[0]])
                if y != FIRST[0]
            )
    assert len(rare) == private
    selected = OFFERS[R.mode]["parallel"] in offers or OFFERS[R.mode]["apart"] in offers
    return {
        "offers": offers,
        "peak": max(trace),
        "total": total,
        "private": private,
        "first": [rare[r] for r in range(1, private + 1)],
        "moments": [[*k, v] for k, v in sorted(M.items())] if selected else None,
    }


def run(times, inputs):
    S = get("secondreturns", inputs)
    out = []
    for i in range(2):
        R = panel(i)
        offers = {tuple(q[:2]) for q in S[i]["parallel"]} | {OFFERS[i]["apart"]}
        groups = {}
        for t in sorted(offers):
            Z = classes(R, t)
            assert Z.max() <= 3 and not Z[:, -1].any()
            U = Z[:, :N]
            assert not np.any(U.any(1) & U.any(0))
            groups.setdefault(contract(U), []).append(t)
        out.append([record(R, g, classes(R, g[0])[:, :N]) for g in groups.values()])
    return out
