"""Paired Hecke twists. Cyclotomic arithmetic and elementary-divisor certificates."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations, product
from math import gcd, isqrt


def determinant(A):
    B = [list(row) for row in A]
    sign = prior = 1
    for i in range(len(B)):
        j = next((k for k in range(i, len(B)) if B[k][i]), None)
        if j is None:
            return 0
        if j != i:
            sign = -sign
            B[j], B[i] = B[i], B[j]
        p = B[i][i]
        for j in range(i + 1, len(B)):
            for k in range(i + 1, len(B)):
                B[j][k], r = divmod(p * B[j][k] - B[j][i] * B[i][k], prior)
                assert not r
        prior = p
    return sign * prior


def divrem(F, G):
    a = F[:]
    assert G[-1] == 1
    b = [0] * (len(a) - len(G) + 1)
    for i in reversed(range(len(b))):
        x = b[i] = a[i + len(G) - 1]
        for j, y in enumerate(G):
            a[i + j] -= x * y
    return b, a[: len(G) - 1]


@lru_cache(None)
def cyclo(h):
    x = [-1] + [0] * (h - 1) + [1]
    for j in range(1, h):
        if not h % j:
            x, r = divrem(x, cyclo(j))
            assert not any(r)
    return x


def norm(v, h):
    f = cyclo(h)
    _, r = divrem(v, f)
    orbit = [r]
    for _ in range(len(f) - 2):
        r = [x - r[-1] * t for x, t in zip([0, *r], f[:-1])]
        orbit.append(r)
    return abs(determinant(orbit))


def mon(h, x=0):
    a = [0] * h
    a[x % h] = 1
    return a


def shift(a, k):
    k %= len(a)
    return a[-k:] + a[:-k]


def scale(a, x):
    return [v * x for v in a]


def plus(a, b):
    return [t + u for t, u in zip(a, b)]


def minus(a, b):
    return [t - u for t, u in zip(a, b)]


def mul(a, b):
    c = [0] * len(a)
    for j, x in enumerate(b):
        if x:
            c = plus(c, scale(shift(a, j), x))
    return c


def sign(p):
    return (-1) ** sum(x > y for x, y in combinations(p, 2))


def moment_labels(tests):
    return [(0, u, v, u + v) for u, v in tests]


def fast_det(h, tests):
    """Signed cofactor vector followed by a four by four polar determinant."""
    L = moment_labels(tests)
    V = []
    for j in range(4):
        a = [0] * h
        for p in permutations([i for i in range(4) if j != i]):
            a[sum(row[k] for row, k in zip(L, p)) % h] += (-1) ** (j + 1) * sign(p)
        V.append(a)
    x, y, z, w = V
    A = [[w, scale(z, -1), scale(y, -1), x]]
    for row in L:
        A.append([scale(shift(v, 2 * r), -1) for r, v in zip(row, V)])

    # Laplace with cached two-row minors.
    def two(i, j, k):
        return minus(mul(A[i][j], A[i + 1][k]), mul(A[i][k], A[i + 1][j]))

    d = [0] * h
    for j, k in combinations(range(4), 2):
        r, s = [i for i in range(4) if i not in (j, k)]
        d = plus(d, scale(mul(two(0, j, k), two(2, r, s)), (-1) ** (j + k + 1)))
    assert not any(x % 2 for x in d)
    return [x // 2 for x in d]


def coefficients(h, tests):
    """Nine quadratic forms in coordinates A0^(2-r) A1^r B0^(2-s) B1^s."""
    L = moment_labels(tests)
    A = []
    for i, base in enumerate(L):
        for j in range(i, len(L)):
            H = [[0] * h for _ in range(9)]
            for a, b in product(range(4), repeat=2):
                k = 3 * ((a % 2) + (b % 2)) + a // 2 + b // 2
                H[k][(base[a] + L[j][b]) % h] += 1
            A.append(H)
        H = [[0] * h for _ in range(9)]
        for a, b in combinations(range(4), 2):
            k = 3 * ((a % 2) + (b % 2)) + a // 2 + b // 2
            H[k][(base[a] + base[b]) % h] += 1
        A.append(H)
    return A


def det_ring(A):
    """Direct determinant over Z[C_h] by subsets. Only for small panels."""
    d = {0: mon(len(A[0][0]))}
    n = len(A)
    for row in A:
        nex = {}
        for mask, v in d.items():
            for j in range(n):
                b = 1 << j
                if mask & b:
                    continue
                k = mask | b
                s = (-1) ** (mask >> (j + 1)).bit_count()
                nex[k] = plus(nex.get(k, [0] * len(v)), scale(mul(v, row[j]), s))
        d = nex
    return d[(1 << n) - 1]


def val7(v):
    """Order at zeta7-1 from Taylor coefficients and total ramification."""
    a = [x - v[6] for x in v[:6]]
    best = 10**6
    for i in range(6):
        x = sum(a)
        if x:
            d = i
            while x % 7 == 0:
                x //= 7
                d += 6
            best = min(best, d)
        a = [(j + 1) * z // (i + 1) for j, z in enumerate(a[1:])]
    return best


def smith7(A):
    # DVR elimination with the smallest pivot. Multiplying the Schur
    # complement by that pivot shifts every remaining order by its valuation.
    answers = []
    shift_v = 0
    while A:
        m, i, j = min((val7(w), i, j) for i, r in enumerate(A) for j, w in enumerate(r))
        if m == 10**6:
            return answers + [None] * len(A)
        answers.append(m - shift_v)
        shift_v += m
        B = A[i]
        p = B[j]
        A = [
            [minus(mul(a, p), mul(r[j], B[k])) for k, a in enumerate(r) if k != j]
            for m0, r in enumerate(A)
            if m0 != i
        ]
    return answers


def triples(h):
    # s0=t0=1 and s1=zeta. Distinct in the projections needed at each prime.
    def fine(a):
        return not prime_power(h // gcd(a, h))

    for j, k, l in product(range(1, h), range(2, h), range(1, h)):
        if all(map(fine, (j, k, k - 1, l, l - j))):
            yield [(0, 0), (1, j), (k, l)]


def prime_power(h):
    if h == 1:
        return True
    j = next((d for d in range(2, isqrt(h) + 1) if h % d == 0), h)
    while h % j == 0:
        h //= j
    return h == 1


def projections(h):
    out = []
    n = h
    for j in range(2, h + 1):
        m = 1
        while n % j == 0:
            n //= j
            m *= j
        if m > 1:
            out.append(h // m)
    return out


def h20():
    # Up through 27 only h=20 survives the necessary projections >=4.
    assert [h for h in range(2, 28) if min(projections(h)) >= 4] == [20]
    N = Counter(norm(fast_det(20, r), 20) for r in triples(20))
    assert sum(N.values()) == 432 and not N[1] and min(s for s in N if s) == 256
    return {
        "normalized": sum(N.values()),
        "singular": N[0],
        "units": N[1],
        "minimum_nonzero": 256,
    }


def gaussian(h, p, i):
    assert not any(p % k == 0 for k in range(2, isqrt(p) + 1))
    e, r = divmod(p - 1, h)
    assert (i * i + 1) % p == r == e % 4 == 0
    a, b = (2 + i) % p, (2 - i) % p
    gen = pow(a * pow(b, -1, p), e, p)
    powers = {pow(gen, k, p): k for k in range(h)}
    assert len(powers) == h and pow(gen, h, p) == 1
    A, B = [powers[pow(x, e, p)] for x in (a, b)]
    assert (A - B) % h == 1
    for t in (a, b):
        for unit in (1, -1, i, -i):
            assert pow(t * unit, e, p) == pow(t, e, p)
    return {
        "order": h,
        "p": p,
        "i": i,
        "power": e,
        "roots": [a, b],
        "generator": gen,
        "exponents": [A, B],
    }


def control(h):
    # exponents mod 2h, primitive hth root has exponent 2 and minus one h.
    def read(w, s, t):
        return sorted(
            (a + j) % (2 * h) for a, j in zip(w, (0, 2 * s, 2 * t, 2 * (s + t)))
        )

    unique = 0
    for a, b in combinations(product([0, 1], repeat=2), 2):
        u, v = a[0], b[1]
        w = (0, h - 2 * u, h - 2 * v, 2 * h - 2 * u - 2 * v)
        z = tuple(t + h for t in w)
        assert all(read(w, *x) == read(z, *x) for x in (a, b))
        unique += 1
    return unique


def adaptive(n=70):
    assert not n % 35
    spectra = {
        tuple(sorted((0, u, v, (u + v) % n))) for u, v in product(range(n), repeat=2)
    }
    failures = Counter()
    for w in spectra:
        all_x = {x for x in permutations(w) if not (x[0] + x[3] - x[1] - x[2]) % n}
        bad = []
        for h in (7, 5):
            readings = {
                tuple(sorted((a + j * n // h) % n for j, a in enumerate(x)))
                for x in all_x
            }
            if len(readings) != len(all_x):
                assert all(not 2 * h * y % n for y in w)
                bad.append(h)
                failures[str(h)] += 1
        assert (5 if all(not 14 * y % n for y in w) else 7) not in bad
    if n == 70:
        assert len(spectra) == 2450 and failures == {"7": 20, "5": 12}
    return {"spectra": len(spectra), "ambiguous": dict(failures), "joint_ambiguous": 0}


def run():
    assert pow(6, 8, 17) == 16 and pow(-2, 8, 17) == 1
    cases = {}
    for name, h, t in [
        ("parabola", 7, [(0, 0), (1, 2), (3, 6)]),
        ("improved", 7, [(0, 0), (1, 1), (2, 3)]),
        ("integral", 28, [(0, 0), (1, 9), (2, 19)]),
        ("parabola_integral", 56, [(0, 0), (1, 2), (3, 6)]),
    ]:
        d = fast_det(h, t)
        A = coefficients(h, t)
        assert det_ring(A) == scale(d, -1)
        n = norm(d, h)
        v = smith7(A) if h == 7 else []
        if h == 7:
            expected = (
                [0, 0, 1, 1, 2, 2, 3, 4, 5]
                if name == "parabola"
                else [0, 0, 1, 1, 1, 1, 2, 2, 2]
            )
            assert v == expected and n == 7 ** sum(v)
        else:
            assert n == 1 and all(
                not prime_power(h // gcd(a - b, h))
                for x in zip(*t)
                for a, b in combinations(x, 2)
            )
        cases[name] = {
            "order": h,
            "pairs": t,
            "polar": divrem(d, cyclo(h))[1],
            "norm": n,
            "orders": v,
        }
    return {
        "gaussian": [
            gaussian(*p)
            for p in [(7, 29, 12), (15, 61, 11), (28, 113, 15), (56, 673, 58)]
        ],
        "two_reading_aliases": control(7),
        "orders": cases,
        "obstruction_20": h20(),
        "adaptive": adaptive(),
    }
