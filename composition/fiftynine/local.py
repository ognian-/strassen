"""Finite certificates for local marks, odd gluing and two deadlines after a loss."""

from itertools import combinations, permutations, product
from math import gcd

from ..fiftyeight import geometryfeedback as alarm
from ..fiftyeight import geometryplaces as curve
from ._local_groups import normal_cells


def torus(p):
    units = [u for u in range(p * p) if u % p]

    def phase(u):
        return (1 - pow(u, p - 1, p * p)) // p % p

    for u, v in product(units, repeat=2):
        assert phase(u * v) == (phase(u) + phase(v)) % p
    assert all(phase(1 + p * i) == i for i in range(p))
    sizes = []
    for j in range(1, 2 * p + 1):
        m = {(j * phase(u)) % p for u in units}
        assert len(m) == p // gcd(j, p)
        sizes.append(len(m))
    recover = set()
    for i, u in product(range(p), units):
        # Exponents are in the p-th roots, marked at the new uniformizer.
        y = (i + phase(u)) % p
        assert (y - phase(u)) % p == i
        if not y:
            recover.add(i)
    assert len(recover) == p
    # In Sym^m the nilpotent sends y^k x^(m-k) to k times the k-1 vector.
    # Record dimensions of the two kernels within inertia invariants.
    powers = [[m, 0, 0] if m % p else [m, m + 1, 1] for m in range(1, 2 * p + 1)]
    return [p, len(units), sizes, sorted(recover), powers]


