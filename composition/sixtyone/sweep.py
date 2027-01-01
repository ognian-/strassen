"""Integral slant matrices, support signs, phase charges and a torsion control."""

import itertools as it
import math
from collections import Counter

from sympy import ZZ, Matrix
from sympy.matrices.normalforms import smith_normal_form

from ._write import emit


def subsets(s, k):
    return [frozenset(c) for c in it.combinations(sorted(s), k)]


def sign(S, j):
    return (-1) ** sum(i < j for i in S)


def correction(S, I):
    return math.prod(sign(S, j) for j in I)


def incidence(S, faces):
    checked = 0
    for I in faces:
        if not I <= S:
            continue
        for j in S - I:
            if I | {j} not in faces:
                continue
            assert correction(S, I) * sign(S - I, j) * correction(S, I | {j}) == sign(
                I, j
            )
            checked += 1
    return checked


def basis(n, k):
    return [
        (s, i)
        for a in range(k + 1, n + 1)
        for s in subsets(range(n), a)
        for i in subsets(s - {min(s)}, k)
    ]


def cycle(S, I):
    m = min(S)
    J = I | {m}
    rest = S - J
    for j in J:
        for i in range(len(rest) + 1):
            for P in subsets(rest, i):
                yield J - {j}, P | {j}, sign(J, j) * (-1) ** (len(rest) - i)
                yield J - {j}, P, -sign(J, j) * (-1) ** (len(rest) - i)


def boundary(c):
    terms = Counter()
    for I, P, s in c:
        for i in I:
            v = s * sign(I, i)
            terms[I - {i}, P | {i}] += v
            terms[I - {i}, P] -= v
    return {f: g for f, g in terms.items() if g}


def evaluate(b, param=None):
    """Signed evaluation on actual top faces. param=None uses local sphere degrees."""
    a = []
    for S, I in b:
        row = []
        for T, K in b:
            total = 0
            for J, P, u in cycle(T, K):
                if I != J:
                    continue
                if param is None:
                    v = (-1) ** len(S - I - P)
                else:
                    negative, positive = param
                    v = math.prod(positive[j] - negative[j] for j in I)
                    v *= math.prod((positive if j in P else negative)[j] for j in S - I)
                total += u * v
            row.append(total)
        a.append(row)
    return Matrix(a)


def direct(n, k):
    b = basis(n, k)
    for S, I in b:
        assert not boundary(cycle(S, I))
    one = [1] * n
    assert evaluate(b, ([0] * n, one)) == Matrix.eye(len(b))
    assert evaluate(b, (one, one)).is_zero_matrix
    inserted = evaluate(b)
    assert evaluate(b, ([-1] * n, one)) == 2**k * inserted
    assert inserted.is_lower
    for j, (s, i) in enumerate(b):
        top = 2 ** (len(s) - k)
        assert inserted[j, j] == top
        assert all(x % top == 0 for x in inserted[:, j])
        assert math.gcd(*map(int, inserted[j, :])) == 2
    mask = ([-1, 1, -2, 0, 1, -1][:n], [2, 3, 1, 1, 2, 2][:n])
    mixed = evaluate(b, mask)
    assert mixed.is_lower
    for j, (s, i) in enumerate(b):
        d = math.prod(mask[1][h] - mask[0][h] for h in s)
        assert mixed[j, j] == d and all(x % d == 0 for x in mixed[:, j])
    return {
        "mixed_diagonal": [int(t) for t in mixed.diagonal()],
        "insertion": [list(map(int, r)) for r in inserted.tolist()] if n <= 4 else None,
    }


def skeleton(n, k):
    b = basis(n, k)
    faces = set().union(*(set(subsets(range(n), i)) for i in range(k + 1)))
    checks = sum(
        incidence(s, faces) for i in range(n + 1) for s in subsets(range(n), i)
    )
    ranks = {j: math.comb(n, j) * math.comb(j - 1, k) for j in range(k + 1, n + 1)}
    assert len(b) == sum(ranks.values())
    costs = [sum((j - r) * v for j, v in ranks.items()) for r in (0, k, k + 1)]
    return dict(
        n=n,
        k=k,
        ranks=ranks,
        differentials=checks,
        index_exponents=costs,
        **(direct(n, k) if n <= 5 else {}),
    )


def rp():
    facets = [
        frozenset([i, (i + 1) % 5, j]) for i in range(5) for j in (5, (i + 3) % 5)
    ]
    faces = {T for S in facets for k in range(4) for T in subsets(S, k)}
    arcs = subsets(range(6), 2)
    assert all(sum(a <= s for s in facets) == 2 for a in arcs)
    out = {}
    for l in range(3, 7):
        for S in subsets(range(6), l):
            incidence(S, faces)
            tri = [t for t in facets if t <= S]
            if not tri:
                continue
            d = Matrix(
                [
                    [sign(T, next(iter(T - I))) if I <= T else 0 for I in arcs]
                    for T in tri
                ]
            )
            values = [int(abs(x)) for x in smith_normal_form(d, domain=ZZ).diagonal()]
            assert values == [1] * (len(tri) - 1) + [2 if l == 6 else 1]
            out["".join(map(str, sorted(S)))] = values
    return out


def clocks(n):
    letters = ((1, 0), (0, 1), (1, 1))
    steps = 1
    while 3**steps < n:
        steps += 1
    words = list(it.islice(it.product(letters, repeat=steps), n))
    for x, y in it.combinations(words, 2):
        assert (
            math.gcd(*(a * d - b * c for (a, b), (c, d) in zip(x, y, strict=True))) == 1
        )
    return words


def run():
    return {
        "panels": [skeleton(n, k) for n in range(3, 7) for k in range(1, n)],
        "face_smith": rp(),
        "clocks": {n: clocks(n) for n in (3, 4, 9, 10, 27, 28)},
    }


if __name__ == "__main__":
    emit(run)
