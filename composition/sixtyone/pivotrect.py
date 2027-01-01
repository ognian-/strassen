"""Rational partial pivot rectangles with all six old pairs reweighted."""

from fractions import Fraction
from itertools import combinations, product

from sympy.polys.domains import ZZ
from sympy.polys.rings import ring

from ..fortyseven.common import past
from ..sixty.batchpivot import character, solve
from ..sixty.choicesbase import emit

R, a, b = ring("a,b", ZZ)
O = R.one


def family(k):
    if k == 3:
        P = [
            (0, 1, 1 + a, 1 - a, 2 * O),
            (2, 3, 1 + b, 1 - b, 2 * O),
            (4, 12, a * (a + b), -2 * a * b, a - b),
        ]
        Q = [
            (0, 4, a + 1, a - 1, 2 * a),
            (1, 3, a + b, b - a, 2 * a * b),
            (5, 15, a + b, b - a, 2 * a * b),
        ]
    else:
        z = (a - 1) ** 2 * b + a * a + 2 * a + 5
        P = [
            (0, 1, (a - 1) * (b + 1), (a + 1) * (b - 1), 2 * (a * b - 1)),
            (2, 6, a + 1, 1 - a, 2 * O),
            (7, 14, -(a + 1) * (a * b + a - b + 3), z, 2 * (a + 3) * (b + 1)),
        ]
        Q = [
            (0, 8, a * a * b + a * a + 4 * a + 3 * b + 7, -2 * (a + 1) * (b + 1), z),
            (2, 6, a + 1, -2 * O, a - 1),
            (11, 12, a * b - 1, b + 1, a + 1),
        ]
    for p, q in product(P, Q):
        assert read(p, q) == p[-1] * q[-1]
    return P, Q


def value(p, i):
    x, y, u, v, _ = p
    return u * character(x, i) + v * character(y, i)


def read(p, q):
    i, j, s, t, _ = q
    return s * value(p, i) + t * value(p, j)


def opposite(p):
    x, y, u, v, d = p
    return x, y, v, -u, d


def det(T):
    if len(T) == 1:
        return T[0][0]
    return sum(
        (-1) ** i * z * det([t[:i] + t[i + 1 :] for t in T[1:]])
        for i, z in enumerate(T[0])
    )


def residual(P, Q):
    return det([[read(opposite(p), opposite(q)) for q in Q] for p in P])


def primitive(f):
    if not f:
        return "0"
    g = f.primitive()[1]
    if g.LC < 0:
        g = -g
    return str(g).replace("**", "^").replace(" ", "")


def candidate(P, Q, axes, exclude=None):
    labels = [i for i in range(16) if i not in {j for p in P for j in p[:2]}]
    for i in labels:
        first = Q[0]
        p = (i, i, first[-1], R.zero, value(first, i))
        if p[-1]:
            yield p, [read(p, q) - p[-1] * q[-1] for q in Q]
    for x, y in combinations(labels, 2):
        if (x, y) == exclude:
            continue
        for i, j in axes:
            l, r = Q[i], Q[j]
            u = value(r, y) * l[-1] - value(l, y) * r[-1]
            v = value(l, x) * r[-1] - value(r, x) * l[-1]
            if not u or not v:
                continue
            g = u.gcd(v)
            u, v = u // g, v // g
            h = u * value(l, x) + v * value(l, y)
            if not h:
                continue
            g = h.gcd(l[-1])
            s = l[-1] // g
            p = x, y, u * s, v * s, h // g
            yield p, [read(p, q) - p[-1] * q[-1] for q in Q]


def restrictions(L):
    return {
        primitive(z) for i, j, u, v, w in L for z in ([u, v, w] if i != j else [u, w])
    } - {"1"}


def test(controls):
    cases = []
    for group, eq in controls:
        conditions = {primitive(f) for f in eq} - {"0"}
        avoid = restrictions(group)
        cases.append((2, tuple(sorted(conditions)), tuple(sorted(avoid))))
    unique = list(dict.fromkeys(cases))
    data = dict(zip(unique, solve(unique), strict=True))
    return [data[v] for v in cases]


def old(k):
    P, Q = family(k)
    x, y = (-5, Fraction(-1, 2)) if k == 2 else (2, 3)

    def ev(z):
        return sum(Fraction(int(c)) * x**i * y**j for (i, j), c in z.items())

    oldboard = past(60, "batchdistance")["partial"][k - 2]
    control = []
    for i, j, u, v, d in P + Q:
        z = ev(d)
        control.append([i, j, str(ev(u) / z), str(ev(v) / z)])
    assert control == oldboard["P"] + oldboard["Q"]
    return control


def two(reverse=False):
    P, Q = family(2)
    if reverse:
        P, Q = Q, P
    B = P + Q
    basis = residual(P, Q)
    choices = list(candidate(P, Q, list(combinations(range(3), 2))))
    groups = []
    for p, eq in choices:
        extended = [basis, *eq]
        if p[0] != p[1]:
            extended.extend(residual([*pair, p], Q) for pair in combinations(P, 2))
        groups.append(([*B, p], extended))
    checked = test(groups)
    live = [(i, r) for i, r in enumerate(checked) if r[0] >= 0]
    vertices = [[list(choices[i][0][:2]), r] for i, r in live]
    joins = [
        (i, j)
        for (i, _), (j, _) in combinations(live, 2)
        if not set(choices[i][0][:2]) & set(choices[j][0][:2])
    ]
    joint = test(
        [(groups[i][0] + groups[j][0], groups[i][1] + groups[j][1]) for i, j in joins]
    )
    kept = [
        (choices[i][0][:2], choices[j][0][:2], r)
        for (i, j), r in zip(joins, joint, strict=True)
        if r[0] >= 0
    ]
    return {
        "control": old(2),
        "equation": primitive(basis),
        "charts": len(groups),
        "viable": vertices,
        "pairs": len(joins),
        "surviving": kept,
    }


def three():
    P, Q = family(3)
    B = P + Q
    entries = [
        list(candidate(P, Q, [(1, 2)], (5, 15))),
        list(candidate(Q, P, [(0, 1)], (8, 12))),
    ]
    live = []
    initial = []
    for charts in entries:
        results = test([([*B, x], eq) for x, eq in charts])
        live.append([u for u, r in zip(charts, results, strict=True) if r[0] >= 0])
        initial.append(
            [[u[0][:2], r] for u, r in zip(charts, results, strict=True) if r[0] >= 0]
        )
    pairs = list(product(*live))
    rows = []
    for (p, e), (q, f) in pairs:
        constraints = e + f + [read(p, q) - p[-1] * q[-1]]
        rows.append((B + [p, q], constraints))
    basic = test(rows)
    extended = []
    for i, r in enumerate(basic):
        if r[0] < 0:
            continue
        (p, _), (q, _) = pairs[i]
        group, eq = rows[i]
        constraints = eq + ([residual([*P, p], [*Q, q])] if q[0] != q[1] else [])
        extended.append((i, (group, constraints)))
    checks = test([z for _, z in extended])

    def edge(i):
        return [v[0][:2] for v in pairs[i]]

    return {
        "control": old(3),
        "charts": list(map(len, entries)),
        "one": initial,
        "pairs": len(pairs),
        "crossed": [[edge(i), basic[i]] for i, r in extended],
        "surviving": [
            [edge(i), r]
            for (i, _), r in zip(extended, checks, strict=True)
            if r[0] >= 0
        ],
    }


def run():
    return {"two": two(), "three": three()}


if __name__ == "__main__":
    emit(run)
