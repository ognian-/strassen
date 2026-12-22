"""A single simultaneous vector per child and a common orientation per base."""


def run(times, inputs):
    log = {}
    from ..forty.common import get as control

    for mode, P in control("sites").items():
        rows = []
        from itertools import combinations

        for (G, *_), (H, *_) in combinations(P["charges"], 2):
            for strict in (True, False):

                def price(v, g):
                    ids = [P["sites"].index(i) for i in g]
                    return tuple(
                        int(any((v[i] == b if strict else v[i] & b) for i in ids))
                        for b in (1, 2, 4, 8)
                    )

                dp = {(0,) * 8: []}
                for states in P["states"]:
                    by = {}
                    for j, v in enumerate(states):
                        by.setdefault(price(v, G) + price(v, H), j)
                    after = {}
                    for code, w in dp.items():
                        for vector, j in by.items():
                            after.setdefault(
                                tuple(x + y for x, y in zip(code, vector)), w + [j]
                            )
                    dp = after
                from fractions import Fraction as F

                panels = []
                for axis in (1, 2):

                    def coeff(q):
                        return sum(q) - q[axis], q[axis]

                    def form(v):
                        a, b = coeff(v[:4])
                        c, d = coeff(v[4:])
                        return a - c, b - d

                    weights = {form(v): v for v in dp}
                    walls = sorted(
                        {F(0), F(1), *(F(-a, b) for a, b in weights if b and a * b < 0)}
                    )
                    points = sorted(
                        set(
                            walls
                            + [(a + b) / 2 for a, b in zip(walls, walls[1:])]
                            + [walls[-1] + 1]
                        )
                    )
                    winners = []
                    for x in points:
                        A = min((a + b * x, v) for (a, b), v in weights.items())
                        B = max((a + b * x, v) for (a, b), v in weights.items())

                        def val(q):
                            a, b = coeff(q)
                            return a + b * x

                        best = [min(val(v[i : i + 4]) for v in dp) for i in [0, 4]]
                        joint = min(val(v[:4]) + val(v[4:]) for v in dp)
                        winners.append(
                            [
                                str(x),
                                str(A[0]),
                                str(B[0]),
                                str(joint - sum(best)),
                                dp[A[1]],
                                dp[B[1]],
                            ]
                        )
                    panels.append([axis, list(map(str, walls)), winners])
                rows.append([G, H, strict, len(dp), panels])
        log[mode] = rows
    return log
