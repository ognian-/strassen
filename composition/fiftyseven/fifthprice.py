"""A change in the fifth compass harmonic that cannot be discarded at order ten."""

from fractions import Fraction as Q

from ..fiftysix import compasspairs as c
from ..fortyseven.common import get
from .tenth import mixed, study, triple

REQUIRES = ("tenth",)


def exact(rows):
    out = []
    t = 2 * sum(Q(1, (2 * k + 1) * 3 ** (2 * k + 1)) for k in range(32))
    for row in rows:
        a, b = Q(row["pressure"]), Q(row["correction"])
        g = [row["n"] * v for v in (t, t + Q(1, 3**64))]
        y = sorted(a * h + b for h in g)
        assert y[0] * y[1] > 0
        out.append([row["n"], (a > 0) - (a < 0), 1 if y[0] > 0 else -1])
    return out


def interlace(u, v):
    c1, c2 = ([(-1) ** i * x for i, x in enumerate(z)] for z in (u, v))
    if sum(c1) != sum(c2):
        v = tuple(-x for x in v)
        assert sum(c1) == -sum(c2)
    return [tuple(t for i, x in enumerate(w) for t in (x, (-1) ** i)) for w in (u, v)]


def run(times, inputs):
    result = []
    tests = [[n, mixed(n)] for n in range(4, 23, 2)]
    assert not any(t for n, t in tests[:-1])
    result.append(study(22, *tests[-1][1]))
    a, b = c.least(16)
    u, v = interlace(a, b)
    delta = triple(u) ** 2 - triple(v) ** 2
    assert delta == 64

    def encode(w):
        return sum(1 << i for i, x in enumerate(w) if x > 0)

    z = study(32, encode(u), encode(v))
    assert Q(z["correction"]) == Q(2187, 32)
    result.append(z)
    return {
        "mixed": tests,
        "data": result,
        "signs": exact([*get("tenth", inputs), *result]),
    }
