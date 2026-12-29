"""Two marked sides at dimension sum sixteen. Preserve the pivot on the return."""

from itertools import product

from ..fiftyfive.wirecheck import positive
from ..fiftysix.fullspan import profiles
from ..fortyseven.common import past
from ._plane import explore
from ._singlecell import Exceptions, c, layouts, outside
from ._starback import cover, eight


def counts():
    data = []
    for d in (7, 8, 9):
        for m in (0, 1):
            L = [p for E, s, p, t, n in profiles(d) if s == m]
            data.append([d, m, min(L), max(L)])
    return data


def apply(A, z, nz):
    M = outside(A, z, nz)
    assert all(M.values())
    if len(A) == 3:
        assert not M
    else:
        assert not list(cover(A, z, M, nz))
        assert not list(eight(A, z, M, nz))
    return sorted(M)


def states(p):
    runs = []
    for A, n in layouts(p).items():
        E = Exceptions()
        m = apply(A, c, E)
        extra = []
        for t in sorted(E.special - {0, 1}):
            extra.append([t, apply(A, t, bool)])
        runs.append(
            {
                "pairs": A,
                "orbit": n,
                "degree": E.degree,
                "generic": m,
                "exceptions": extra,
            }
        )
    return runs


def two_axes():
    result = []
    for a, b in product((0, 1), repeat=2):
        lines, points = explore(a, b)
        assert not points
        assert sorted(z for _, z in lines) == ([] if a + b else ["x + y - 1", "x - y"])
        result.append([a, b, lines])
    return result


def run(times, inputs):
    w = positive()
    assert w == past(55, "wirecheck")["positive"]
    return {
        "minimum": counts(),
        "44": w,
        "layouts": [states(i) for i in (2, 3)],
        "plane": two_axes(),
    }
