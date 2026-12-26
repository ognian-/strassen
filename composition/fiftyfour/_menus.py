"""Additive local prices conditional on a common word. Exact pointwise dominance."""

from collections import defaultdict
from dataclasses import dataclass

import numpy as np

from ._writecost import costs, junction, placement
from .selective import selective


@dataclass(eq=False)
class Plan:
    steps: tuple
    goal: int
    fee: np.ndarray


class Planner:
    def __init__(self, c, skip=False):
        self.c = c
        self.skip = skip
        self.Z = placement(c)
        D = costs(c)
        moves, self.link = junction(len(c))
        n = len(self.link)
        self.n = n
        act = np.full((n, len(moves), n), -1)
        if skip:
            D, act = selective(c)
        self.act = act
        self.allowed = list(D).index(15)
        self.dims = [A.shape[1] for A, W in D.values()]
        self.pos = np.cumsum([0, *self.dims])
        self.base = self.pos[:-1]
        self.data = list(D.values())
        self.incoming = defaultdict(list)
        for x, L in enumerate(self.link):
            for a, y in enumerate(L):
                self.incoming[int(y)].append((x, a))

    def stop(self, x, z):
        F = np.concatenate(
            [D[x, :, u] for (D, R), u in zip(self.data, self.Z[z], strict=True)]
        )
        return Plan((), z, F)

    def recur(self, x, a, q, first=False):
        G = []
        for i, (D, R) in enumerate(self.data):
            F = q.fee[self.pos[i] : self.pos[i + 1]]
            if i == self.allowed and self.act[x, a, 0] >= 0:
                F = F[self.act[x, a]]
            B = R[x, a] + F
            G.append(B if first else (D[x] + B[None, :]).min(1))
        return Plan((a, *q.steps), q.goal, np.concatenate(G))

    def dominates(self, P, q):
        # Output j is max_p (P_j(p)-q(p)), maximizing one label at a time.
        return np.add.reduce(np.maximum.reduceat(P - q, self.base, axis=-1), axis=-1)

    def solve(self, goal="physical", first=False):
        assert goal in ("physical", "origin", "free")

        def options(x):
            if goal == "physical" and x != 0:
                return []
            return [
                self.stop(x, z) for z in range(len(self.Z) if goal == "free" else 1)
            ]

        out = [options(x) for x in range(self.n)]
        rows = [np.array([p.fee for p in Q]) if Q else None for Q in out]
        layer = [(x, p) for x, l in enumerate(out) for p in l]
        while layer:
            more = []
            for y, q in layer:
                if q not in out[y]:
                    continue
                for x, a in self.incoming[y]:
                    plan = self.recur(x, a, q, first)
                    F = plan.fee
                    if rows[x] is not None:
                        if np.min(self.dominates(rows[x], F)) <= 0:
                            continue
                        keep = self.dominates(F, rows[x]) > 0
                        out[x] = [p for p, t in zip(out[x], keep, strict=True) if t]
                    out[x].append(plan)
                    rows[x] = np.array([p.fee for p in out[x]])
                    more.append((x, plan))
            layer = more
        return out

    def replay(self, x, steps, z, first=False):
        if not steps:
            return self.stop(x, z)
        a = steps[0]
        q = self.replay(self.link[x, a], steps[1:], z, first)
        return self.recur(x, a, q, first)

    def value(self, plan, p):
        return int(sum(plan.fee[self.base + p]))

    def evaluate(self, menu, p):
        return min(self.value(plan, p) for plan in menu)


def record(out):
    return [[[list(p.steps), p.goal] for p in row] for row in out]
