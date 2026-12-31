"""Dyadic relation on a cycle of actual installed turns, before the final test."""

from functools import cache
from itertools import combinations_with_replacement, product
from math import gcd, prod
from random import Random

from ..fiftyeight.exterior import multiply, sub
from ._installed import Modular, N, base, combine, price, target, twice


def masks(g, h, m):
    """Fill one inner label. Each forced outer pair occupies the same residue twice."""
    out = {}
    for single, k in product([True, False], [1, 2, 3]):
        if k + single < 2:
            continue
        for p in combinations_with_replacement(range(h), k):
            for r in range(h) if single else [None]:
                w = p + ((r,) if single else ())
                v = [0] * h
                for a in p:
                    v[a] += 2
                if single:
                    v[r] += 1
                if max(v) > m or tuple(v) in out:
                    continue
                for sign in product([1, -1], repeat=len(w) - 1):
                    s = (1,) + sign
                    if sum(x * (1 << i) for x, i in zip(s, w, strict=True)) % g == 0:
                        out[tuple(v)] = (p, r, s)
                        break
    return out


def boards(g, h, m):
    choices = masks(g, h, m)
    options = sorted(choices)

    @cache
    def cover(v, t):
        count = sum(v)
        if count == 0:
            return ()
        if count > 7 * t or count < 3:
            return None
        i = next(i for i, c in enumerate(v) if c)
        for q in options:
            if not q[i]:
                continue
            u = tuple(x - y for x, y in zip(v, q, strict=True))
            if min(u) < 0:
                continue
            a = cover(u, t - 1)
            if a is not None:
                return (choices[q],) + a
        return None

    return cover((m,) * h, 4)


def bound(n, s):
    for d in range(2 ** (n // 2) + 1, 2, -2):
        if (2**n - s) % d:
            continue
        h = next(i for i in range(1, n + 1) if pow(2, i, d) in [1, d - 1])
        if n % h or n < 2 * h:
            continue
        plan = boards(d, h, n // h)
        if plan:
            return d, h, plan
    return 1, 1, None


def realize(n, end, g, h, plan, rng):
    if g == 1:
        return rng.sample(range(28), n), [1] * (n - 1) + [end]
    assert plan
    slots = [[] for _ in range(h)]
    colors = rng.sample(range(4), len(plan))
    for j, (p, r, s) in zip(colors, plan, strict=True):
        pairs = rng.sample([(1, 3, -1, -1), (2, 4, 1, -1), (5, 6, 1, 1)], k=len(p))
        mult = rng.choice((-1, 1))
        for i, k in enumerate(p):
            x, y, l, u = pairs[i]
            w = l * s[i] * mult
            slots[k].extend([(4 * x + j, w), (4 * y + j, w * u)])
        if r is not None:
            slots[r].append((j, s[-1] * mult))
    for v in slots:
        rng.shuffle(v)
    seq = []
    signs = []
    for i in range(n):
        k = i % h
        j, a = slots[k].pop()
        if pow(2, i - k, g) != 1:
            assert pow(2, i - k, g) == g - 1
            a = -a
        seq.append(j)
        signs.append(a)
    return seq, [
        a * b for a, b in zip(signs, signs[1:] + [end * signs[0]], strict=True)
    ]


def orders(w, s):
    A = 2 ** len(w) - prod(s)
    errs = []
    for row in twice():
        a = 1
        z = 0
        for i, b in zip(w, s, strict=True):
            z += a * row[49 + i]
            a *= 2 * b
        errs.append(z)
    g = gcd(A, *errs)
    return A, g, 4 * (A // g)


def products(w, s):
    out = []
    for i, j, b in zip(w, w[1:] + w[:1], s, strict=True):
        out.append([multiply(*combine(N[j], N[i], v * b, -2 * v)) for v in [1, -1]])
    return out


def extras(w, s):
    # The mean already lies in the old plus complete standard bank.
    return [p[0] for p in products(w, s)]


def verify(w, s):
    assert len(set(w)) == len(w)
    T = Modular()
    T.include(base)
    assert T.include(extras(w, s)) == 77 + len(w)
    A, g, d = orders(w, s)
    vals = products(w, s)
    used = 0
    for goal, row in zip(target, twice(), strict=True):
        # z[j-1]-2s[j] z[j] = rhs[j], including the wrap at j=0.
        rhs = [d // 4 * row[49 + i] for i in w]
        b, a = 0, 1
        for x, t in reversed(list(zip(rhs, s, strict=True))):
            a *= 2 * t
            b = x + 2 * t * b
        assert b % (1 - a) == 0
        z = [b // (1 - a)]
        for x, t in list(zip(rhs, s, strict=True))[::-1]:
            z.append(x + 2 * t * z[-1])
        assert z.pop() == z[0]
        z.reverse()
        used = max(used, *map(abs, z))
        residual = {i: d * y for i, y in goal.items()}
        for i, t in enumerate(row):
            if t and i - 49 not in w:
                sub(residual, base[i], d // 2 * t)
        for p, x in zip(vals, z, strict=True):
            for t in p:
                sub(residual, t, x)
        assert not residual
    return {
        "cycle": w,
        "signs": s,
        "order": A,
        "loss": g,
        "d": d,
        "prices": price(d),
        "peak_pair": used,
    }


def best(n, s):
    g, h, plan = bound(n, s)
    seed = 123456 * n + s
    rng = Random(seed)
    B = Modular()
    B.include(base)
    for k in range(100):
        w, sig = realize(n, s, g, h, plan, rng)
        assert orders(w, sig)[1] == g
        if Modular(B).include(extras(w, sig)) == 77 + n:
            return verify(w, sig)
    raise AssertionError((n, s, g, plan))
