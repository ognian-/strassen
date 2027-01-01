"""Finite witnesses for the signed geometry comparisons in LXII."""

import json
from collections import Counter
from itertools import combinations, permutations, product
from math import gcd, isqrt, lcm, perm, prod
from pathlib import Path

from ._write import emit


def cm(d, c):
    arms = ((1, 1, -2), (-1, c, 1 - c), (-1, -c, 1 + c), (2, c - 1, -1 - c))
    rows = []
    for i in range(1, d):
        S = [sum(x * i % d for x in tri) for tri in arms]
        assert sorted(S) == [d, d, 2 * d, 2 * d]
        rows.append("".join("+" if s == d else "-" for s in S))
    stabilizers = [
        sum(
            all(rows[(i * k) % d - 1][j] == rows[i - 1][j] for i in range(1, d))
            for k in range(1, d)
        )
        for j in range(4)
    ]
    cancellations = [
        (i + 1, j + 1)
        for i, j in combinations(range(4), 2)
        if all(r[i] != r[j] for r in rows)
    ]
    return {
        "first_rows": rows[: d // 2],
        "stabilizers": stabilizers,
        "cancellations": cancellations,
        "projected_pairing": d * d,
    }


def orders(n):
    """Fixed order list for the explicit palette test after the first moment fails."""
    a = list(range(n))
    yield tuple(a)
    k = 1
    for _ in range(63):
        for i in range(n - 1, 0, -1):
            k = k * 48271 % 2147483647
            j = k % (i + 1)
            a[i], a[j] = a[j], a[i]
        yield tuple(a)


def palette(d):
    n = d - 4
    denom = perm(n, 4)
    failures = Counter()
    witness = None
    worst = 0
    # Sorting capacities loses nothing since every ordered normalized target occurs.
    params = []
    for a in range(n + 1):
        for b in range(min(n - a, a) + 1):
            for c in range(min(n - a - b, b) + 1):
                p = (a, b, c, n - a - b - c)
                if p[3] > c:
                    continue
                weights = [prod(p[:i] + p[i + 1 :]) * (n - 3) for i in range(4)] + [
                    prod(p)
                ]
                params.append((p, weights))
    copies = 0
    trial_orders = list(orders(n))
    for u, v in permutations(range(2, d), 2):
        X = (0, 1, u, v)
        unused = [i for i in range(d) if i not in X]
        counts = [0] * 5
        masks = []
        for k, r in product(range(1, d), range(d)):
            if (k, r) == (1, 0):
                continue
            mask = 0
            fixed = 4
            for i, x in enumerate(X):
                y = (k * x + r) % d
                if y == x:
                    fixed = i
                elif y in X:
                    break
                else:
                    mask |= 1 << (4 * y + i)
            else:
                counts[fixed] += 1
                masks.append(mask)
        for p, w in params:
            copies += 1
            num = sum(x * y for x, y in zip(counts, w))
            if num > worst:
                worst = num
                witness = (X, p, counts)
            if num >= denom:
                # The moving labels of every unwanted affine copy form a bit mask.
                # A purchase survives if its mask contains no such mask.
                alloc = [i for i, h in enumerate(p) for _ in range(h)]
                for t, order in enumerate(trial_orders, 1):
                    box = sum(
                        1 << (4 * unused[idx] + i) for idx, i in zip(order, alloc)
                    )
                    if all((box & m) != m for m in masks):
                        failures[t] += 1
                        break
                else:
                    raise AssertionError((d, X, p))
    return {
        "expectation": [worst, denom],
        "example": witness,
        "normalized_tests": copies,
        "explicit_orders": sorted(failures.items()),
        "sharp_price": d - 3,
    }


def multiply(A, B):
    return [tuple(sum(x * y for x, y in zip(a, b)) % 3 for b in B) for a in A]


def syndromes(D, E):
    cols = list(zip(*D))
    assert all(not sum(r) % 3 for r in D)
    assert not any(any(r) for r in multiply(D, D))
    words = list(multiply(product(range(3), repeat=5), cols))
    opposite = list(multiply(product(range(3), repeat=5), list(zip(*E))))
    by_syndrome = dict(zip(multiply(opposite, D), opposite))
    assert len(by_syndrome) == len({w[:5] for w in words}) == 243
    assert {w[1:] + w[:1] for w in words} == set(words)
    blocks = {
        tuple(i for i, t in enumerate(w) if not t) for w in words if w.count(0) == 5
    }
    assert len(blocks) == 66

    def norm(x):
        return min(tuple(y % 3 for y in x), tuple(-y % 3 for y in x))

    single = {norm(x): j for j, x in enumerate(cols)}
    diff = {
        norm(tuple(l[i] - l[j] for l in D)): (i, j)
        for i, j in combinations(range(11), 2)
    }
    pair = {
        norm(tuple(l[i] + l[j] for l in D)): (i, j)
        for i, j in combinations(range(11), 2)
    }
    points = set(single) | set(diff) | set(pair)
    assert len(points) == 121
    lines = set()
    for x, y in combinations(points, 2):
        lines.add(
            tuple(
                sorted(
                    (
                        x,
                        y,
                        norm(tuple(i + j for i, j in zip(x, y))),
                        norm(tuple(i - j for i, j in zip(x, y))),
                    )
                )
            )
        )
    dist = Counter(sum(t in diff for t in line) for line in lines)
    assert sum(dist.values()) == 1210
    instructions = set()
    for line in lines:
        if any(t in diff for t in line):
            continue
        (i,) = [single[t] for t in line if t in single]
        pairs = [pair[t] for t in line if t in pair]
        labels = {k for z in pairs for k in z}
        assert (
            i not in labels
            and len(labels) == 6
            and tuple(sorted(set(range(11)) - labels)) in blocks
        )
        instructions.update((i, *x) for x in pairs)
    i, j, k = min(instructions)
    p = tuple((a + b) % 3 for a, b in zip(cols[j], cols[k]))
    B = {
        tuple((a * x + b * y) % 3 for x, y in zip(cols[i], p))
        for a, b in product(range(3), repeat=2)
    }
    stream = tuple((x + y) % 3 for x, y in zip(words[-1], by_syndrome[p]))

    def trials(w):
        yield w
        for h, t in enumerate(w):
            if t:
                yield w[:h] + (3 - t,) + w[h + 1 :]

    for bad in trials(stream):
        answers = [
            w for w in trials(bad) if sum(w) % 3 == 0 and multiply([w], D)[0] in B
        ]
        assert answers == [stream]

    # Every pair of hidden starts admits an ambiguity even up to rotation.
    examples = []
    for i, j in combinations(range(11), 2):
        e = by_syndrome[tuple(-x % 3 for x in cols[i])]
        candidates = [
            tuple((x + y) % 3 for x, y in zip(w, e))
            for w in words
            if (w[i] + e[i]) % 3 == 1 and (w[j] + e[j]) % 3 == 2
        ]
        assert len(candidates) == 27
        for w in candidates:
            z = tuple((-x if h in (i, j) else x) % 3 for h, x in enumerate(w))
            if all(w[h:] + w[:h] != z for h in range(11)):
                assert multiply([z], D)[0] == tuple(-x % 3 for x in cols[j])
                examples.append((i, j, w, z))
                break
    assert len(examples) == 55
    return {
        "forbidden": sorted(dist.items()),
        "safe_instructions": len(instructions),
        "calibration": min(instructions),
        "stream": stream,
        "hidden_pairs": len(examples),
        "first_alias": examples[0],
    }, instructions


def point_checks():
    """Recover an actual signed Theory 150 measurement, with integral readback."""
    parameters = list(product(range(1, 7), range(1, 7), range(6)))
    coeff = [(3 * a + 5 * b + r * r) % 11 - 5 for a, b, r in parameters]
    points = list(product(range(7), repeat=3))

    def column(a, b, r):
        return [7 * int((x + a * y + b * z) % 7 == r) - 1 for x, y, z in points]

    A = [column(*p) for p in parameters]
    word = [sum(x * y for x, y in zip(row, coeff)) for row in zip(*A)]
    site = next(i for i, x in enumerate(word) if x)
    word[site] *= -1
    bad = []
    for h in range(3):
        sums = Counter()
        for p, w in zip(points, word):
            mask = p[:h] + p[h + 1 :]
            sums[mask] += w
        (key,) = [k for k, s in sums.items() if s]
        bad.append({i for i, p in enumerate(points) if p[:h] + p[h + 1 :] == key})
    (loc,) = set.intersection(*bad)
    assert loc == site
    word[loc] *= -1
    g = [sum(x * y for x, y in zip(col, word)) for col in A]
    assert all(
        2401 * c == g[j] + sum(g[j // 6 * 6 : j // 6 * 6 + 6])
        for j, c in enumerate(coeff)
    )
    return {
        "words": len(points),
        "coefficients": len(coeff),
        "site": points[loc],
        "recovered": word[loc],
    }


def boundary():
    labels = []
    for n in (1, 3, 5, 7):
        for i, j in product(range(1, 8), repeat=2):
            if (i + j + 2 * n) % 8 == 0:
                labels.append((i, j, 2 * n % 8, -n % 8, -n % 8, 2 * n % 8))
    assert len(set(labels)) == 24
    local = {p[2:] for p in labels}
    exponents = sorted((4 + sum(r)) % 8 for r in local)
    assert exponents == [2, 2, 6, 6]
    components = [4, 4, 2, 2, 2, 2]
    assert sum(components) == 16 and 6 * 3 + 8 - 6 + 1 == 21
    count = 0
    for p, q in product(range(-4, 5), repeat=2):
        N = p * p + q * q
        if not N:
            continue
        a, b, c, d = q - p, p + q, p + q, p - q
        assert a * d - b * c == -2 * N
        squares = []
        for deg in components:
            numerator = -8 * (-12) * deg * 16 * (a * a + b * b + c * c + d * d)
            assert numerator % 16 == 0
            squares.append(numerator // 16)
        assert sum(squares) == 6144 * N and sum(squares[2:]) == 3072 * N
        count += 1
    return {
        "rank": len(labels),
        "local": sorted(local),
        "local_exponents": exponents,
        "main_rank": len(labels) - 4 * len(local),
        "genus": 21,
        "degrees": components,
        "exceptional_unit": 768,
        "signed_checks": count,
    }


def gluing(d, e):
    g = gcd(d, e)
    L = lcm(d, e)
    R = [
        [
            int(i % 2 == 0 and j % 2 == 0) - (d // 4) * (i == 0) - (e // 4) * (j == 0)
            for j in range(e)
        ]
        for i in range(d)
    ]
    M = [[0] * e for _ in range(d)]
    for k in range(g):
        for h in range(1, L):
            i, j = (k + h) % d, h % e
            M[i][j] = R[i][j] - M[i - 1][j - 1]
    assert all(
        M[i][j] + M[i - 1][j - 1] == R[i][j] for i, j in product(range(d), range(e))
    )
    F = [[M[i][j] - M[i - 2][j - 2] for j in range(e)] for i in range(d)]
    assert all(
        F[i][j] + F[0][0] == F[i][0] + F[0][j] for i, j in product(range(d), range(e))
    )
    defect = sum(k * (-1) ** k for k in range(g)) % g
    assert defect == g // 2
    return M, defect


def kummer():
    D = 2**17
    assert D * D > 2 * 25000**2
    samples = []
    for m in (1, 2, 100, 92682, 10**6, 10**40):
        n = (isqrt(8 * m * m) // D + 1) // 2
        diff = abs(2 * m * m - D * D * n * n)
        assert diff >= 1 and m > n and 2 * m * m < (D * (m - n)) ** 2
        samples.append((m, n, diff))
    return {"D": D, "samples": samples}


def reduction():
    """Check all smooth affine U and both markings over F_25, with s^2=3."""

    def c(n):
        return (n % 5, 0)

    def add(x, y):
        return ((x[0] + y[0]) % 5, (x[1] + y[1]) % 5)

    def mul(*args):
        a, b = 1, 0
        for u, v in args:
            a, b = (a * u + 3 * b * v) % 5, (a * v + b * u) % 5
        return a, b

    def power(x, n):
        return mul(*([x] * n))

    def neg(x):
        return mul(c(-1), x)

    def inv(x):
        assert x != c(0)
        return power(x, 23)

    def conjugate(x):
        return power(x, 5)

    field = list(product(range(5), repeat=2))
    s = (0, 1)
    delta = mul(c(2), s)
    zeta = mul(add(c(-1), delta), inv(c(2)))
    kappa, rho = c(1728), c(-12)
    beta, eta = mul(c(72), inv(s)), mul(c(72), inv(delta))
    assert power(beta, 2) == kappa and power(eta, 2) == power(rho, 3) == neg(kappa)
    assert conjugate(zeta) == power(zeta, 2) != zeta
    assert c(3**3) == c(2)
    roots = [x for x in field if power(x, 3) == mul(c(3), x)]
    labels = {(x, mul(x, power(zeta, j))) for x in roots for j in (1, 2)}
    assert len(labels) == 5
    torsion = [r for r in field if power(r, 6) == c(1)]
    assert len(torsion) == 6
    for r in torsion:
        x = mul(rho, inv(power(r, 2)))
        assert conjugate(x) == mul(rho, power(r, 2)) and power(x, 3) == neg(kappa)

    def half(u):
        x = add(u, c(1))
        return mul(u, x), mul(s, u, x, x, add(u, c(3)))

    def chord(point, other, expected):
        x, y = point
        z, w = other
        slope = mul(add(w, neg(y)), inv(add(z, neg(x))))
        assert slope == expected
        X = add(power(slope, 2), neg(add(x, z)))
        return X, add(mul(slope, add(x, neg(X))), neg(y))

    def sections(u):
        v = add(power(u, 2), c(-1))
        P = mul(rho, v), mul(beta, v, v)
        Q = mul(rho, power(u, 4), v), mul(eta, u, power(v, 4))
        h = half(u)
        i, j = half(neg(u))
        for x, y in (P, Q, h):
            assert power(y, 2) == add(power(x, 3), mul(kappa, u, u, power(v, 3)))
        assert chord(h, (i, j), mul(c(3), s)) == P
        assert chord(h, (i, neg(j)), mul(s, add(power(u, 3), mul(c(2), u)))) == Q
        for z, y in labels:
            if z == c(0):
                assert y == c(0)
                continue
            x = mul(c(-12), v, y, inv(z))
            y1 = mul(c(72), v, v, inv(z))
            assert x in [mul(power(zeta, j), P[0]) for j in (1, 2)]
            assert y1 in (P[1], neg(P[1]))
        return P, Q

    good = [u for u in field if u not in (c(0), c(1), c(-1))]
    for u in good:
        P, Q = sections(u)
        k = sections(neg(conjugate(u)))
        assert tuple((conjugate(x), conjugate(y)) for x, y in k) == (
            (P[0], neg(P[1])),
            Q,
        )
        yp = sections(conjugate(u))
        assert tuple((conjugate(x), neg(conjugate(y))) for x, y in yp) == (P, Q)
    return {
        "roots": roots,
        "labels": len(labels),
        "torsion_tests": len(torsion),
        "smooth_affine_tests": len(good),
        "fixed_gram_times_three": {"K": [[6, 3], [3, 4]], "Yprime": [[2, 1], [1, 3]]},
    }


def moving_graphs():
    """Signed graphs on the moving quartic K3. All values are Gaussian integers."""
    graphs = {
        (a, b, (c + j) % 4): coeff
        for a, b, c, coeff in [(0, 0, 0, 1), (1, 0, 1, -1), (0, 1, 1, -1), (3, 3, 1, 1)]
        for j in (0, 2)
    }
    assert len(graphs) == 8 and sum(graphs.values()) == 0
    labels = [q for q in product((1, 2, 3), repeat=3) if sum(q) % 4]
    target = (2, 2, 2)
    roots = ((1, 0), (0, 1), (-1, 0), (0, -1))

    def dot(g, a):
        return sum(x * y for x, y in zip(g, a)) % 4

    def evaluate(weights, a):
        return tuple(
            sum(w * roots[dot(g, a)][k] for g, w in weights.items()) for k in (0, 1)
        )

    for q in labels:
        assert evaluate(graphs, q) == (-4 * int(q == target), 0)
    weights = {g: -((-1) ** sum(g)) * c for g, c in graphs.items()}
    cols = [m for m in product((0, 1), repeat=3) if sum(m) in (1, 2)]
    for m, n in product(cols, repeat=2):
        assert evaluate(weights, tuple(x - y for x, y in zip(m, n))) == (
            4 * int(m == n),
            0,
        )

    def moment(g):
        u = sum(g)
        return (
            2
            + 2 * sum(roots[x][0] for x in g)
            + 2 * sum(roots[(g[i] - g[i - 1]) % 4][0] for i in range(3))
            - roots[u % 4][0]
            + sum(roots[(u - 2 * x) % 4][0] for x in g)
        )

    frequencies = Counter()
    for g in product(range(4), repeat=3):
        size = 1 if all(x % 2 == 0 for x in g) else 2
        assert (size * moment(g)) % 16 == 0
        frequencies[moment(g)] += 1
    assert sum(w * moment(g) for g, w in weights.items()) == 8
    return {
        "terms": sorted(graphs.items()),
        "primitive": len(labels),
        "positive_sites": sum(w > 0 for w in weights.values()),
        "moment": sorted(frequencies.items()),
    }


def run():
    archive = (
        Path(__file__).resolve().parents[2] / "artifacts/campaign61/orbit_repairs.json"
    )
    data = json.loads(archive.read_text())
    D, E = (data[s]["rows"] for s in ("left", "right"))
    left, A = syndromes(D, E)
    right, B = syndromes(E, D)
    assert len(A) == len(B) == 165 and not A & B
    return {
        "cm": {
            f"{d}_{c}": cm(d, c)
            for d, c in [(11, 3), (13, 5), (13, 3), (13, 2), (17, 3)]
        },
        "palettes": {str(d): palette(d) for d in (11, 13, 17)},
        "signs": {"left": left, "right": right, "common": len(A & B)},
        "points": point_checks(),
        "gluing": {
            "defects": [
                [gluing(d, e)[1] for e in range(4, 21, 4)] for d in range(4, 21, 4)
            ],
            "example": gluing(4, 4)[0],
        },
        "boundary": boundary(),
        "reduction": reduction(),
        "moving_graphs": moving_graphs(),
        "kummer": kummer(),
    }


if __name__ == "__main__":
    emit(run)
