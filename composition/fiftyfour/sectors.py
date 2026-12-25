"""Physical signs from the pinned unsigned populations."""

from ..fortyseven.common import get
from ._angles import KEY, groups, visible
from .cores import native


def read(j):
    for i, p, q, a, b, F, D in groups(j):
        G = [F[0], *D, *sorted(set(F[1:]) - set(D))]
        yield [p, q, *a, *G, *b, *G], [visible(i, p, q, a, b, G, t) for t in D]


def run(times, inputs):
    S = get("unsigned", inputs)
    out = []
    for group, L in S["groups"]:
        cases = []
        for j, c, m, u, v in L:
            bank = list(read(j))
            names = [k for _, H in bank for _, k in H]
            assert m == sum(z == KEY for z, t in names)
            assert [c, u, v] == [
                len(names),
                names.count((KEY, 3)),
                names.count((KEY, 2)),
            ]
            cases.append([j, bank])
        raw = "".join(
            " ".join(map(str, line)) + "\n" for _, B in cases for line, _ in B
        )
        data = iter(native("sectors", [], raw))
        R = []
        for j, B in cases:
            Z = []
            for _, H in B:
                a, b, *T = map(int, next(data).split())
                assert 0 <= b <= a <= 2450 and a and len(T) == len(H)
                Z.append([a, b, T])
            R.append([j, Z])
        assert next(data, None) is None
        out.append([group, R])
    return out
