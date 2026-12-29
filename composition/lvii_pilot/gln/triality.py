"""The pinned diagram orbit of the tame quotient, computed in Z[sqrt(2)]."""

from collections import Counter
from itertools import combinations, product
from math import gcd, lcm, prod

from .chambers import det

RING = ((0, 0), (0, 1), (2, 0), (0, 1), (0, 0), (0, -1), (-2, 0), (0, -1))
U = (1, -1, -1, -1)


def rotate(w):
    x = (*w[:3], -w[3])
    d = sum(a * b for a, b in zip(U, x))
    assert not d % 2
    return tuple(a - b * (d // 2) for a, b in zip(x, U))


def orbit(w):
    T = (w, rotate(w), rotate(rotate(w)))
    assert rotate(T[-1]) == w
    return T


def integral(z):
    a, b = z
    assert b == 0
    return a


def mul(z, w):
    a, b = z
    c, d = w
    return a * c + 2 * b * d, a * d + b * c


def c(x):
    a, b = map(sum, zip(*(RING[(y + 2) % 8] for y in x)))
    return integral(mul((a, b), (a, b)))


def mixed(x, y):
    total = 0
    for A in combinations(range(4), 2):
        z = (1, 0)
        for i in range(4):
            z = mul(z, RING[(x[i] if i in A else y[i]) % 8])
        total += integral(z)
    return total


def E(x, y):
    return mixed(x, y) - mixed(y, tuple(a + b for a, b in zip(x, y)))


def table(a=1, b=0, c0=0, d=1):
    def w(a, b):
        return 2 * a, 2 * b, 2 * (a + b), 2 * (a - b)

    def data(e):
        def vec(w):
            return orbit((*w[:3], (-1) ** e * w[-1]))

        return list(zip(vec(w(a, b)), vec(w(c0, d))))

    left, right = data(0), data(1)
    result = []
    for k in range(3):
        for x, y in [left[k], right[k]]:
            C = tuple(map(c, orbit(x)))
            assert C == tuple(4 if (k + j) % 3 == 0 else 8 for j in range(3))
            scores = []
            for g, h in zip(orbit(x), orbit(y)):
                v = E(g, h)
                for i, j in product([0, 4], repeat=2):
                    assert E(tuple(t + i for t in g), tuple(t + j for t in h)) == v
                scores.append(v)
            result.append((C, tuple(scores)))
    return tuple(result)


def divs(A):
    """Smith factors from gcds of all minors of a short list of table vectors."""
    r = []
    prev = 1
    for n in range(1, 7):
        a = 0
        for I in combinations(A, n):
            for J in combinations(range(6), n):
                a = gcd(a, det([[x[j] for j in J] for x in I]))
        assert a > 0 and not a % prev
        r.append(a // prev)
        prev = a
    return r


def one_price(w):
    if len(set(w)) < len(w):
        return 0
    return lcm(*(prod(abs(t - u) for u in w if t != u) for t in w))


def pairs(w):
    if not w:
        yield ()
        return
    for i in range(1, len(w)):
        for t in pairs(w[1:i] + w[i + 1 :]):
            yield (w[i] - w[0], *t)


def optimum():
    trials = weak_count = strong_count = 0
    weak = strong = 10**10
    for z in combinations(range(1, 11), 5):
        w = (0, *z)
        price = one_price(w)
        for d in pairs(w):
            trials += 1
            if any(x % 4 for x in d):
                continue
            weak_count += 1
            weak = min(price, weak)
            if any(
                (d[0] + s * d[1] + t * d[2]) % 16 == 0
                for s, t in product((-1, 1), repeat=2)
            ):
                strong_count += 1
                strong = min(price, strong)
    assert (trials, weak, strong) == (252 * 15, 240, 1680)
    assert 2 * 11 * 10 * 9 > strong
    return {
        "pairings": trials,
        "without_cycle": [weak_count, weak],
        "with_cycle": [strong_count, strong],
        "price": strong * 4**5,
    }


def columns():
    data = table()
    A = tuple(tuple(8 - C[-k % 3] for C, _ in data) for k in range(3))
    F = tuple(tuple(B[k] for _, B in data) for k in range(3))
    return A, F


def add(a, b, m=1):
    return tuple(x + m * y for x, y in zip(a, b))


def pointwise(a, b):
    return tuple(x * y for x, y in zip(a, b))


def square(x, y):
    return [(1,) * 6, y, x, pointwise(y, y), pointwise(x, y), pointwise(x, x)]


def run():
    data = table()
    rev = tuple(data[i ^ 1] for i in range(6))
    counts = Counter()
    for a, b, c0, d in product([0, 2], repeat=4):
        t = table(1 + a, b, c0, 1 + d)
        assert t in {data, rev}
        counts["swapped" if t == rev else "as_chosen"] += 4
    assert sorted(counts.values()) == [32, 32]
    assert (
        len({C for C, _ in data}) == len({B for _, B in data}) == 3
        and len(set(data)) == 6
    )
    A, F = columns()
    for row in A:
        for i, t in enumerate(row):
            if t == 4:
                assert any(abs(v[i]) == 16 and v[i ^ 1] == 0 for v in F)
    # Integral basis from two independent column indicators scaled by 16,
    # after adjoining all edge indicators scaled by 64.
    basis = (
        [(1,) * 6, *A[1:]]
        + [tuple(16 * int(z == 16) for z in u) for u in F[:2]]
        + [(64, 0, 0, 0, 0, 0)]
    )
    s = divs(basis)
    assert s == [1, 4, 4, 16, 16, 64]
    a = add(A[1], A[2], 2)
    b = F[0]
    simple = [
        tuple(x**i * y**j for x, y in zip(a, b)) for i, j in product(range(3), repeat=2)
    ]
    st = divs(simple)
    assert st == [1, 4, 16, 32, 64, 512]
    P, Q = add(A[1], F[0]), add(A[2], F[2])
    Z = square(P, Q)
    assert abs(det(Z)) == 439 * 2**22
    cubic = Z + [pointwise(Q, pointwise(Q, Q))]
    sm = divs(cubic)
    assert sm == [1, 4, 4, 64, 64, 64]
    th = optimum()
    w = add(add(A[2], A[1], 2), F[1])
    assert one_price(w) == th["price"] == 1720320
    return {
        "spherical_and_pfaffian": data,
        "marking_counts": dict(counts),
        "basis_smith": s,
        "two_separate_smith": st,
        "mixed": [P, Q],
        "two_mixed_cubic_smith": sm,
        "one_reading": w,
        "one_optimum": th,
    }
