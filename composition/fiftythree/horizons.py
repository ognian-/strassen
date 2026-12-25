"""Exact observation prices, legal domains and chart transport at fixed k."""

from collections import Counter
from itertools import combinations, pairwise, product
from math import comb, isqrt

from ..campaign53_pilot import failures, fixture, letters, readings
from ..twentytwo import all_masks

INPUT = letters.replace("k", "")
OPERATORS = [(s, d) for s in INPUT for d in (-1, 1)]


def mask(q):
    return sum(int(bool(x)) << i for i, x in enumerate(q))


def legal(j):
    # Both k and the initial residuals are public. Fixed-width codes
    # are sent before the future word is disclosed.
    env = fixture(u=0, c=j)
    assert mask(readings(env)) == 80
    for s, d in OPERATORS:
        g = env | {s: env[s] + d}
        if g[s] < 0:
            yield None
            yield from [None] * 50
        else:
            yield g
            for t, e in OPERATORS:
                yield g | {t: g[t] + e} if g[t] + e >= 0 else None


def audit():
    # Keep one representative for each new distinction in each partition.
    bank = {}
    for j in range(32):
        for i, k in enumerate(legal(j)):
            bank.setdefault(i, []).append(None if k is None else readings(k))
    observed = {
        "domain": lambda q: 1,
        "mask": mask,
        "signs": lambda q: tuple((v > 0) - (v < 0) for v in q),
        "signed": tuple,
        "energy": lambda q: sum(v * v for v in q),
    }

    def block(column, p):
        groups = {}
        for j, q in enumerate(column):
            groups.setdefault(None if q is None else p(q), []).append(j)
        return list(groups.values())

    def combine(a, b):
        return sorted(
            [sorted(set(s) & set(t)) for s, t in product(a, b) if set(s) & set(t)]
        )

    def advice(U, public):
        return max(
            (sum(bool(set(s) & set(t)) for t in U) - 1).bit_length() for s in public
        )

    one = [list(range(32))]
    faces = [[0], list(range(1, 32))]
    bills = {}
    for key, p in observed.items():
        rows = []
        for h in (1, 2):
            B = one
            witnesses = []
            used = 0
            for i, column in bank.items():
                a, b = divmod(i, 51)
                if h == 1 and b:
                    continue
                used += 1
                C = combine(B, block(column, p))
                if C != B:
                    w = [OPERATORS[a]] + ([OPERATORS[b - 1]] if b else [])
                    witnesses.append([w, C])
                    B = C
            rows.append([used, B, advice(B, one), advice(B, faces), witnesses])
        bills[key] = rows
    assert [r[2] for r in bills["mask"]] == [1, 2]
    assert [r[2] for r in bills["signed"]] == [5, 5]
    assert all(
        (bank[51 * a][1] is None and bank[51 * a][2] is None)
        or mask(bank[51 * a][1]) == mask(bank[51 * a][2])
        for a in range(50)
    )
    cases = []
    for f in (16, 18):
        cases.append([failures(readings(fixture(f=g))) for g in (f, f + 1)])
    assert cases == [[[3, 5], [5]], [[3, 5], [3, 5]]]
    return bills, cases


def changes():
    # Forward differences, variable degree along physical input directions.
    def degrees(seq):
        ranks = [-1] * 14
        for r in range(13):
            for v in seq:
                for i, x in enumerate(v):
                    if x:
                        ranks[i] = r
            seq = [
                tuple(y - x for x, y in zip(u, v, strict=True))
                for u, v in pairwise(seq)
            ]
        assert all(not any(v) for v in seq)
        return ranks

    totals = []
    for j in (0, 1, 2, 31):
        g = fixture(c=j, u=0)
        rows = []
        for r in range(1, 4):
            hist = Counter()
            for u in combinations(INPUT, r):
                sample = [readings(g | {k: g[k] + s for k in u}) for s in range(14)]
                d = degrees(sample)
                hist[max(d)] += 1
            assert sum(hist.values()) == comb(25, r)
            assert max(hist) == 6 + 2 * r
            rows.append(sorted(hist.items()))
        totals.append([j, rows])
    return totals


