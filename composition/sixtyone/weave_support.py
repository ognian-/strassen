"""Common support and changes of triangle tested on the full rational orbit."""

from collections import Counter
from itertools import combinations, permutations, product
from math import comb

from ._write import emit


def minor(a, b, d):
    """Alternant at zeta. Record its coefficients modulo z^d-1."""
    v = [0] * d
    for p in permutations(b):
        power = sum(x * y for x, y in zip(a, p, strict=True))
        parity = sum(x > y for x, y in combinations(p, 2))
        v[power % d] += (-1) ** parity
    return tuple(v)


def fourier(d):
    ret = []
    for n in range(1, d - 2):
        pairs = 0
        for a, b in product(combinations(range(d), n), repeat=2):
            assert len(set(minor(a, b, d))) > 1
            pairs += 1
        ret.append(pairs)
    return ret


def boxes(d, s):
    colors = set(range(1, d))
    outcomes = Counter()
    for x in permutations(sorted(colors), 3):
        q = sorted(colors - set(x))

        def build(i, left, x=x):
            if i == 3:
                yield ()
                return
            for z in combinations(left, s[i]):
                for tail in build(i + 1, sorted(set(left) - set(z))):
                    yield ((x[i], *z), *tail)

        candidates = 0
        for box in build(0, q):
            if all(
                any((t * a) % d not in z for a, z in zip(x, box, strict=True))
                for t in range(2, d)
            ):
                candidates += 1
        assert candidates
        outcomes[candidates] += 1
    return outcomes


def cuts(d):
    active = Counter()
    for r, s, t in product(range(d), repeat=3):
        edges = [r, s, t, -r - s, r - t, s + t]
        if any(edges):
            n = sum(bool(i % d) for i in edges)
            assert n in (3, 4, 5, 6)
            active[n] += 1
    # Finite field support types. Each minimal triangle is one projective power point.
    assert active[3] == 4 * (d - 1)
    return active


def clifford():
    from sympy import Matrix, diag, eye, zeros

    def odd(x):
        return zeros(2).row_join(x).col_join((-x.adjugate()).row_join(zeros(2)))

    units = [Matrix(2, 2, [int(h == k) for h in range(4)]) for k in range(4)]
    for x in product(range(-1, 2), repeat=4):
        z = Matrix(2, 2, x)
        assert odd(z) ** 2 == -z.det() * eye(4)
    evens = Matrix([list(odd(x) * odd(y)) for x, y in product(units, repeat=2)])
    assert evens.rank() == 7
    a0, b0, c0, d0 = map(odd, units)
    evens = evens.col_join(Matrix([list(a0 * b0 * c0 * d0)]))
    a = Matrix([[0, 1], [1, 0]])
    b = diag(-1, 1)
    j = Matrix([[0, 1], [-1, 0]])
    assert odd(a) * odd(b) == diag(j, j)
    for x, p, q in product(units, repeat=3):
        assert odd(x) * diag(p, q) * odd(eye(2)) == diag(-x * q, -x.adjugate() * p)
    assert evens.rank() == 8
    return {
        "span": evens.rank(),
        "products": [list(map(int, r)) for r in evens.tolist()],
        "period": [list(map(int, r)) for r in diag(j, j).tolist()],
    }


def run():
    return {
        "clifford": clifford(),
        "palettes": {
            d: {
                "support": cuts(d),
                "all_minors": fourier(d),
                "menus": comb(4 * d, d - 4),
                "boxes": {
                    "".join(map(str, s)): boxes(d, s)
                    for s in product(range(d - 3), repeat=3)
                    if sum(s) == d - 4
                },
            }
            for d in [5, 7]
        },
    }


if __name__ == "__main__":
    emit(run)
