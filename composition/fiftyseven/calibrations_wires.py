"""Availability before a budget, and online certification of prefix tests."""

from collections import Counter
from functools import cache
from math import gcd
from pathlib import Path

import numpy as np

from ..fiftysix.roundlimit import batch, patterns
from .nestedwire import cases, groups
from .wirecycle import minor, reduced, rows


def removable(G, M, U):
    maps = [{m: (m, p) for m, p, *_ in group} for group in G]
    menus = [sorted(u) for u in maps]
    panels = [
        tuple(sum(1 << j for j, z in enumerate(menu) if z >> k & 1) for menu in menus)
        for k in range(39)
    ]
    roots = tuple((1 << len(z)) - 1 for z in menus)
    candidates = [
        i
        for i, V in enumerate(panels)
        if all(0 < u < v for u, v in zip(V, roots, strict=True))
    ]
    counts = Counter()
    best = []

    def visit(P, j, pool):
        counts[len(P)] += 1
        if len(P) > len(best):
            best[:] = P
        for t in range(j, len(candidates)):
            i = candidates[t]
            nxt = [
                tuple(x & y for x, y in zip(group, panels[i], strict=True))
                for group in pool
            ]
            nxt.append(tuple(x & ~y for x, y in zip(pool[0], panels[i], strict=True)))
            if all(all(h) for h in nxt):
                visit(P + [i], t + 1, nxt)

    visit([], 0, [roots])
    witness = []
    for i in [None] + best:
        choices = []
        for menu in maps:
            m, p = next(
                (m, p)
                for m, p in menu.values()
                if all((bool(m >> j & 1) == (i != j)) for j in best)
            )
            A = M[rows(p)]
            d, I = minor(A.tolist())
            assert d == 1 and (A @ I == np.eye(14, dtype=int)).all()
            F = M[rows(m ^ p)] @ I
            assert all(gcd(*column) == 1 for column in F.T.tolist())
            choices.append([m, p])
        witness.append([None if i is None else U[i], choices])
    return {
        "possible": len(candidates),
        "counts": list(counts.values()),
        "addresses": [U[i] for i in best],
        "completions": witness,
    }


def action(m, s, d, L, t):
    if s < L or m < 3:
        return 1, False
    if d > s - 4:
        return min(m, t), True
    return (2 if s == L else 3), False


def certify(m, L, observe):
    w = ""
    d = s = 0
    t = 1
    while len(w) < m:
        k, chain = action(m - len(w), s, d, L, t)
        panel = batch(w, k, chain)
        answers = observe(panel)
        t = 1
        if chain:
            if -1 in answers or sum(answers) > 1:
                return None
            if not any(answers):
                b = "0" * k
                t = 2 * k
            else:
                b = "0" * answers.index(1) + "1"
        else:
            b = next((v for v in patterns(k) if patterns(k)[v] == answers), None)
            if b is None:
                return None
        w += b
        s += 2 * len(b) - len(panel)
        d = len(w) - max(0, w.rfind("1"))
        assert d <= s
    panel = tuple(w[:j] + "1" for j in range(m - d, m))
    return w if observe(panel) == tuple(map(int, w[-d:])) else None


def replay(w, L):
    n = len(w)
    record = Counter()
    for pos in range(-1, 2 * n):
        for invalid in range(1 + (pos >= 0)):
            read = []

            def observe(panel, invalid=invalid, pos=pos, read=read):
                ans = []
                for v in panel:
                    a = int(w.startswith(v))
                    ans.append((-1 if invalid else 1 - a) if len(read) == pos else a)
                    read.append(v)
                return tuple(ans)

            out = certify(n, L, observe)
            assert len(read) <= 2 * n
            if pos < len(read):
                assert out == w or (out is None and pos >= 0)
                record[pos < 0, invalid, out is None] += 1
    return record


def bound(m, L):
    @cache
    def worst(r, s, d, t):
        assert d <= s
        if r == 0:
            return 1, d
        k, chain = action(r, s, d, L, t)
        q = k if chain else 2**k - 1
        options = [worst(r - k, s + 2 * k - q, d + k, 2 * k if chain else 1)]
        for j in range(1, k + 1):
            if chain:
                options.append(worst(r - j, s + 2 * j - q, 1, 1))
            else:
                options.append(worst(r - k, s + 2 * k - q, j, 1))
        return 1 + max(x for x, y in options), q + max(y for x, y in options)

    out = list(worst(m, 0, 0, 1))
    worst.cache_clear()
    assert out[1] == 2 * m
    return [m, L, *out]


REQUIRES = ("wirecycle", "wirebills")


def run(times=None, inputs=None):
    U, V = groups(inputs or Path("artifacts/campaign57"))
    _, W, M = reduced()
    assert U == W
    common = {n: removable(G, M, U) for n, G in cases(V)}
    hist = Counter()
    for i in range(256):
        hist += replay(format(i, "08b"), 4)
    for i in range(26):
        hist += replay("0" * i + "1" * (25 - i), 6)
    return {
        "common": common,
        "envelopes": [bound(n, l) for n, l in [(8, 4), (25, 6), (48, 11), (96, 18)]],
        "replays": [[*k, v] for k, v in sorted(hist.items())],
    }