def jet_bank():
    import sympy as sp

    from .. import jones_degree as jd
    from .atlas import cubic, quadratic, quartic

    t = sp.Symbol("t")
    env = dict(zip(jd.INPUTS, fixture(u=0, c=1).values(), strict=True))
    plane = jd.ORIGINAL[10].subs(
        {x: v for x, v in env.items() if x not in (jd.u, jd.c)}
    )
    assert sp.diff(plane, jd.u).subs(jd.u, 0) == -2 * jd.c
    E = plane**2 + (1 - jd.u**2) ** 2
    assert sp.diff(E, jd.u).subs(jd.u, 0) == 0
    assert sp.expand(sp.diff(E, jd.u, 2).subs(jd.u, 0)) == 8 * jd.c**2 - 4
    records = []
    for i, (g, F) in [(d, jd.lift(d)) for d in jd.COUNTS] + [
        ("quartic", quartic()),
        ("cubic", cubic()),
        ("quadratic", quadratic()),
    ]:
        for word in ("u", "du", "duy"):
            e = {s: v + (t if str(s) in word else 0) for s, v in env.items()}
            for s, z in g.items():
                e[s] = sp.expand(z.xreplace(e))
            z = sp.Poly(F[10].xreplace(e), t)
            assert z == sp.Poly(jd.ORIGINAL[10].xreplace(e), t)
            assert z.degree() == 6 + 2 * len(word)
            j = [int(z.nth(h)) for h in range(z.degree() + 1)]
            assert sum(j) == z.eval(1)
            records.append(
                [i, word, j, [int(sp.degree(e[s], t)) if e[s] != 0 else -1 for s in g]]
            )
    return records


def charts():
    # J=(xi,Q3,Q5). Both square conditions must hold separately.
    cases = []
    for e in [fixture(o=0), fixture(o=2111), fixture(o=2112), fixture(f=0)]:
        q = readings(e)
        A = 32 * (e["n"] + 1) ** 2 + 1
        B = e["e"] ** 3 * (e["e"] + 2) * (e["a"] + 1) ** 2 + 1
        f, o = (isqrt(A - q[2]), isqrt(B - q[4]))
        assert (f, o) == (e["f"], e["o"])
        assert readings(e | {"f": f, "o": o}) == q
        assert A == 289 and 2111**2 < B < 2112**2
        cases.append([f, o, q[2], q[4]])
    # The correction affects only Q5 on this line. Changing n gives a
    # non-straight path over the private Q3 section, with the other inputs held.
    N = 1 << 14
    S = 10**14
    lower = []
    for i in range(N + 1):
        m = 3 * N + i
        # sqrt(1+(32*(n+1))^2/(1+32*(n+1)^2))
        lower.append(isqrt(S * S * (N * N + 1056 * m * m) // (N * N + 32 * m * m)))
    Y = [isqrt((N * N + 32 * (3 * N + i) ** 2) * S * S) for i in range(N + 1)]
    polyline = sum(isqrt(S * S + max(y - x - 1, 0) ** 2) for x, y in pairwise(Y))
    a = max(polyline, sum(lower[:-1]))
    b = sum(lower[1:]) + N
    # endpoint chord sqrt(1+(sqrt(513)-17)^2)
    root = isqrt(513 * S * S)
    c = isqrt(S * S + (root - 17 * S) ** 2)
    h = isqrt(S * S + (root + 1 - 17 * S) ** 2) + 1
    assert h * N < a
    _, o, *_ = all_masks.params(32, 0, 0, 0)
    scale = [9, 14, -35, -(2 * o + 1)]
    for j, i in zip((1, 2, 3, 5), scale, strict=True):
        assert all_masks.residuals(1 << (j - 1))[j - 1] == i
    return {
        "cases": cases,
        "squareChecks": [[289, 4456449], [289, o**2]],
        "displacements": scale,
        "chord": [c, h, S],
        "transport": [a, b, S * N],
        "scaledVertical2": [(1000 * t) ** 2 for t in scale],
    }


def run(times, inputs):
    observations, cases = audit()
    return {
        "readings": observations,
        "pair": cases,
        "jets": jet_bank(),
        "orders": changes(),
        "charts": charts(),
    }
