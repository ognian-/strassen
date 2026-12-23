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

                def coeff(v):
                    return (v[0] + v[3], v[1], v[2])

                def value(v, p):
                    return v[0] * (1 - sum(p)) + v[1] * p[0] + v[2] * p[1]

                def clip(vertices, h):
                    new = []
                    for i, p in enumerate(vertices):
                        q = vertices[i - 1]
                        a, b = value(h, p), value(h, q)
                        if (a < 0 < b) or (a > 0 > b):
                            new.append(
                                tuple((a * v - b * u) / (a - b) for u, v in zip(p, q))
                            )
                        if a >= 0:
                            new.append(p)
                    return list(dict.fromkeys(new))

                def add(a, b):
                    return tuple(x + y for x, y in zip(a, b))

                def sub(a, b):
                    return tuple(x - y for x, y in zip(a, b))

                options = [{} for _ in range(3)]
                for v in dp:
                    a, b = coeff(v[:4]), coeff(v[4:])
                    for f, t in zip(options, [a, b, add(a, b)]):
                        f.setdefault(t, dp[v])
                cells = []

                def intersect(P, forms):
                    if len(forms) == 3:
                        a, b, c = forms
                        h = sub(c, add(a, b))
                        vals = [value(h, p) for p in P]
                        assert min(vals) >= 0
                        cells.append(
                            [
                                forms,
                                [t[v] for t, v in zip(options, forms)],
                                h,
                                [
                                    [str(x), str(y), str(z)]
                                    for (x, y), z in zip(P, vals)
                                ],
                            ]
                        )
                        return
                    bank = options[len(forms)]
                    for v in bank:
                        W = P
                        for q in bank:
                            W = clip(W, sub(q, v))
                            if not W:
                                break
                        if W:
                            intersect(W, forms + [v])

                intersect([(F(0), F(0)), (F(1), F(0)), (F(0), F(1))], [])
                rows.append([G, H, strict, len(dp), cells])
        log[mode] = rows
    return log
