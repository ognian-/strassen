"""Quadratic constraints on the unobserved centre and a full-slot obstruction."""

import json
from collections import Counter
from functools import cache
from itertools import combinations, combinations_with_replacement, permutations, product

from .secants import append, conic, kernel, normalized, patterns, reduce_rows, wedge

TRIPLES = tuple(combinations(range(6), 3))
POSITIONS = {a: i for i, a in enumerate(TRIPLES)}


@cache
def grassmann():
    """Products of a double contraction of p with p, taken in the exterior algebra."""
    rows = set()
    for pair in combinations(range(6), 2):
        for four in combinations(range(6), 4):
            q = Counter()
            for h, i in enumerate(four):
                if i in pair:
                    continue
                a = POSITIONS[tuple(sorted((*pair, i)))]
                b = POSITIONS[four[:h] + four[h + 1 :]]
                q[tuple(sorted((a, b)))] += (-1) ** (h + sum(j < i for j in pair))
            terms = tuple((a, b, n) for (a, b), n in sorted(q.items()) if n)
            if terms:
                rows.add(tuple((a, b, n * terms[0][2]) for a, b, n in terms))
    return sorted(rows)


def quadrics(V):
    """Span containing every rank-one coefficient matrix zz^t in this chart."""
    coords = tuple(combinations_with_replacement(range(len(V)), 2))
    names = {q: i for i, q in enumerate(coords)}
    equations = [
        [
            sum(
                n * (V[i][a] * V[j][b] + (i != j) * V[j][a] * V[i][b])
                for a, b, n in row
            )
            for i, j in coords
        ]
        for row in grassmann()
    ]
    B = kernel(append({}, equations), len(coords))
    return [
        tuple(
            tuple(t[names[min(i, j), max(i, j)]] for i in range(len(V)))
            for j in range(len(V))
        )
        for t in B
    ]


@cache
def exterior(*vectors):
    return wedge(6, 3, *vectors)


@cache
def requirements(w):
    # Each block is a list of linear forms, at least one of which must survive.
    E = [tuple(int(i == j) for j in range(6)) for i in range(1, 6)]
    C = (2, 1, 1, 1, 1, 1)
    result = [("axis", exterior(x)) for x in E]
    result.append(("target", exterior(C)))
    result.extend(("unobserved", exterior((1, *x))) for x in patterns(w))
    for j in range(1, 6):
        result.append(
            (
                "used",
                [
                    tuple(int(i == k) for i in range(20))
                    for k, t in enumerate(TRIPLES)
                    if 0 in t and j in t
                ],
            )
        )
    result.extend(("target-axis", exterior(C, x)) for x in E)
    for pair in combinations(E, 2):
        rest = [x for x in E if x not in pair]
        result.append(("split", [*exterior(*pair), *exterior(*rest)]))
        result.append(
            ("parallel", [v for h in combinations(rest, 2) for v in exterior(*h)])
        )
    return result


def project(w, edges):
    samples = [(1, *b) for b in patterns(w)]
    rows = [row for i, j in edges for row in exterior(samples[i], samples[j])]
    V = kernel(append({}, rows), 20)
    tests = [*requirements(w)]
    for i, j in edges:
        tests.append(
            ("distinct", exterior(tuple(a - b for a, b in zip(samples[i], samples[j]))))
        )
    history = []
    while V:
        # Restrict the nonvanishing forms to the current linear span.
        n = len(V)
        tests0 = []
        for tag, test in tests:
            H = reduce_rows(
                tuple(sum(x * y for x, y in zip(row, v)) for v in V) for row in test
            )
            if not H:
                return tag, history + [n]
            tests0.append(H)
        history.append(n)
        if n == 1:
            return conic(V[0], 6, 3) or "remaining", history
        lifted = quadrics(V)
        cuts = {}
        for H in tests0:
            # At any good z some h in H has z^t h != 0. Thus the span
            # of the vectors M h, for allowed symmetric M, includes z.
            image = {}
            for M in lifted:
                image = append(
                    image,
                    (tuple(sum(a * b for a, b in zip(t, h)) for t in M) for h in H),
                )
                if len(image) == n:
                    break
            cuts = append(cuts, kernel(image, n))
            if len(cuts) == n:
                break
        if not cuts:
            return "remaining", history
        V = [
            normalized(tuple(sum(a * b for a, b in zip(x, v)) for v in zip(*V)))
            for x in kernel(cuts, n)
        ]
    return "empty", history


FINAL = ((0, 2), (1, 4), (7, 3), (6, 5))


