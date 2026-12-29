"""Move a shared coordinate between actual edge layers. Count short diagram failures."""

from collections import Counter
from itertools import combinations, combinations_with_replacement, product
from math import gcd

from ..lvii_pilot.boundary import closure_records, second_loop
from ..lvii_pilot.loops import incidence_cycles

VERTICES = (2, 3, 5, 7, 11)
EDGES = {a * b for a, b in combinations(VERTICES, 2)}
N = 2310


def order(x, n=N):
    return n // gcd(x, n)


def gates(n):
    return [
        (i, j, k)
        for k in range(n)
        for i, j in combinations([u for u in range(n) if u != k], 2)
    ]


def relation_mask(points, k, p):
    i, j, l = k
    return sum(1 << r for r, z in enumerate(points) if not (z[i] + z[j] - z[l]) % p)


def counts(triples, yes, allbits):
    return [
        (allbits if not triples else intersection(triples, H, allbits)).bit_count()
        for H in yes
    ]


def intersection(triples, H, x):
    for j in triples:
        x &= H[j]
    return x


def census(p, b, pairs):
    # Enlarge the space of layer assignments. At p use zero/nonzero
    # profiles. A gate with three live ports on the ten-edge board must
    # use a single layer. We only impose the resulting identifications.
    totals = []
    for g in range(1, b + 2):
        for n in range(3, 2 * g + 2 - b):
            forms = gates(n)
            tests = [
                R
                for R in combinations_with_replacement(range(len(forms)), g)
                if len({k for i in R for k in forms[i]}) == n
            ]
            raw, allowed = 0, 0
            failures = [0] * len(pairs)
            for hidden in product((False, True), repeat=n - 2):
                live = (True, True, *hidden)
                rows = list(product(*(range(1, p) if u else (0,) for u in hidden)))
                high = (1 << len(rows)) - 1
                replies = {}
                for ratio in sorted({s for pair in pairs for s in pair}):
                    pts = [(1, ratio, *w) for w in rows]
                    replies[ratio] = [relation_mask(pts, t, p) for t in forms]
                for R in tests:
                    v = [forms[k] for k in R]
                    if any(sum(live[i] for i in T) == 1 for T in v):
                        continue
                    raw += 1
                    together = {0}
                    same = [T for T in v if all(live[i] for i in T)]
                    for _ in same:
                        for T in same:
                            if together.intersection(T):
                                together.update(T)
                    if 1 in together:
                        continue
                    allowed += 1
                    for i, (r, s) in enumerate(pairs):
                        x, y = counts(R, (replies[r], replies[s]), high)
                        failures[i] += x != y
            assert not any(failures)
            totals.append([g, n, len(tests), raw, allowed, failures])
    return totals


def point(p, u, r, v):
    return (u * (N // p) + v * (N // r)) % N


def protocol(p, a, b, x, y, k, sign):
    # Compare y_p to sign*k*x_p. Other inputs have independent components.
    if k == 1:
        return int(order(y - sign * x) == a * b), 1, 0
    z = min(
        (v for v in VERTICES if v != p and v > 2 and (k != 3 or v != 3)),
        key=lambda v: (v not in (a, b), v),
    )
    # A transported companion can be chosen freely. The number of
    # solutions is obtained by literal intersection of these neighbours.
    W = [v for v in range(1, z)]
    if a == z:
        W = [(x * pow(N // z, -1, z)) % z]
    count = 0
    assert (order(x), order(y)) == (p * a, p * b)
    u = x * pow(N // p, -1, p) % p
    for v in W:
        X = point(p, u, z, v)
        assert X == x if a == z else order(X - x) == a * z
        assert order(X) == p * z and order(2 * X) == p * z
        Y = sign * k * X % N
        assert order(Y) == p * z
        if Y == y if b == z else order(Y - y) == b * z:
            count += 1
    gates_for_chain = {2: 2, 3: 3, 4: 4}[k]
    return count, gates_for_chain + (a != z) + (b != z) + 1, z


def board():
    records = []
    for p in VERTICES[1:]:
        options = {}
        for k in range(1, min(5, p)):
            for sign, rev in product((1, -1), range(2)):
                ratio = sign * pow(k, 1 - 2 * rev, p) % p
                options.setdefault(ratio, (k, sign, rev))
        assert set(options) == set(range(1, p))
        for a, b in combinations((x for x in VERTICES if x != p), 2):
            for r, (k, sign, rev) in sorted(options.items()):
                A, B = (b, a) if rev else (a, b)
                fees = Counter()
                for u, v in product(range(1, p), repeat=2):
                    for i, j in product(range(1, a), range(1, b)):
                        x, y = point(p, u, a, i), point(p, v, b, j)
                        X, Y = (y, x) if rev else (x, y)
                        count, g, z = protocol(p, A, B, X, Y, k, sign)
                        assert bool(count) == (v == u * r % p)
                        fees[count] += 1
                records.append([p, a, b, r, k, sign, rev, g, z, sorted(fees.items())])
    return records


def explicit(n, X, Y, power, short):
    # A chain copying X then comparing power*X with a transported Y.
    # In the short version replace X' by X + Z, Y = power*X + Z.
    x, y = order(X, n), order(Y, n)
    link = x * y // gcd(x, y) ** 2
    if short:
        extra = x * y // gcd(x, y)
        d = Y - power * X
        labels = [x, y, link, extra]
        v = [X, Y, d, X + d]
        R = [(0, 2, 3)]
        if power == 3:
            labels.append(extra)
            v.append(2 * X + d)
            R.append((0, 3, 4))
        R.append((0, len(labels) - 1, 1))
    else:
        labels = [x, y, 1, x, x]
        v = [X, Y, 0, X, 2 * X]
        R = [(0, 2, 3), (0, 3, 4)]
        if power == 3:
            labels.append(x)
            v.append(3 * X)
            R.append((0, 4, 5))
        v.append(power * X - Y)
        labels.append(link)
        R.append((1, len(labels) - 1, len(labels) - 2))
    assert all(len({i, j, k}) == 3 and not (v[i] + v[j] - v[k]) % n for i, j, k in R)
    m = len(labels)
    cost = incidence_cycles(
        m + len(R), ((m + k, i) for k, gate in enumerate(R) for i in gate)
    )
    assert cost == power - 1 and labels[2] in EDGES | {1}
    good = [order(t, n) for t in v] == labels
    return [int(good), cost, labels, R, [t % n for t in v]]


def run(times, inputs):
    result = []
    samples = (
        (210, 5, [[112, 147, 156, 175, 40], [112, 147, 114, 175, 40]], 2, 0),
        (462, 11, [[196, 357, 360, 385, 88], [196, 105, 234, 385, 88]], 2, 0),
    )
    for n, p, L, x, y in samples:
        power = 2 if p == 5 else 3
        assert bool(sum(L[0]) % n) != bool(sum(L[1]) % n)
        pairs = []
        for i, j in combinations(range(5), 2):
            if all(L[0][v] % p for v in (i, j)):
                ratios = [a[j] * pow(a[i], -1, p) % p for a in L]
                if ratios[0] != ratios[1]:
                    pairs.append(ratios)
        assert len(pairs) == 2
        checks = []
        for short in (False, True):
            rows = [explicit(n, t[x], t[y], power, short) for t in L]
            assert {a[0] for a in rows} == {0, 1}
            checks.append(rows)
        result.append(
            {
                "period": n,
                "ratios": pairs,
                "tests": checks,
                "shorter": census(p, power - 1, pairs),
            }
        )
    return {
        "edges": board(),
        "five": result,
        "controls": [closure_records(), second_loop()],
    }
