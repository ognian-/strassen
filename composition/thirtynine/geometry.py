"""A finite shared-bit relaxation. Pair bounds are from the rational pilot."""

from fractions import Fraction as F
from itertools import combinations, permutations
from math import asinh, sqrt
from ..killing_pilot import four_points


def run(times, inputs):
    import highspy as hi

    data = four_points()
    D = {
        (1 << i) | (1 << j): float((F(a) + F(b)) / 2)
        for i, j, a, b in data["distances"]
    }
    sites = data["sites"]
    radial = [asinh(sqrt(1 + sum(s))) for s in sites]
    pts = [tuple(sqrt((v + 0.5) / (2 + sum(p))) for v in p) for p in sites]

    def area(i, j, k):
        x, y = pts[i]
        u, v = pts[j]
        a, b = pts[k]
        return (u - x) * (b - y) - (a - x) * (v - y)

    triples = list(combinations(range(6), 3))
    assert min(abs(area(*g)) for g in triples) > 1e-8
    interior = [
        (sum(1 << j for j in g), 1 << i)
        for g in triples
        for i in range(6)
        if i not in g and all(area(*g) * area(g[j - 1], g[j], i) > 0 for j in range(3))
    ]
    out = []
    for n in (4, 5, 6):
        keys = list(range(1, 1 << n))

        def tour(s):
            v = [1 << i for i in range(n) if s >> i & 1]
            if len(v) == 1:
                return 0
            return min(
                sum(D[a | b] for a, b in zip(w, w[1:] + w[:1])) / 2
                for w in permutations(v)
            )

        per = {s: tour(s) for s in keys}
        inside = [
            (s, s | x)
            for s in keys
            for t, x in interior
            if t & s == t and not s & x and x <= keys[-1]
        ]
        # One-step diminishing returns suffice for intersecting sets.
        steps = [
            (s, s | x) for s in keys for x in [1 << j for j in range(n)] if s & x == 0
        ]
        squares = [
            (s, s | a, s | b, s | a | b)
            for s in keys
            for a, b in combinations([1 << j for j in range(n) if not (s >> j) & 1], 2)
        ]
        floor = {
            s: max(radial[i] for i in range(n) if s >> i & 1)
            - min(radial[i] for i in range(n) if s >> i & 1)
            for s in keys
        }

        def defect(p):
            return max(
                [p[a] - p[b] for a, b in steps]
                + [p[a] + p[d] - p[b] - p[c] for a, b, c, d in squares]
                + [abs(p[a] - p[b]) for a, b in inside]
                + [floor[a] - p[a] for a in keys]
            )

        T = data["width"]
        hull = {
            s: per[
                sum(
                    1 << j
                    for j in range(n)
                    if s >> j & 1
                    and not any(b == 1 << j and a & s == a for a, b in interior)
                )
            ]
            for s in keys
        }
        assert defect(hull) < 1e-8
        flat = dict(hull)
        flat[15] = T
        trials = []
        for triangles, lock in [(False, False), (True, False), (True, True)]:
            h = hi.Highs()
            h.silent()
            h.setOptionValue("threads", 1)
            h.setOptionValue("primal_feasibility_tolerance", 1e-9)
            x = {s: h.addVariable(lb=floor[s]) for s in keys}
            for a, b in steps:
                h.addConstr(x[a] <= x[b])
            for a, b, c, d in squares:
                h.addConstr(x[a] + x[d] <= x[b] + x[c])
            for a, b in inside:
                h.addConstr(x[a] == x[b])
            for a in keys:
                if a.bit_count() <= 2 + int(triangles):
                    h.addConstr(x[a] == per[a])
            if lock:
                h.addConstr(x[15] == T)
            logs = []
            for u, v in sorted({(15, 0), (15, 7), (keys[-1], 0), (keys[-1], 15)}):
                for sign in [1, -1]:
                    h.minimize(sign * (x[u] - x.get(v, 0)))
                    if h.getModelStatus() == hi.HighsModelStatus.kInfeasible:
                        assert lock or triangles
                        break
                    assert h.getModelStatus() == hi.HighsModelStatus.kOptimal
                    p = {a: h.val(x[a]) for a in keys}
                    assert defect(p) < 1e-8
                    logs.append(
                        [
                            u,
                            v,
                            sign,
                            round(sign * h.getObjectiveValue(), 11),
                            [round(z, 11) for z in p.values()],
                        ]
                    )
            trials.append([triangles, lock, logs])
        out.append(
            dict(
                n=n,
                hull=list(hull.values()),
                tour=list(per.values()),
                width=T,
                inside=inside,
                defects=[defect(per), defect(hull), defect(flat)],
                trials=trials,
            )
        )
    return dict(interior=interior, tests=out)
