"""Common-substitution minima on the full finite alphabet of triple assignments."""

from subprocess import check_output
from tempfile import TemporaryDirectory

from ._framegroup import Group
from .closing import compile_solver
from .orderwords import PAIR


def full(s):
    f = s.frame(0)
    lines = [
        (f[1], f[2], len(s.gen)),
        *s.times,
        s.inv,
        s.tr,
        s.cls,
        *[(len(a), *a) for a in [*s.gen, *PAIR]],
    ]
    data = "".join(" ".join(map(str, row)) + "\n" for row in lines)
    with TemporaryDirectory() as h:
        res = check_output([compile_solver(h, "_triframe")], input=data.encode())
    rows = [list(map(int, t.split())) for t in res.splitlines()]
    orbits, maximum = rows.pop(0)
    assert sum(a[4] for a in rows) == len(s.G) ** 3
    for mask, a, b, c, k, *setting in rows:
        t = (0, *setting)
        assert mask == sum(1 << j for j in range(3) if t[j + 1] != f[j + 1])
        W = s.orbit([t])
        assert len(W) <= maximum and k > 0
        lower = list(
            map(min, zip(*(s.differences(u, *PAIR) for (u,) in W), strict=True))
        )
        assert [a, b, c] == lower
    return {
        "size": len(s.G),
        "orbits": orbits,
        "maximum": maximum,
        "classes": rows,
        "words": s.words,
        "generators": s.gen,
    }


def run(times, inputs):
    return full(Group())
