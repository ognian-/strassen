"""Vary both finite vertex actions, and mark two stems of a complete return."""

from collections import Counter
from itertools import permutations

from ..fiftyone.marked import commutator, inverse, quadratic, reduce_word


def vertices(n):
    from sympy.combinatorics import Permutation, PermutationGroup

    I = tuple(range(n))

    def mul(p, q):
        return tuple(p[j] for j in q)

    def cube(p):
        return mul(p, mul(p, p))

    def inv(p):
        return tuple(p.index(j) for j in I)

    def conj(p, g):
        return mul(mul(g, p), inv(g))

    log = []
    for r in range(1, n // 3 + 1):
        U = tuple(3 * (j // 3) + (j + 1) % 3 if j < 3 * r else j for j in I)
        S = list(permutations(I))
        C = [g for g in S if mul(U, g) == mul(g, U)]
        A = [a for a in S if mul(a, a) == I and conj(U, a) == inv(U)]
        Z = []
        for v in S:
            if cube(v) != I or mul(mul(U, v), U) != mul(mul(v, U), v):
                continue
            z = cube(mul(U, v))
            if z != I and mul(z, z) == I:
                Z.append((v, z))

        def fixed(a):
            return sum(i == j for i, j in enumerate(a))

        valid = {(a, v) for a in A for v, z in Z if fixed(a) == fixed(z)}
        total = len(valid)
        cases = []
        while valid:
            a, v = min(valid)
            z = cube(mul(U, v))
            family = {(conj(a, g), conj(v, g)) for g in C}
            assert family <= valid
            valid -= family
            # Verify all five relations for one representative per orbit.
            b = mul(a, U)
            assert mul(b, b) == I and mul(mul(a, b), a) == mul(mul(b, a), b)
            sizes = Counter()
            for t in S:
                if mul(t, a) == mul(z, t):
                    sizes[
                        PermutationGroup(
                            [Permutation(g) for g in (a, b, U, v, t)]
                        ).order()
                    ] += 1
            cases.append([len(family), a, v, z, sorted(sizes.items())])
        log.append([n, r, len(A), len(Z), total, cases])
    return log


def words(p, marks):
    def stem(i, k):
        u = marks[i]
        return u + commutator((1 + 2 * k,), (2 + 2 * k,)) + inverse(u)

    a = [stem(i, i) for i in range(len(p))]
    b = [stem(i, j) for i, j in enumerate(p)]
    X = inverse(sum(a, ())) + sum(b, ())
    Y = sum((inverse(l) + r for l, r in zip(a, b)), ())
    return tuple(map(reduce_word, (X, Y)))


def half(w, i):
    # Positive half twist on punctures i,i+1 in the disk.
    q = []
    for x in w:
        y = abs(x)
        row = (i, i + 1, -i) if y == i else (i,) if y == i + 1 else (y,)
        q.extend(row if x > 0 else inverse(row))
    return reduce_word(q)


def read(pair, n):
    X, Y = (quadratic(w, n) for w in pair)
    return {
        k: X.get(k, 0) - Y.get(k, 0)
        for k in X.keys() | Y.keys()
        if X.get(k) != Y.get(k)
    }


def coefficient(p, stems):
    pair = words(p, stems)
    d = 7 if any(stems[i] != stems[j] for i, j in enumerate(p)) else 8
    L = read(pair, d)
    assert L and set(map(len, L)) == {d}
    assert read([(-9,) + w + (9,) for w in pair], d) == L
    assert read([w[2:] + w[:2] for w in pair], d) == L
    # Artin action on the punctures. Both closed braids undergo a legal
    # conjugation. Transport the meridian labels to compare the readings.
    H = read([half(w, 2) for w in pair], d)

    def perm(t):
        return tuple({1: 2, 2: 1}.get(i, i) for i in t)

    def cyc(t):
        return min(t[j:] + t[:j] for j in range(len(t)))

    assert H == {cyc(perm(t)): v for t, v in L.items()}
    for w in pair:
        assert half(half(half(w, 1), 2), 1) == half(half(half(w, 2), 1), 2)
    diff = next(
        (
            [t, L.get(t, 0), H.get(t, 0)]
            for t in sorted(L.keys() | H.keys())
            if L.get(t) != H.get(t)
        ),
        None,
    )
    return [p, stems, d, len(L), diff]


def run(times, inputs):
    # Same exceptional letter at two moved positions, opposite letters,
    # and two equal stems, only one of which is moved.
    rows = [
        coefficient(p, t)
        for p, t in [
            ((1, 0), [(7,), (-7,)]),
            ((1, 0), [(7,), (7,)]),
            ((1, 0, 2), [(7,), (), (7,)]),
            ((1, 0, 2), [(7,), (7,), ()]),
        ]
    ]
    log = []
    for n in range(2, 9):
        counts = Counter()
        for p in permutations(range(n)):
            if p == tuple(range(n)):
                continue
            for sign in (-1, 1):
                marks = [1, sign] + [0] * (n - 2)
                D = [marks[p.index(i)] - marks[i] for i in range(n)]
                assert (not any(D)) == (
                    set(p[:2]) == {0, 1} if sign == 1 else p[:2] == (0, 1)
                )
                counts[sign, 8 if not any(D) else 7] += 1
        log.append([n, sorted(counts.items())])
    return {
        "finite": [z for n in range(3, 9) for z in vertices(n)],
        "classes": log,
        "examples": rows,
    }
