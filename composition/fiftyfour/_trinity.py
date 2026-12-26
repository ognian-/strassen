"""A common policy at each erased boundary of three consecutive response games."""

from functools import cache
from itertools import product
from math import lcm

from ..fiftythree._serial import graph, prune, shifts
from ..fiftythree.serial import probes


def layer(g, P, d, U, T):
    pool, roots = g
    state = []
    for f, m, A in pool:
        if m >= 0:
            s = T[f][m]
            state.append([(s, s)])
            continue
        union = []
        for a, L in A:
            R = [(0, 0)]
            for j, r in L:
                c, x, y = shifts(f, a, r, P, d, U)
                R = prune(
                    (max(s, b + c + x), max(t, e + c + y))
                    for s, t in R
                    for b, e in state[j]
                )
            union += R
        state.append(prune(union))
    return [state[j] for j in roots]


class Triple:
    def __init__(self, P, d, U, anon):
        self.P, self.d, self.U, self.anon = tuple(P), d, U, anon
        self.layer = cache(self._layer)
        self.one = cache(self._one)

    def _layer(self, n, T):
        return layer(graph(n, self.anon), self.P, self.d, self.U, T)

    def _one(self, n, T):
        from ..fiftythree._serial import first

        return first(graph(n, self.anon), self.P, self.d, T, 0, self.U)[-1]

    def solve(self, orders, reset=False, details=False):
        i, j, k = orders
        base = ((0, 0),) * 3

        def read(Q, show):
            assert all(len(q) == 1 for q in Q[:2])
            A = [tuple(map(min, zip(*Q[2])))] if show else Q[2]
            for z in A:
                yield (z, z, z) if reset else (Q[0][0], Q[1][0], z)

        Q = self.layer(k, base)
        values = []
        traces = []
        for showfirst, showsecond in product(range(2), repeat=2):
            trials = []
            for Z in read(Q, showsecond):
                V = self.layer(j, Z)
                for Y in read(V, showfirst):
                    t = self.one(i, Y)
                    trials.append([t, Z, Y])
            values.append(min(q[0] for q in trials))
            if details:
                traces.append(trials)
        h, r, l, s = values
        assert h >= max(l, r) and s <= min(l, r)
        if not self.d:
            assert h == s
        return (values, traces) if details else values


def tariffs():
    for P, d in probes():
        U = lcm(*(x.denominator for x in [*P, d]))
        yield [int(U * x) for x in P], int(U * d), U
