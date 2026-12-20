"""One realization and pooled rank for three actual families of observation matrices."""

import json
from collections import Counter
from fractions import Fraction
from itertools import combinations

from .comparisons import batch, intervene, population, rows
from .compiler import library
from .marks import companion


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def echelon(a):
    piv = {}
    for i, row in enumerate(a):
        x = list(map(Fraction, row))
        for j, (_, v) in sorted(piv.items()):
            if x[j]:
                x = [w - x[j] * u for w, u in zip(x, v)]
        if any(x):
            j = next(k for k, t in enumerate(x) if t)
            piv[j] = i, [v / x[j] for v in x]
    return piv


def rank(a):
    # Integer elimination for the repeated small intersections.
    piv = {}
    for v in a:
        x = v
        for i, row in sorted(piv.items()):
            if x[i]:
                x = [row[i] * a - x[i] * b for a, b in zip(x, row)]
        if any(x):
            piv[next(i for i, s in enumerate(x) if s)] = x
        if len(piv) == len(v):
            break
    return len(piv)


def certificate(a):
    piv = echelon(a)
    coords = list(piv)
    selected = [i for i, _ in piv.values()]
    values = list(range(1, len(a[0]) + 1))
    y = [dot(v, values) for v in a]
    # Recover a section with free coordinates zero, then replay
    # all observations including the rows omitted from the minor.
    sol = [Fraction(0)] * len(values)
    elim = echelon([row + [v] for row, v in zip(a, y)])
    for j, (_, aug) in sorted(elim.items(), reverse=True):
        sol[j] = aug[-1] - dot(aug[:-1], sol)
    assert [dot(v, sol) for v in a] == y
    assert rank([[a[i][k] for k in coords] for i in selected]) == len(piv)
    norm = sum(dot(x, x) for x in a)
    den = sum(dot(x, y) ** 2 for x in a for y in a)
    bound = Fraction(norm * norm, den) if den else Fraction(0)
    assert bound <= len(piv)
    return [selected, coords, str(bound), list(map(str, sol)), y]


def features(inputs):
    q, v = population(22182, 16)
    g, r = rows(intervene(batch(q + v), 2, 2))

    # One legal tuple, four possible first tests. A column is the
    # realized signed change when that root exchanges with another.
    def paid(u, f, i, k):
        return int(bool(u >> i & 1 or (not f >> i & 1 and u >> k & 1)))

    jones = []
    for f, z in r:
        bill = [(u, sum(z[i] for i in ids)) for u, ids in g]
        jones.append(
            [
                [sum(c * (paid(u, f, i, k) - paid(u, f, k, i)) for u, c in bill) for k in range(14)]
                for i in [0, 4, 7, 10]
            ]
        )
    marks = json.loads((inputs / "marks.json").read_text())["cases"]
    t = max(marks, key=lambda x: x["count"])
    shape = t["shape"]
    mat = [
        [[companion(x, shape, shape.index(4)) >> i & 1 for i in range(6)] for x in recipe]
        for recipe in t["recipes"]
    ]
    # For each signed host collect the coefficient products at matching
    # input cells. Rows are indexed by the common inner coordinate.
    hosts, _ = library()

    def matrix(host):
        return [
            [
                sum(
                    a[(i // 3) * 3 + k] * b[3 * k + i % 3] * (j + 1) * c[i]
                    for j, (a, b, c) in enumerate(host)
                )
                for i in range(9)
            ]
            for k in range(3)
        ]

    return dict(jones=jones, marks=mat, compiler=list(map(matrix, hosts)))


def intersection(a, b):
    return rank(a) + rank(b) - rank(a + b)


def experiment(panel):
    certs = list(map(certificate, panel))
    r = [len(t[0]) for t in certs]
    n = len(panel[0][0])
    short = [[x[: n // 2] for x in a] for a in panel]
    ranks2 = list(map(rank, short))
    pairs = Counter()
    example = None
    for i, j in combinations(range(len(panel)), 2):
        x, y = (
            r[i] + r[j] - rank(panel[i] + panel[j]),
            ranks2[i] + ranks2[j] - rank(short[i] + short[j]),
        )
        pairs[x, y] += 1
        if y > x and not example:
            example = [i, j, x, y]
    # Couple two draws. Both sides remain uniform over the exact same
    # list. Recover each cross Gram matrix entry from polarization.
    coupling = []
    for shift in [0, 1, len(panel) // 2]:
        pooled = Counter()
        ranks = []
        for t, a in enumerate(panel):
            b = panel[(t + shift) % len(panel)]
            plus = [[x + y for x, y in zip(u, v)] for u, v in zip(a, b)]
            ranks.append(rank(plus))
            for j, (u, v) in enumerate(zip(a, b)):
                for i, w in enumerate(a):
                    h = [x + y for x, y in zip(w, v)]
                    c = (dot(h, h) - dot(w, w) - dot(v, v)) // 2
                    assert c == dot(w, v)
                    pooled[i, j] += c
        coupling.append(
            [
                shift,
                sorted(Counter(ranks).items()),
                [pooled[i, j] for i in range(len(a)) for j in range(len(a))],
            ]
        )
    best = r.index(max(r))
    stack = sum(panel, [])
    pool = rank(stack)
    # Select the actual independent rows, recording their source host.
    selected = [divmod(i, len(panel[0])) for i, _ in echelon(stack).values()]
    assert rank([panel[i][j] for i, j in selected]) == pool
    return dict(
        samples=len(panel),
        ranks=r,
        pooled=pool,
        selected=selected,
        best=best,
        certificate=certs[best],
        bounds=[c[2] for c in certs],
        intersections=sorted(pairs.items()),
        example=example,
        coupled=coupling,
    )


def run(times, inputs):
    return {name: experiment(p) for name, p in features(inputs).items()}
