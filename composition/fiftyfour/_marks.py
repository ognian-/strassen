"""Integer opposite-bound elimination for small nonnegative price cones."""

from fractions import Fraction as F
from functools import cache
from itertools import permutations, product
from math import gcd

from ..fiftythree.marksprice import costs


def clean(rows, strict):
    # All half-spaces are open or all closed, including coordinate bounds.
    # Return None if inconsistent and the empty tuple for a vacuous system.
    small = {}
    for v in rows:
        if max(v) <= 0 and (strict or v[0] < 0):
            return None
        if min(v) >= 0:
            continue
        d = gcd(*v[1:])
        u = tuple(x // d for x in v[1:])
        a = small.get(u)
        if a is None or v[0] * a[1] < a[0] * d:
            small[u] = (v[0], d, v)
    return tuple(v for a, d, v in small.values())


def reduce_at(L, k, strict):
    if not any(r[k] < 0 for r in L):
        return tuple(v for v in L if not v[k])
    pos = [u for u in L if u[k] > 0]
    # The upper estimates must be nonnegative because x_k >= 0.
    ans = [r for r in L if r[k] == 0]
    for v in L:
        if v[k] < 0:
            ans.append(v[:k] + (0,) + v[k + 1 :])
            ans.extend(tuple(u[k] * x - v[k] * y for x, y in zip(v, u)) for u in pos)
    return clean(ans, strict)


def eliminate(H, strict, n):
    L = clean(H, strict)
    history = []
    pending = set(range(1, n + 1))
    while L and pending:
        plan = []
        for k in pending:
            p = sum(v[k] > 0 for v in L)
            q = sum(v[k] < 0 for v in L)
            plan.append((q * (p + 1), k))
        k = min(plan)[1]
        history.append((L, k))
        pending.remove(k)
        L = reduce_at(L, k, strict)
    return L, history


def diff(a, b):
    return tuple(q - r for q, r in zip(a, b))


def tariff(row, mode):
    z, i, j, v, h, k = row
    return (z, i, j, i + j - min(mode, v), h, k)


def envelope(lines):
    # For bounding a value, a cheaper line can always replace a dearer one.
    live = []
    for f in sorted(set(lines)):
        if not any(all(u <= v for u, v in zip(h, f)) for h in live):
            live.append(f)
    return tuple(live)


def price(c, x):
    return c[0] + sum(k * y for k, y in zip(c[1:], x))


@cache
def reach(line, bank, strict):
    return eliminate([diff(a, line) for a in bank], strict, 5)[0] is not None


def threshold(rows, mode, after):
    # Project onto T > max(A,B). The strict system has open coordinate bounds.
    cases = []
    base = envelope(tariff(r, mode) for r in rows)
    for i, r in enumerate(rows):
        if r[3] <= mode:
            continue
        V = tariff(r, after)
        H = [(*diff(l, V), 0) for l in base]
        H.extend([(0, -1, 0, -1, 0, 0, 1), (0, 0, -1, -1, 0, 0, 1)])
        A, hist = eliminate(H, True, 5)
        if A is None:
            continue
        assert all(w[-1] > 0 for w in A)
        cut = max([F(0)] + [F(-w[0], w[-1]) for w in A])
        cases.append((cut, i, H, hist))
    if not cases:
        return None
    t, i, H, hist = min(cases)
    x = [F(1)] * 6
    x[-1] = t + F(1, 100)
    for L, k in reversed(hist):
        x[k - 1] = F(0)
        lower = [F(0)]
        upper = []
        for c in L:
            if c[k]:
                (lower if c[k] > 0 else upper).append(-price(c, x) / c[k])
        a = max(lower)
        x[k - 1] = (a + min(upper)) / 2 if upper else a + 1
    assert all(price(c, x) > 0 for c in H)
    return t, i, tuple(x[:-1])


def classes(source, R):
    groups = {}
    for T in product(*(permutations(range(9), len(g)) for g in source)):
        d = sum(a != b for u, v in zip(T, source) for a, b in zip(u, v))
        B = tuple(costs(T, r) for r in R)
        group = groups.setdefault(B, [0] * (1 + sum(map(len, T))) + [T])
        group[d] += 1
    return groups
