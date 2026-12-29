"""Signed area of excursion histories in the degree-four free observation."""

from collections import Counter
from itertools import product

from ..fiftyfive import peripheral as p
from ..fiftysix import centralcut as cc
from ..route_words import magnus

S = (-2, -2)
T = (-3, -3)
PAIR = (p.motion(p.X, S + T), p.motion(p.X, T + S))
NAMES = "lrmb"


def word(P):
    return "".join(NAMES[i] for i in P)


def support(word):
    return tuple(word.count(k) - word.count(-k) for k in cc.P)


def cyclic(series):
    a = Counter()
    for mon, v in series.items():
        if mon:
            a[min(mon[i:] + mon[:i] for i in range(len(mon)))] += v
    return {k: v for k, v in a.items() if v}


def difference(a, b, d):
    q = Counter(magnus(a, d))
    q.subtract(magnus(b, d))
    return {k: v for k, v in q.items() if v}


def expected(e):
    _, r, m, b = e
    z = Counter()
    for u, x, y, v in [(1, 2, 3, r - m), (3, 2, 1, m - b)]:
        z[u, x, y] += v
        z[u, y, x] -= v
        z[x, y, u] -= v
        z[y, x, u] += v
    return {k: v for k, v in z.items() if v}


def forecast(e):
    return cyclic(
        {(i,) + k: c * v for k, v in expected(e).items() for i, c in enumerate(e)}
    )


def area(h):
    x = s = 0
    for v in h:
        if abs(v) == 1:
            x += v
        else:
            s += x * (v // 2)
    return s


def excursions(h):
    return sum(
        (
            (S if abs(v) == 1 else T) if v > 0 else p.inverse(S if abs(v) == 1 else T)
            for v in h
        ),
        (),
    )


def compare(E, hu, hv, common=(), n=1):
    assert support(hu) == support(hv)
    a = area(hu) - area(hv)
    A, B = (p.motion(E, excursions(h) + common) * n for h in (hu, hv))
    e = support(E)
    G = difference(A, B, 4)
    based = {k: v for k, v in G.items() if len(k) < 4}
    free = cyclic(G)
    assert based == {k: v * n * a for k, v in expected(e).items() if a * n}
    assert free == {k: v * n * n * a for k, v in forecast(e).items() if a * n}
    assert bool(based) == bool(a * n and len(set(e[1:])) > 1)
    assert bool(free) == bool(based and sum(bool(v) for v in e) >= 2)
    return [int(bool(based)), int(bool(free))]


def records():
    x, y = PAIR
    assert y == p.Y
    data = []
    for h in [(1,), (2,), (1, 2), (2, 1)]:
        g = excursions(h)
        H = tuple(p.motion(w, g) for w in p.canonical(4))
        assert p.realize(H) is not None
        assert p.reduce_word(sum(H, ())) == cc.P and p.motion(cc.P, g) == cc.P
        assert [u[len(u) // 2] for u in H] == list(cc.P)
        w = p.motion(p.X, g)
        shift = [a - b for a, b in zip(cc.signed(w), cc.signed(p.X), strict=True)]
        assert shift == [-h.count(1), -h.count(2)]
        data.append({"moves": h, "images": H, "walk": w, "shift": shift})
    loss = []
    for j in cc.P:
        A, B = [p.reduce_word(tuple(i for i in w if abs(i) != j)) for w in PAIR]
        assert (A == B) == (j != 1)
        loss.append([j, A, B, cyclic(difference(A, B, 4)) != {}])
    return {
        "excursions": data,
        "loss": loss,
        "based": {word(k): v for k, v in sorted(difference(x, y, 3).items())},
        "free": {word(k): v for k, v in sorted(cyclic(difference(x, y, 4)).items())},
    }


def run(times, inputs):
    hist = Counter()
    for e in product((-1, 0, 1), repeat=4):
        w = tuple(j * x for j, x in enumerate(e, 1) if x)
        hist[tuple(compare(w, (1, 2), (2, 1)))] += 1
    signed = Counter()
    for n in range(1, 4):
        for h in product((1, -1, 2, -2), repeat=n):
            assert h.count(1) - h.count(-1) == support(h)[0]
            other = tuple(sorted(h, key=abs))
            a, b = compare(p.X, h, other)
            assert a == b
            signed[area(h) - area(other)] += 1
    scales = []
    for c in [(), (1, 1), (-1, -1), (3, 2, 2, -3), (1, -2, -2, -1)]:
        for n in [1, 2]:
            compare(p.X, (1, 2), (2, 1), c, n)
            A, B = [p.motion(w, c) * n for w in PAIR]
            q = cyclic(difference(A, B, 4))
            assert q[0, 1, 3, 2] == -n * n
            scales.append([c, n, q[0, 1, 3, 2]])
    return {
        **records(),
        "classes": [[*x, n] for x, n in sorted(hist.items())],
        "signed": sorted(signed.items()),
        "scales": scales,
    }
