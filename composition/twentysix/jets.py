"""One-digit propagation, cancellation and common endpoint rescaling."""

import json
from collections import Counter
from functools import cache
from itertools import product
from time import perf_counter

from ..twentyfive import jets as old
from .common import get


def add(x, y, t=1):
    return tuple(a + t * u for a, u in zip(x, y))


@cache
def parity(j, A, B, u, v, k1):
    if k1:
        x = old.series(A, B, j)
        y = old.series(A + u, B + v, j)
        return tuple((b - a) % 2 for a, b in zip(x, y))
    z = old.series(A, B, j)
    # S(X) * j X * (u/(1-AX) + v/(1-BX)).
    l = r = 0
    answer = [0]
    for i in range(j):
        l, r = (z[i] + A * l) % 2, (z[i] + B * r) % 2
        answer.append((u * l + v * r) % 2)
    return tuple(answer)


def predicted(a, b, j, p, k, u, v):
    if p == 2 and a % 2 == b % 2 == 0:
        return parity(j, a // 2 % 2, b // 2 % 2, u % 2, v % 2, k == 1)
    if old.prediction(a, b, j, p, k, u, v):
        digit = (u + v) * pow(6 // p, -3 * j, p) % p
        return (0,) * j + (digit,)
    return (0,) * (j + 1)


def raw(a, b, j, p, k):
    s = old.series(a, b, j)
    h = old.old.profile(s, p)[-1]
    assert h == old.old.theorem(a, b, j, p)[1]
    return h, old.old.local(s, p, h, k)


def digits(x, j, p, k, t):
    a, b = x
    q = p**k
    e, z = raw(*x, j, p, k)
    f, w = raw(*add(x, t, q), j, p, k)
    assert e == f
    prior = predicted(*x, j, p, k, *t)
    assert [(a + d * (q // p)) % q for a, d in zip(z, prior)] == w
    first = old.first_change(z, w)
    assert first == old.prediction(a, b, j, p, k, *t)
    return first, prior


def investigate(x, j, p, k):
    steps = list(product(range(p), repeat=2))
    q = p**k
    same = Counter()
    rising = Counter()
    lift = Counter()
    signs = []
    hist = Counter()
    witnesses = {}
    original = old.old.theorem(*x, j, p)[-1]
    for t in steps:
        d, y = digits(x, j, p, k, t)
        hist[d, sum(bool(v) for v in y)] += 1
        z = add(x, t, q)
        for u in steps:
            d2, w = digits(z, j, p, k, u)
            joint = predicted(*x, j, p, k, *add(t, u))
            assert all((a + b - c) % p == 0 for a, b, c in zip(y, w, joint))
            f = next((i for i, h in enumerate(joint) if h), 0)
            same[bool(d), bool(d2), bool(f)] += 1
            g, _ = digits(z, j, p, k + 1, u)
            _, last = raw(*add(z, u, p * q), j, p, k + 1)
            _, first = raw(*x, j, p, k)
            assert all((v - w - h * (q // p)) % q == 0 for v, w, h in zip(last, first, y))
            rising[d, g] += 1
        for r in (1, 2, 3):
            m = p**r
            H = tuple(m * z for z in x)
            f, w = digits(H, j, p, k + r, t)
            assert old.old.theorem(*H, j, p)[-1] == 2 * j
            if d:
                delta = r * d - (original - 2 * j)
                assert delta >= r and w[d] == (y[d] if delta == r else 0)
            assert f == (
                0 if p == 3 else 1 if sum(t) % 2 else 2 if t[0] % 2 and r == 1 and sum(x) % 2 else 0
            )
            lift[r, d, f, bool(d and w[d])] += 1
            if (d != f or (d and not w[d])) and (r, d, f) not in witnesses:
                witnesses[r, d, f] = [x, t, y, w]
        # Independent propagation through a signed three-level continuation.
        z = x
        for r, delta in enumerate((t, (-t[1], t[0]), (-t[0], -t[1]))):
            digits(z, j, p, k + r, delta)
            z = add(z, delta, q * p**r)
        _, last = raw(*z, j, p, k + 2)
        _, first = raw(*x, j, p, k)
        assert all((v - w - h * (q // p)) % q == 0 for v, w, h in zip(last, first, y))
        # Inverse propagation reads the original pair after dividing by p.
        assert add(tuple(p * z for z in x), t, p * q) == tuple(p * h for h in add(x, t, q))
    for signs0 in ((-1, 1), (1, -1), (-1, -1)):
        z = tuple(h * s for h, s in zip(x, signs0))
        v = add(z, x, -1)
        if all(h % q == 0 for h in v):
            t = tuple(u // q for u in v)
            d, w = digits(x, j, p, k, t)
            g, h = digits(z, j, p, k, tuple(-u for u in t))
            assert d == g and all((c + y) % p == 0 for c, y in zip(w, h))
            signs.append([signs0, d])
    return same, rising, lift, hist, witnesses, signs


def run(times, inputs):
    begin = perf_counter()
    before = get("jets")
    assert json.loads(json.dumps(old.run({}, inputs))) == before
    times["checks"] = perf_counter() - begin
    stats = []
    for p in (2, 3):
        begin = perf_counter()
        sizes = (3, 9, 27) if p == 3 else (3, 5, 7, 9, 15, 27)
        for j, k in product(sizes, (1, 2, 4)):
            total = [Counter() for _ in range(5)]
            examples = {}
            pairs = (
                product(old.old.VALUES, repeat=2)
                if j in old.old.SIZES
                else product((-5, -2, 0, 1, 2, 3), repeat=2)
            )
            for x in pairs:
                result = investigate(x, j, p, k)
                for c, z in zip(total, result[:4]):
                    c.update(z)
                for key, v in result[4].items():
                    examples.setdefault(key, v)
                for s, t in result[5]:
                    total[-1][s, t] += 1
            stats.append(
                dict(
                    p=p,
                    j=j,
                    k=k,
                    same=sorted(total[0].items()),
                    rising=sorted(total[1].items()),
                    scale=sorted(total[2].items()),
                    hist=sorted(total[3].items()),
                    sign=sorted(total[4].items()),
                    examples=sorted(examples.items()),
                )
            )
        times[str(p)] = perf_counter() - begin
    return dict(records=stats)
