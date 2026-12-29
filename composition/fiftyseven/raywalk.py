"""Physical costs left after a marked component has supplied the odd trace."""

from collections import Counter, defaultdict
from itertools import pairwise
from math import gcd

from ..fortyseven.common import get
from .raykeys import antisym, moments, r

REQUIRES = ("raykeys",)
A = "AABAABBABABB"
B = "AABABAABBBBA"


def tariffs(T, q):
    b, c = -min(T), max(T)
    x, y = q**b, q**c
    u = sum(v * q ** (t + b) for t, v in T.items())
    z = sum(v * q ** (c - t) for t, v in T.items())
    h, j = gcd(x, u), gcd(y, z)
    return [
        b,
        c,
        h,
        j,
        r.sign(u * y - z * x),
        r.compare(u, x, z, y),
        r.compare(u // h, x // h, z // j, y // j),
    ]


def schedule(G, origin=None):
    if len({s for _, s in G}) <= 1:
        return [0, []]
    strings = []
    for w, s in G:
        E = r.energy(w)
        for t in range(len(E)) if origin is None else [origin]:
            strings.append((E[t:] + E[:t], s, w, t))
    worst = 0
    pair = []
    for (v, s, w, t), (V, S, W, T) in pairwise(sorted(strings)):
        if s == S:
            continue
        d = next(i for i, (a, b) in enumerate(zip(v, V, strict=True), 1) if a != b)
        if d > worst:
            pair = [[w, t, s], [W, T, S]]
            worst = d
    assert worst
    return [worst, pair]


def quote(G):
    n = 4 * len(G[0][0]) + 1
    ad = schedule(G)
    fixed = [schedule(G, q)[0] for q in range(n)]
    return [ad, fixed[0], max(fixed), min(fixed), fixed.index(min(fixed))]


def scan(data):
    groups = defaultdict(list)
    for w, j, M, ends, local in data:
        if len(w) != 12:
            continue
        t = r.trace(r.sequence(w, j))
        D = tuple(antisym(t))
        assert list(D) == antisym(t)
        groups[j, M[1], M[2]].append((w, D, local))
    keys = Counter()
    out = []
    for (j, m3, m5), block in sorted(groups.items()):
        subsets = defaultdict(list)
        for w, D, L in block:
            subsets[D].append((w, L))
        keys[len(subsets)] += 1
        for D, G in subsets.items():
            same = len({tuple(v) for _, v in G})
            if same <= 1:
                continue
            prices = [
                quote([(w, tuple(L[a:b])) for w, L in G])
                for a, b in ((4, 5), (5, 6), (6, 7), (2, 4), (0, 4))
            ]
            out.append([j, D, len(G), same, prices])
    return {"by_moments": sorted(keys.items()), "variable": out}


def run(times, inputs):
    panel = get("raykeys", inputs)
    T, U = [r.trace(r.sequence(w, 0)) for w in (A, B)]
    D = antisym(T)
    assert D == antisym(U) == [(3, 4), (5, -2), (9, 1), (11, 1), (17, 1)]
    assert sum(U.values()) == sum(T.values()) == 29
    pairs = []
    for w, t in ((A, T), (B, U)):
        v = r.sequence(w, 0)
        z = r.sequence(r.star(w), 5)
        assert any(
            z == L[i:] + L[:i] for L in [[-a for a in v[::-1]]] for i in range(len(v))
        )
        items = []
        for q in range(2, 34):
            x = tariffs(t, q)
            s = 1 if w == A else -1
            assert x[4:] == [1, s, s]
            h = 1 if q % 2 else 2
            assert x[2:4] == ([1, h] if s == 1 else [h, 1])
            items.append([q, x])
        pairs.append([w, v, sorted(t.items()), items])
    assert moments(D) == [39, 6831, 1634679, 434461311]
    whole = [A, B, r.star(A), r.star(B)]

    def order(w):
        return 1 if w in (A, r.star(B)) else -1

    cost = []
    for W in (whole, whole[:2], whole[2:]):
        cost.append([W, quote([(w, order(w)) for w in W]), quote([(w, w) for w in W])])
    return {"opposite": pairs, "cost": cost, "all": scan(panel["data"])}
