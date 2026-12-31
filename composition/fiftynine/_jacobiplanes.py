"""Finite Heisenberg corners in coordinates e1,e2,f1,f2. No floating point."""

from collections import Counter
from itertools import combinations, product

ZERO = (0, 0, 0, 0)
STD = tuple(tuple(int(i == j) for j in range(4)) for i in range(4))
E, F, P, Q = STD


def omega(x, y):
    a, b, c, d = x
    e, f, g, h = y
    return (a * g + b * h - c * e - d * f) % 3


def add(x, y):
    return tuple((a + b) % 3 for a, b in zip(x, y, strict=True))


def neg(x):
    return tuple(-a % 3 for a in x)


def action(x, g):
    return tuple(
        sum(a * b for a, b in zip(x, row, strict=True)) % 3
        for row in zip(*g, strict=True)
    )


def generators():
    # Columns of the seven matrices in the Theory 194 enumeration.
    return [
        (neg(P), neg(Q), E, F),
        (E, F, add(P, E), Q),
        (E, F, P, add(Q, F)),
        (E, F, add(P, F), add(Q, E)),
        (E, add(F, E), add(P, neg(Q)), Q),
        (F, E, Q, P),
        (neg(E), F, neg(P), Q),
    ]


def sign(t):
    assert t % 3
    return 1 if t % 3 == 1 else -1


def planes():
    vectors = list(product(range(3), repeat=4))[1:]
    seen = set()
    for a, b in combinations(vectors, 2):
        if not omega(a, b) and neg(a) != b:
            seen.add(frozenset(action(z, (a, b)) for z in product(range(3), repeat=2)))
    assert len(seen) == 40
    return sorted(seen, key=sorted)


def det(u, v):
    return (u[0] * v[1] - u[1] * v[0]) % 3


def oriented(L):
    a = min(L - {ZERO})
    b = min(L - {ZERO, a, neg(a)})
    return (a, b), {action(z, (a, b)): z for z in product(range(3), repeat=2)}


def correction(L, M, data):
    if L == M:
        return 0, 1
    (a, b), left = data[L]
    (c, d), right = data[M]
    common = L & M
    if len(common) == 1:
        return 2, sign(omega(a, c) * omega(b, d) - omega(b, c) * omega(a, d))
    assert len(common) == 3
    t = min(common - {ZERO})
    u, v = min(L - common), min(M - common)
    return 1, sign(det(left[t], left[u]) * det(right[t], right[v]) * omega(u, v))


def exact():
    lags = planes()
    data = {L: oriented(L) for L in lags}
    opts = {(L, M): correction(L, M, data) for L, M in product(lags, repeat=2)}
    incidence = {x: [] for x in product(range(3), repeat=4)}
    for j, L in enumerate(lags):
        for x in L:
            incidence[x].append(j)
    cases, totals, raw, witnesses = Counter(), Counter(), Counter(), {}
    for i, L in enumerate(lags):
        for j, M in enumerate(lags):
            d, s = opts[L, M]
            hist = [[0] * 3 for _ in lags]
            for a, b in product(L, M):
                h = 2 * omega(a, b) % 3
                for m in incidence[add(a, b)]:  # every N is closed under negation
                    hist[m][h] += 1
            for m, N in enumerate(lags):
                e, t = opts[M, N]
                f, u = opts[L, N]
                n0, n1, n2 = hist[m]
                # 2 sum psi = A + B G with G=1+2*zeta^2 and G^2=-3.
                A, B = 2 * n0 - n1 - n2, n2 - n1
                exp = d + e - f
                assert exp >= 0
                expected = 18 * len(L & N) * u
                for h in (1, -1):
                    a, b = A, h * B
                    for _ in range(exp):
                        a, b = -3 * h * b, h * a
                    assert (s * t * a, b) == (expected, 0)
                key = d, e, f
                cases[key] += 1
                sign0 = s * t * u
                raw[(exp, sign0)] += 1
                totals["bare"] += A == 18 * len(L & N) and B == 0
                totals["without_sign"] += sign0 == 1
                totals["without_gauss"] += exp == 0
                if key == (2, 2, 2):
                    witnesses.setdefault(sign0, [i, j, m, hist[m]])
    assert len(witnesses) == 2 and sum(cases.values()) == 40**3
    changes = []
    for g in generators():
        assert all(
            omega(action(x, g), action(y, g)) == omega(x, y)
            for x, y in product(STD, repeat=2)
        )
        perm, orient = {}, {}
        for L in lags:
            T = frozenset(action(x, g) for x in L)
            perm[L] = T
            coord = data[T][1]
            orient[L] = sign(det(*(coord[action(x, g)] for x in data[L][0])))
        raw_bad = gauge_bad = 0

        def gauge(L):
            return -1 if L == lags[0] else 1

        for L, M in product(lags, repeat=2):
            d, s = opts[L, M]
            f, t = opts[perm[L], perm[M]]
            a = orient[L] * orient[M]
            assert d == f and t == s * a
            raw_bad += t != s
            gauge_bad += t * gauge(perm[L]) * gauge(perm[M]) != s * a * gauge(
                L
            ) * gauge(M)
        changes.append([sum(x == -1 for x in orient.values()), raw_bad, gauge_bad])
    assert sum(r[2] for r in changes) > 0
    return {
        "pairs": sorted(Counter(opts.values()).items()),
        "triangles": sorted(cases.items()),
        "scalars": sorted(raw.items()),
        "no_correction": dict(totals),
        "all_transverse": sorted(witnesses.items()),
        "generators": changes,
        "flags": flag_test(),
    }


def flag_test():
    """Enumerate g in the isotropic flag stabilizer in Sp4(F3)."""
    table = Counter()
    direct = Counter()
    representatives = {}
    for a, b, d in product((1, 2), range(3), (1, 2)):
        # g = diag(A,A^-T) times upper symmetric shear.
        columns = [(a, 0, 0, 0), (b, d, 0, 0), (0, 0, a, -a * b * d % 3), (0, 0, 0, d)]
        for x, y, z in product(range(3), repeat=3):
            g = [
                columns[0],
                columns[1],
                action((x, y, 1, 0), columns),
                action((y, z, 0, 1), columns),
            ]
            assert all(
                omega(g[i], g[j]) == omega(STD[i], STD[j])
                for i, j in product(range(4), repeat=2)
            )
            line, quotient = sign(g[0][0]), sign(g[1][1])
            flat = sign(det(g[0], g[1]))
            assert flat == line * quotient
            # Restrict the parabolic monomial model to invariants under
            # translations by e1. Compare all remaining cosets with rank one.
            for j in range(3):
                u = action((0, 0, 0, j), g)
                # (u1,u2,v1,v2) = l + v, e_L W(u) = psi(-<l,v>/2)e_L W(v).
                assert u[2] == 0 and u[3] == j * d % 3
                assert -2 * (u[0] * u[2] + u[1] * u[3]) % 3 == -2 * z * j * j % 3
            table[line, quotient, flat] += 1
            direct[flat] += 1
            representatives.setdefault((line, quotient), g)
    assert sum(table.values()) == 324 and direct[-1] == 162
    return {
        "cases": sorted(table.items()),
        "witnesses": sorted(representatives.items()),
    }