def transforms():
    B = patterns(444)
    assert all(
        B[i ^ j] == tuple(a ^ b for a, b in zip(B[i], B[j]))
        for i, j in product(range(8), repeat=2)
    )
    # Four moment vectors U0,U1,U7,U6 have a relation. The opposite
    # four satisfy another with reversed signs on the last two entries.
    assert all(
        a - b + c - d == 0 and e - f - h + j == 0
        for a, b, c, d, e, f, h, j in zip(*(B[i] for i in (0, 1, 7, 6, 2, 4, 3, 5)))
    )

    def code(E):
        return tuple(sorted(tuple(sorted(edge)) for edge in E))

    table = {}
    for p in permutations(range(5)):
        M = [tuple(x[j] for j in p) for x in B]
        if set(M) != set(B):
            continue
        for t in range(8):
            P = [B.index(b) ^ t for b in M]
            image = code((P[i], P[j]) for i, j in FINAL)
            table.setdefault(image, (p, t))
    return table


def sign(i, j):
    return (-1) ** ((i & j).bit_count())


def polynomial(rows, flips):
    """Coefficients of a four-by-four determinant, lowest degree first."""
    terms = [0] * 5
    for p in permutations(range(4)):
        parity = (-1) ** sum(p[i] > p[j] for i, j in combinations(range(4), 2))
        v = [parity]
        for i, k in zip(rows, p):
            a, b = FINAL[k]
            left = flips[k] * sign(i, b)
            right = sign(i, a)
            v = [left * z + right * w for z, w in zip([*v, 0], [0, *v])]
        terms = [x + y for x, y in zip(terms, v)]
    while terms and not terms[-1]:
        terms.pop()
    return normalized(tuple(terms))


@cache
def nonzero(P):
    """The parameter is rational and distinct from 0, 1 and -1."""
    if not P:
        return False
    while not P[0]:
        P = P[1:]
    for a in range(1, abs(P[0]) + 1):
        if P[0] % a:
            continue
        for b in range(1, abs(P[-1]) + 1):
            if P[-1] % b or a == b:
                continue
            if any(
                not sum(c * x**i * b ** (len(P) - 1 - i) for i, c in enumerate(P))
                for x in [a, -a]
            ):
                return False
    return True


def connect(flips):
    # Fundamental circuits force at least six indices into one component.
    @cache
    def trial(G):
        return polynomial(G, flips)

    for base in combinations(range(8), 4):
        if not nonzero(trial(base)):
            continue
        edges = []
        components = list(range(8))
        for i, j in product(base, sorted(set(range(8)) - set(base))):
            a, b = components[i], components[j]
            if a == b:
                continue
            J = tuple(sorted((set(base) - {i}) | {j}))
            if not nonzero(trial(J)):
                continue
            components = [a if x == b else x for x in components]
            edges.append([i, j, trial(J)])
        large = max(Counter(components).values())
        if large >= 6:
            return [flips, base, trial(base), edges, large]
    raise AssertionError(flips)


def local():
    """A surviving rational conic and a normalized pairing before the full equation."""
    origin = (2, 0, 0)
    X = [(-2, 5, 0), (-2, 7, 4), (1, -7, 1), (0, -4, -3), (0, 0, -5)]
    C = tuple(2 * x + sum(row) for x, row in zip(origin, zip(*X)))

    def realize(v):
        x, y, z = v
        return (z, 5 * x + 2 * y, 91 * x + 12 * y, 161 * x + 32 * y)

    def det(v):
        a, b, c, d = realize(v)
        return a * d - b * c

    assert all(any(realize(x)) and det(x) == 0 for x in X)
    assert all(len(reduce_rows(v)) == 3 for v in combinations(X, 3))
    assert det(C) == -1300
    U = [
        tuple(a + sum(x * y for x, y in zip(row, b)) for a, row in zip(origin, zip(*X)))
        for b in patterns(444)
    ]
    assert all(any(v) for v in U)
    for (i, j), s in zip(FINAL, (1, 1, -1, -1)):
        assert all(2 * b == s * a for a, b in zip(U[i], U[j]))
    return {"columns": X, "origin": origin, "target": C, "det": det(C), "moments": U}


def run(times, inputs):
    logs = []
    last = transforms()
    data = json.loads((inputs / "secants.json").read_text())
    for w, observed, _, _, _, pending in data:
        if observed:
            assert not pending
            continue
        count = Counter()
        steps = Counter()
        remaining = []
        for edges in pending:
            outcome, history = project(w, edges)
            count[outcome] += 1
            steps[tuple(history)] += 1
            if outcome == "remaining":
                assert w == 444
                key = tuple(sorted(tuple(sorted(e)) for e in edges))
                remaining.append([edges, *last[key]])
        logs.append([w, len(pending), dict(count), sorted(steps.items()), remaining])
    return {
        "branches": logs,
        "local": local(),
        "orders": [connect(d) for d in product((-1, 1), repeat=4)],
    }