def gluing():
    levels = (13, 37)
    powers = {}
    for q in levels:
        powers[q] = next(
            z
            for a in range(2, q)
            if len(z := {pow(a, k, q): k for k in range(q - 1)}) == q - 1
        )
    rows = []
    for p in (61, 109):
        assert (
            p % 12 == 1
            and p % 5 in (1, 4)
            and all(p % u for u in range(2, int(p**0.5) + 1))
        )

        def trace(f, p=p):
            return -sum((pow(f(x), (p - 1) // 2, p) + 1) % p - 1 for x in range(p))

        a, b = trace(lambda x: x**3 - x), trace(lambda x: x**3 + 1)

        def roots(t, q, p=p):
            r = [x for x in range(1, q) if (x * x - t * x + p) % q == 0]
            if len(r) == 1:
                r *= 2
            assert len(r) == 2
            return [powers[q][x] for x in r]

        rows.append(
            [p, a, b, [[powers[q][p % q], roots(a, q), roots(b, q)] for q in levels]]
        )

    def determinant(x, y):
        return x[0] * y[1] - x[1] * y[0]

    minors = []
    for i in range(3):
        x, y = [[t[i][1] - t[i][0] if i else t[i] for t in a[3]] for a in rows]
        d = [determinant(x, [y[0], s * y[1]]) for s in ((1, -1) if i else (1,))]
        assert all(gcd(v, 6) == 1 for v in d)
        minors.append(d)
    samples = []
    for q in levels:
        B = pow(2, -1, q)
        L = (B, B, 1, -1)
        R = (1, B, 1, -B)
        S = (0, 1, 1, 0)
        D = (1, 0, 0, -1)
        I = (1, 0, 0, 1)

        def mul(x, y, q=q):
            a, b, c, d = x
            u, v, w, t = y
            return tuple(
                k % q
                for k in (a * u + b * w, a * v + b * t, c * u + d * w, c * v + d * t)
            )

        def det(x, q=q):
            a, b, c, d = x
            return (a * d - b * c) % q

        assert det(L) == q - 1 and mul(L, R) == I
        reps = []
        for u, v, w in product(range(2), repeat=3):
            X = mul(S if u else I, D if v else I)
            Y = mul(mul(L, X), R)
            s = (-1) ** w if q == 37 else 1
            Y = tuple(s * a % q for a in Y)
            assert bool(X[1]) == bool(u) and bool(Y[1]) == bool(v)
            assert det(X) == det(Y)
            assert mul(L, X) == mul(tuple(s * a % q for a in Y), L)
            reps.append([u, v, w, X, Y])
        samples.append([q, next(x for x in powers[q] if powers[q][x] == 1), L, reps])
    return {"counts": rows, "minors": minors, "transport": samples}


def allowed():
    # Admit precisely those extra purchases pulling back by the old
    # certified subgroup equality up to quarter turns.
    menu = curve.MENUS[0]
    standards = {}
    for tag, group in menu.items():
        t, G = curve.check_triplet([curve.MARKS[y][1] for y in group[0]])
        assert t == tag
        standards[tag] = (G, frozenset((-y % 4, x, c) for x, y, c in G))
    used = sorted(set("".join(p for L in menu.values() for p in L)))
    allowed = {}
    for names in combinations(used, 3):
        found = set()
        for seq in permutations(names):
            try:
                tag, G = curve.check_triplet([curve.MARKS[y][1] for y in seq])
            except AssertionError:
                break
            if G not in standards[tag]:
                break
            found.add(tag)
        else:
            assert len(found) == 1
            allowed["".join(names)] = next(iter(found))
    assert all(allowed[p] == t for t, G in menu.items() for p in G)
    return {p: t for p, t in allowed.items() if p not in menu[t]}


def extra():
    alt = allowed()
    m = curve.MENUS[0]
    types = sorted(m)
    flag = lambda group: sum(1 << types.index(t) for t in group)
    demand = flag(["O1", "O11"])
    cases = []
    best = None
    for k in (0, 1, len(alt)):
        for L in combinations(sorted(alt), k):
            cost = sum(curve.MARKS[x][0] for p in L for x in p)
            full = {t: m[t] + tuple(p for p in L if alt[p] == t) for t in m}
            panel = alarm.price(full)
            strict = [x for x, y in panel["strict"]]
            abc = next(
                row
                for row in panel["proper"]
                if row[:2] == [demand, demand + flag(["T"])]
            )
            if not strict:
                best = cost if best is None else min(cost, best)
            cases.append([cost, L, abc, strict])
    return {"extras": alt, "types": types, "best": best, "cases": cases}


def run(times, inputs):
    return {
        "torus": [torus(p) for p in (3, 5, 7, 11)],
        "gluing": gluing(),
        "cosets": normal_cells(),
        "marks": extra(),
        "joint": translated(),
        "signed": ledger(),
        "edited": weight(),
    }


def translated():
    # Coordinates on the old degree-one, -two and -three points.
    assert curve.mul((0, 0, 1), (0, 1, 0)) == (2, 1, 0)
    # A new cubic of type (0,0), checked in the same polynomial basis.
    t, y = next(
        (t, y)
        for t in product(range(17), repeat=3)
        if t[1:] != (0, 0)
        and curve.types(t) == (0, 0)
        and curve.power(curve.rhs(t), 1228) == (1, 0, 0)
        for y in product(range(17), repeat=3)
        if curve.power(y, 4) == curve.rhs(t)
    )
    records = []
    for menu, h in zip(curve.MENUS, ((0, 3, 1, 2), (0, 0, 1, 2)), strict=True):
        M = {
            s: curve.op(curve.MARKS[s][1], h)
            for L in menu.values()
            for word in L
            for s in word
        }
        for s, z in M.items():
            assert (z[3] + 2 * z[2]) % 4 == curve.MARKS[s][0]
        for x, z in product(M, repeat=2):
            assert curve.op(M[x], curve.gp(M[z], -1)) == curve.op(
                curve.MARKS[x][1], curve.gp(curve.MARKS[z][1], -1)
            )
        sensor = [s for s, z in M.items() if z == (0, 1, 1, 0)]
        assert len(sensor) == 1
        for erased in (*M, "R", "U", "Z"):
            assert all(any(erased not in p for p in L) for L in menu.values())
            assert {*sensor, "R"} - {erased} and set("UZ") - {erased}
        records.append([M, sensor, sum(curve.MARKS[s][0] for s in M) + 10])
    return {"cubic": [t, y], "new_marks": records}


def ledger():
    # Signed square 0->1->2->3->0 and 0->2. All heights zero except
    # the diagonal. A sign becomes visible at k=h+2 over the 2-adics.
    edges = [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)]
    result = []
    for k in (1, 2, 3):
        q = 2**k
        outputs = []
        for signs in range(32):
            row = []
            for loss in range(5):
                row.append(
                    any(
                        all(
                            i == loss
                            or (
                                (2 if i == 4 else 1)
                                * (x[b] - (-1) ** (signs >> i & 1) * x[a])
                            )
                            % q
                            == 0
                            for i, (a, b) in enumerate(edges)
                        )
                        for y in product(range(1, q, 2), repeat=3)
                        for x in [(1, *y)]
                    )
                )
            outputs.append(row)
        result.append([k, len({tuple(x) for x in outputs}), outputs])
    return result


def weight():
    # A pair of opposite edits to the positive polynomial. The ratio
    # (base 7 times singleton exponent) makes subtraction carry-free.
    u = (-3, -2, -1, 0, 1, 2)
    v = (-3, -2, -1, 1, 2, 3)

    def read(u, v):
        U = [7 * a - sum(u) for a in u]
        V = [7 * a - sum(v) for a in v]
        return [
            U[i] * V[j] - U[a] * V[b] - (u[i] - u[a]) * (v[j] - v[b])
            for (i, j), (a, b) in permutations(product(range(6), repeat=2), 2)
        ]

    x = read(u, v)
    # Encode the 6 x 6 bilinear array of the measured mixed difference.
    B = 128
    y = read([B**i for i in range(6)], [B ** (6 * j) for j in range(6)])
    return {
        "ordinary": len(set(x)),
        "coded": len(set(y)),
        "separation": min(b - a for a, b in zip(sorted(y), sorted(y)[1:])),
    }
