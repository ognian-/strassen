"""Unknown origin of an actual planar scalar with and without other readings."""

from collections import Counter
from itertools import combinations
from math import gcd, lcm, prod

from ..fiftysix._signed import setup, walk
from ..fortyseven.common import past


def order(A, D):
    return lcm(*(m // gcd(x, m) for x, m in zip(A, D, strict=True)))


def combine(V, A, D):
    """Solve t A = V. Keep the unique residue modulo the order of A."""
    x, y = 0, 1
    for v, a, d in zip(V, A, D, strict=True):
        if d == 1:
            continue
        r = v - x * a
        g = gcd(y * a, d)
        assert not r % g
        e = d // g
        if e == 1:
            continue
        x += y * ((r // g * pow(y * a // g, -1, e)) % e)
        y *= e
    assert y == order(A, D)
    return x


def index(rows):
    return gcd(*(a * d - b * c for (a, b), (c, d) in combinations(rows, 2)))


def matrix(A, B, D, d):
    a = order(A, D)
    b = d // a
    t = combine([v * b for v in B], A, D)
    return [(a, 0), (-t, b)]


def answers(L, M):
    (a, _), (x, y) = L
    b = a * y // gcd(a, x)
    size = a * y
    diag = gcd(a, y + x)
    common = index(L + [(j, i) for i, j in L])
    assert size % common == common % diag == 0
    known = M // size
    zero = M // a + M // b - known
    blind = zero + known * (diag < gcd(a, b))
    return [
        known,
        M // b,
        M // a,
        zero,
        blind,
        known * (1 + (common > diag)),
        diag,
        common,
    ]


def relation(D, f, g, t):
    from sympy import Matrix, diag

    from ..fiftyfive.ulamrank import smith

    V = prod(D)

    def subgroup(*W):
        return int(V // prod(smith(diag(*D).col_join(Matrix(W)))))

    a, b, c = subgroup(f, g), subgroup(f, t), subgroup(f, g, t)
    A = matrix(f, g, D, a)
    B = matrix(f, t, D, b)
    both = index(A + B)
    z = [x - y for x, y in zip(g, t, strict=True)]
    joint = c // order(z, D)
    assert both % joint == 0
    zero = V // a + V // b - V // c
    best = zero + (V // c if both > joint else 0)
    return [a, b, c, both, joint, zero, best]


def arrows(R, p):
    Q = [1]
    while True:
        t = prod(gcd(p ** len(Q), x) for x in R)
        if t == Q[-1]:
            break
        Q.append(t)
    return [Q, [[Q[i], Q[i + 1] // Q[1]] for i in range(len(Q) - 1)]]


def specimen(r):
    m = r["m"]
    _G, F, T, _, entries, code = setup(m)
    assert r["original"] == F and [
        list(row) for c, w, row in entries[: len(r["rows"])]
    ] == [v[2] for v in r["rows"]]
    columns = [
        [int(v % d) for v in col]
        for col, d in zip(zip(*T.tolist(), strict=True), F, strict=True)
    ]
    U = [
        [
            int(sum(a * b for a, b in zip(row, col, strict=True)) % d)
            for col, d in zip(columns, F, strict=True)
        ]
        for _, _, row in r["rows"]
    ]
    B = prod(F)

    def row(i):
        return [v if i > 0 else -v for v in U[abs(i) - 1]]

    profile = r["profiles"]

    def size(i):
        return prod(profile[r["single"][i - 1]])

    profiles = [{p: arrows(V, p) for p in (2, 3, 5, 7)} for V in [F, *profile]]
    classes = {}
    V = []
    binary = []
    compare = []
    first = {}
    for i, j, k, o, c in r["trips"][-1]["pairs"]:
        d = B // prod(profile[k])
        X, Y = row(i), row(j)
        L = matrix(X, Y, F, d)
        a = answers(L, B)
        if m == 6:
            stages = []
            for h in (1, 2):
                W = [gcd(2**h, x) for x in F]
                cost = prod(gcd(2**h, x) for x in profile[k])
                stages.append(
                    [
                        answers(matrix(X, row(u), W, prod(W) // cost), prod(W))
                        for u in (j, -j)
                    ]
                )
            binary.append([i, j, stages])
        b = answers(matrix(X, row(-j), F, d), B)
        assert a[:3] == [B // d, size(j), size(i)]
        assert a[3] <= a[4] <= B
        for sign, R in enumerate((a, b)):
            key = tuple(R)
            classes.setdefault(key, len(classes))
            if R[4] > R[3]:
                first.setdefault("zero_fails", [i, j, sign, R])
            if R[5] > R[0]:
                first.setdefault("order_matters", [i, j, sign, R])
        trial = []
        for closed, t in enumerate((o, c)):
            word = [ord(ch) - 97 for ch in t]
            hist = [v for _, v, _, _ in walk(m, code, word)]
            labels = [next(x for x in hist if abs(x) == w) for w in (i, j)]
            t0, t1 = [hist.index(x) for x in labels]
            A = sorted(zip([t0, t1], labels, strict=True))
            s = int(labels[0] * labels[1] < 0)
            trial.append([A[0][0] + 1, A[0][1], A[1][0] + 1, A[1][1], s])
            assert t0 != t1
            if closed == 0 and len({abs(x) for x in hist[: A[1][0]] if x}) >= 2:
                earlier = hist[: A[1][0]]
                for x, y in combinations(earlier, 2):
                    if x * y and abs(x) != abs(y):
                        compare.append((len(t), t, A[1][0], A[1][1], x, y))
        V.append([i, j, k, classes[tuple(a)], classes[tuple(b)], trial])
    examples = []
    for h in sorted(set(compare)):
        _n, t, _idx, f, x, y = h
        if examples and len(examples) >= 2:
            break
        if len(examples) == 1 and (t == examples[0][0][1] or x * y >= 0):
            continue
        R = relation(F, row(f), row(x), row(y))
        examples.append([h, R])
    panels = []
    vals = list(classes)
    for t in range(3):
        data = Counter()
        for i, j, k, x, y, W in V:
            A = vals[y if t and W[t - 1][-1] else x]
            data[A[4] > A[3], A[5] > A[0], A[4] > max(A[1:3])] += 1
        panels.append(sorted(data.items()))
    return {
        "m": m,
        "group": F,
        "precision": profiles,
        "binary": binary,
        "rows": U,
        "prices": vals,
        "source": V,
        "witness": first,
        "final": examples,
        "counts": panels,
    }


def run(times, inputs):
    z = past(56, "plateaux")
    return [specimen(r) for r in z["census"]]
