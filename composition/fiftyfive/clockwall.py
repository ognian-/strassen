"""The row-20 calibration barrier and the price of naming two positions."""

from functools import cache
from itertools import combinations, pairwise

from gmpy2 import mpq as Q

from ..fiftyfour._clockopt import (
    EPS,
    pair,
    price,
    report,
    root,
    strict_left,
    submul,
)
from ._driftwall import MID, H, J, budget, jobs, origin, proof

NAMES = (8, 9, 10, 12, 20)
GROUP = tuple(
    sorted({tuple(i for i in v if i in NAMES) for v in combinations(range(22), 2)})
)
CAPS = (4979, 473858, 473859, 532468, 532469)
NDEC = 28


def frame(h):
    return report(h, NDEC)


def bisect(f, l, r):
    assert f(l) > 0 > f(r)
    for _ in range(120):
        x = (l + r) / 2
        if f(x) > 0:
            l = x
        else:
            r = x
    return l, r


@cache
def quote(n, g):
    return strict_left(pair(tuple(i for i in g if i != 20))[0], n)[0]


@cache
def oldradius(u, g):
    return price(pair(tuple(j for j in g if j in (8, 12)))[1], u)


@cache
def newradius(u, e, s):
    U = jobs()[18]

    def row(j, amount=0):
        x, y, z = U[j]
        return x, y + amount * z

    P = submul(row(20, u * (1 - s)), row(9), row(8, u * (1 - e * EPS)), row(1))
    return root(P, H, J)


@cache
def cutoff(s, loss):
    if s >= origin(Q(0), loss):
        return Q(0)
    if s <= origin(J, loss):
        return J
    x, y, z = jobs()[58][20]
    a, b, c = jobs()[58][9]
    alpha, beta = z * (1 - s), c * (1 + EPS * loss)
    h = (beta * x - alpha * a) / (alpha * b - beta * y)
    assert origin(h, loss) == s and 0 < h < J
    return h


@cache
def score(u, g, s):
    old = oldradius(u, g)
    if 20 not in g:
        return tuple(frame(old))
    k = cutoff(s, 9 in g)
    if k <= H:
        return tuple(frame((k, k)))
    # All samples here avoid an exact collision.
    l, r = old
    if budget(l, u, 8 in g) < s:
        l, r = newradius(u, 8 in g, s)
    else:
        assert budget(r, u, 8 in g) > s
    return tuple(frame((min(k, l), min(k, r))))


def menus(n, s):
    choices = [quote(n, g) for g in GROUP]
    actions = sorted(set(choices))
    rows = [
        (x, g) for g, q in zip(GROUP, choices, strict=True) for x in actions if x <= q
    ]
    data = {(x, g): score(x, g, s) for x, g in rows}
    keys = sorted(set(data.values()))
    assert all(x[1] < y[0] for x, y in pairwise(keys))

    def price(indices):
        target = min(choices[j] for j in indices)
        return min(data[target, GROUP[i]] for i in indices)

    all_ = range(len(GROUP))
    blind = price(all_)
    full = min(price([j]) for j in all_)
    flags = {}
    for i in NAMES:
        flags[str(i)] = min(
            price([j for j in all_ if (i in GROUP[j]) == hit]) for hit in (False, True)
        )
    # Minimum meeting sets over all acceptable intervals.
    covers = [
        sum(1 << j for j, g in enumerate(GROUP) if data.get((x, g), (-1,)) >= full)
        for x in actions
    ]
    target = (1 << len(GROUP)) - 1
    best = next(
        I
        for k in range(1, len(actions) + 1)
        for I in combinations(range(len(actions)), k)
        if union(covers[j] for j in I) == target
    )
    return {
        "size": len(best),
        "actions": [str(actions[j]) for j in best],
        "flags": flags,
        "silent": blind,
        "full": full,
        "winners": [GROUP[j] for j in all_ if price([j]) == full],
    }


def union(sets):
    m = 0
    for v in sets:
        m |= v
    return m


def thresholds(n):
    u = quote(n, ())
    a, b = oldradius(u, ())
    # Unique crossing of the local late budget and the universal budget.
    v, w = bisect(lambda h: budget(h, u, False) - origin(h, False), H, J)
    z = [origin(w, False), origin(v, False)]
    assert z[1] < MID and budget(v, u, False) > z[0] and budget(w, u, False) < z[1]
    return {
        "nominal": str(u),
        "takeover": frame((budget(b, u, False), budget(a, u, False))),
        "wall": frame(z),
        "height": frame((v, w)),
        "prices": [
            score(u, (20,), Q(s))
            for s in (".264", ".276", ".277", ".28", ".29", ".293", ".491")
        ],
    }


def intervals():
    x, y, z = map(Q, ("222947/462137", "234257/485581", "239912/497303"))
    configs = ((x, True), (x, False), (y, True), (y, False), (z, True))
    # Clearing h B9 leaves at most a quadratic difference.
    for left, right in pairwise(configs):

        def difference(h, left=left, right=right):
            a, b, _ = jobs()[18][9]
            return (budget(h, *right) - budget(h, *left)) * h * (a + h * b)

        l, r = difference(H), difference(J)
        assert min(l, r, 4 * difference((H + J) / 2) - l - r) > 0
    base = oldradius(x, (8, 9))
    assert oldradius(y, (8, 12))[0] > base[1]
    assert oldradius(x, (8, 12))[1] < base[0]
    for n in CAPS[-2:]:
        assert min(quote(n, g) for g in GROUP) == x
        assert quote(n, (9, 20)) == y and quote(n, (8, 20)) >= z
        assert all(quote(n, g) >= y for g in GROUP if 12 in g or 20 in g)
    boundaries = []
    for u, e in configs:
        a, b = bisect(lambda h, u=u, e=e: budget(h, u, e) - origin(h, True), H, J)
        assert b < oldradius(x, (8, 12))[0]
        boundaries.append(
            [
                str(u),
                int(e),
                frame((budget(base[1], u, e), budget(base[0], u, e))),
                frame((origin(b, True), origin(a, True))),
            ]
        )
    for a, b in pairwise(boundaries):
        assert a[2][1] < b[2][0] and a[3][0] > b[3][1]
    return {"base": frame(base), "switches": boundaries}


def run(times, inputs):
    result = proof()
    data = []
    for n in CAPS:
        checks = [
            (s, menus(n, Q(s)))
            for s in ("0.00000000001", ".259850256", ".264", ".276", ".277", ".29")
        ]
        data.append(
            {
                "cap": n,
                "quotes": [str(quote(n, g)) for g in GROUP],
                "plain": thresholds(n),
                "checks": checks,
            }
        )
    return {
        "proof": result,
        "intervals": intervals(),
        "groups": GROUP,
        "private_limit": frame((origin(Q(0), False),) * 2),
        "caps": data,
    }
