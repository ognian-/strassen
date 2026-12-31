"""Partial designation menus at two actual changes."""

import argparse
import json
from collections import Counter
from functools import cache
from itertools import permutations
from pathlib import Path

from ..fiftynine.addressjets import _regret, budgets, old


def bits(mask):
    while mask:
        b = mask & -mask
        yield b.bit_length() - 1
        mask -= b


def project(p, sets):
    def local(z):
        return sum(((z >> q) & 1) << i for i, q in enumerate(p))

    G = []
    for group in sets:
        price = [0] * (1 << len(p))
        for m, a, *_ in group:
            price[local(m)] |= 1 << local(m & a)
        G.append(price)
    return [
        (v, tuple(g[v] for g in G))
        for v in range(1 << len(p))
        if v.bit_count() >= len(p) - 2
    ]


@cache
def pre(n, a, named, cap, t):
    ok = 0
    for b in range(1 << n):
        seen = 0
        for y in bits(t):
            change = (b & a) ^ y
            if change.bit_count() <= cap:
                seen |= change | (1 << n)
        if seen and not named & ~seen:
            ok |= 1 << b
    return ok


@cache
def dates(n, a, named, cap, G):
    full = (1 << (1 << n)) - 1
    prices = []
    while True:
        valid = [pre(n, a, named, cap, X) for X in G]
        guarantee = full
        for V in valid:
            guarantee &= V
        prices.append(guarantee)
        if not guarantee:
            break
        # A reply for market h must still admit all different next markets.
        new = []
        for h, X in enumerate(G):
            for j, Y in enumerate(valid):
                if h != j:
                    X &= Y
            new.append(X)
        new = tuple(new)
        if new == G:
            break
        G = new
    return prices[0], prices[min(1, len(prices) - 1)], prices[-1]


def prefixes(entries, n, G):
    hist = Counter()
    records = []
    full = (1 << (1 << n)) - 1
    S = range(1 << n)
    for p, c, b, f in entries:
        groups = project(p, G)
        assert all(all(X) for _, X in groups)
        saved = []
        for L in range(1, n + 1):
            bytime = [[full] * len(S) for _ in range(3)]
            for m in S:
                for a, g in groups:
                    root = dates(n, a, a & m, L, g)
                    for H, V in enumerate(root):
                        bytime[H][m] &= V
            for H, V in enumerate(bytime):
                sizes = []
                hidden = []
                for k in range(n + 1):
                    masks = [V[m] for m in S if m.bit_count() == k]
                    sizes.append(sum(bool(x) for x in masks))
                    u = full
                    for y in masks:
                        u &= y
                    hidden.append(u)
                public = max((k for k, q in enumerate(sizes) if q), default=-1)
                blind = max((k for k, q in enumerate(hidden) if q), default=-1)
                hist[L, H, public, blind] += 1
            if L >= c:
                assert bytime[0][0]
            assert bool(bytime[0][-1]) == (L >= b[0])
            saved.append(bytime)
        records.append([p, c, b[0], f[0], saved])
    return {
        "prices": records,
        "summary": [[*row, k] for row, k in sorted(hist.items())],
    }


NA = -1


def prune(vals):
    # A missing slope is absent even for a very high fee.
    S = {tuple(max(f[j:]) for j in range(3)) for f in vals}
    return tuple(
        sorted(
            f
            for f in S
            if not any(
                g != f and all(a <= b for a, b in zip(g, f, strict=True)) for g in S
            )
        )
    )


def combine(X, Y):
    return prune(tuple(map(max, x, y)) for x in X for y in Y)


def signal(T, x, y, d, e, M):
    @cache
    def changes(i, n):
        return tuple(sum((T[i][r] != v[r]) << r for r in range(n)) for v in T)

    def moves(i, n, l):
        return [
            (j, w.bit_count())
            for j, w in enumerate(changes(i, n))
            if (w.bit_count() <= 1 if l is None else w == 1 << l)
        ]

    def names(n):
        S = list(bits(M & ((1 << n) - 1)))
        return S or [None]

    @cache
    def last(i, rev):
        menu = ((NA, NA, NA),)
        for l in names(e):
            quotes = []
            for j, w in moves(i, e, l):
                h = [NA] * 3
                h[w] = (x if rev else y)[j]
                quotes.append(h)
            menu = combine(menu, quotes)
        return menu

    slots = []
    for i, c in enumerate(x):
        menu = combine([(c, NA, NA)], last(i, False))
        for l in names(d):
            opts = []
            for j, a in moves(i, d, l):
                for v in last(j, True):
                    # Restore actual slopes before charging the first change.
                    assert v[2] == NA
                    h = [max(y[j], v[0]), v[1], NA]
                    if a:
                        h = [NA, h[0], h[1]]
                    opts.append(h)
            menu = combine(menu, opts)
        slots.extend(menu)
    last.cache_clear()
    changes.cache_clear()
    return prune(slots)


def catalogue():
    cases = old(56, "sharednodes")
    oldmenu = old(58, "calibrations_decisions")
    out = Counter()
    witness = {}
    profiles = Counter()
    for r, w in enumerate(cases["walks"][:26]):
        T = [t[3] for t in w["traces"]]
        for c in oldmenu["charges"]:
            for a in range(2):
                U = [_regret(B[a], c, w["sets"], len(T)) for B in cases["groups"][1:3]]
                for d, e in ((1, 3), (2, 4), (3, 4)):
                    for rev, (x, y) in enumerate((U, U[::-1])):
                        good = []
                        for M in range(1 << e):
                            menu = signal(T, x, y, d, e, M)
                            if menu:
                                good.append(M)
                            key = d, e, M, menu
                            out[key] += 1
                            witness.setdefault(key, [r, c, a, rev])
                        profiles[d, e, tuple(good)] += 1
    return {
        "laws": [[*k, u, witness[k]] for k, u in sorted(out.items())],
        "viable": [[*k, u] for k, u in sorted(profiles.items())],
    }


def retention():
    A = old(58, "calibrations_decoder")["survey"]["overlap"]
    V = sorted(
        ((sum(A[i][y] for i, y in enumerate(p)), p) for p in permutations(range(7))),
        reverse=True,
    )
    full = (1 << len(V)) - 1
    allowed = [[full for _ in range(7)] for _ in range(7)]
    for j, (_, p) in enumerate(V):
        for i, k in enumerate(p):
            allowed[i][k] ^= 1 << j
    best = [None] * 8
    fixed = []
    for a, p in V:
        if best[-1] and a < best[-1][0]:
            break
        pool = [full]
        for i, x in enumerate(p):
            pool += [q & allowed[i][x] for q in pool]
        scores = [V[(q & -q).bit_length() - 1] for q in pool]
        if not fixed:
            fixed = [[k, v, p0] for k, (v, p0) in enumerate(scores)]
        for k in range(8):
            b, r, T = min(
                (s, t, i) for i, (s, t) in enumerate(scores) if i.bit_count() == k
            )
            row = (min(a, b), a, b, p, T, r)
            if not best[k] or best[k] < row:
                best[k] = row
    assert fixed[0][1] == 390 and fixed[-1][1] == 36 and best[-1][:2] == (204, 218)
    assert min(v for k, v, _ in fixed if k.bit_count() == 2) == 272
    return {"fixed": fixed, "joint": best}


def run():
    oldphysical = old(59, "addressjets")["wire"]
    _, families = budgets()
    W = {name: prefixes(oldphysical[name]["records"], n, G) for name, n, G in families}
    return {"prefixes": W, "signals": catalogue(), "banks": retention()}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
