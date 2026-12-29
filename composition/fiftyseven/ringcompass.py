"""Send both full-power compass candidates and two types of dwell to the ring."""

from decimal import Decimal as D
from decimal import localcontext

from ..fiftyfive.matched import root
from ..fiftysix import compasspairs as c
from ..lv_pilot.periodic import pressure
from .armlimits import price, tw
from .doublepower import text
from .fifthprice import interlace
from .reflection import deck, match, obs, power, rings


def control(name, u, v, mark, m, z):
    def expand(w):
        return tuple(v * (-1 if mark and i % 2 else 1) for v in w for i in range(m))

    a, b = expand(u), expand(v)
    n = len(a)
    k = next(j - 1 for j in range(1, n + 1) if deck(a, j) != deck(b, j))
    match(a, b, k)
    same_changes = power(c.alt(a)) == power(c.alt(b))
    X, Y = (pressure(rings(w)) for w in (a, b))
    gap = sum(X) - sum(Y)
    if X == Y:
        sign = 0
    else:
        L, R = root(X, 224), root(Y, 224)
        sign = int(L[1] < R[0]) - int(R[1] < L[0])
        assert sign, (name, mark, m, gap, L, R)
    U, V = ("".join(str(3 + i) for i in w) for w in (a, b))
    p = price(D(1), U, V, 2 * k)
    q = price(z, U, V, 2 * k)
    assert (gap == 0 and abs(p) < D("1e-70")) or p * gap > 0, (name, mark, m, p)
    assert (not sign and abs(q) < D("1e-70")) or q * sign > 0
    if not gap:
        p = D(0)
    if not sign:
        q = D(0)
    return [
        name,
        mark,
        m,
        2 * n,
        2 * k,
        same_changes,
        obs(a)[4] - obs(b)[4],
        gap,
        sign,
        f"{p:.10E}",
        f"{q:.10E}",
    ]


def run(times, inputs):
    u, v = c.least(16)
    sample = [
        (12, *(tuple(int(i) - 3 for i in w) for w in (c.LOW, c.HIGH))),
        (16, u, v),
        (32, *interlace(u, v)),
    ]
    for n, a, b in ((10, 55, 59), (18, 5839, 6767), (22, 104119, 153295)):
        sample.append((n, text(a, n), text(b, n)))
    with localcontext() as ctx:
        ctx.prec = 125
        z = tw.alternating()
        return [
            control(n, x, y, t, m, z)
            for n, x, y in sample
            for t, m in [(0, 1), (0, 2), (0, 3), (1, 3), (1, 5)]
        ]
