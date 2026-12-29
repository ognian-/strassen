"""A marked scalar side needs several further pairs on the same board."""

from itertools import combinations

from ._central import project, second
from ._singlecell import Exceptions, c
from .rings import prepare


def points(kind, A, s, t):
    def check(s, t, nz):
        if kind == "zero" and not all(nz(x) for x in (s - 1, s + 1, t - 1, t + 1)):
            return []
        data = prepare(A, s, t, 1, nz)
        if not data:
            return []
        pairs = []
        for Y in combinations(range(3, 16), 2):
            q = project(data, Y, nz)
            if q is None:
                continue
            u = second(Y, s, t, q, nz)
            if u:
                pairs.append((Y, u, q))
        good = set()
        for (i, (Y, _, l)), (j, (Z, _, r)) in combinations(enumerate(pairs), 2):
            if not set(Y).isdisjoint(Z):
                continue
            if l and r and Y[0] ^ Y[1] == Z[0] ^ Z[1]:
                a, b, d = l
                x, y, h = r
                if not nz(((a + b) * h) ** 2 - ((x + y) * d) ** 2) and not nz(
                    ((a - b) * h) ** 2 - ((x - y) * d) ** 2
                ):
                    continue
            good.update((i, j))
        return [(pairs[i][0], pairs[i][1]) for i in sorted(good)]

    E = Exceptions()
    ordinary = check(s, t, E)
    pts = []
    for a in sorted(E.special):
        values = check(a if s == c else s, a if t == c else t, bool)
        if values:
            pts.append((a, values))
    return ordinary, pts, len(E.special)
