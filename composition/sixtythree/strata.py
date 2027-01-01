"""LXIII. Finite checks for the real, Kummer and graph comparisons."""

import json
from itertools import combinations, product
from math import comb, gcd, isqrt
from pathlib import Path

from ._write import emit


def grassmann():
    # A term indexed j in P_n has b-degree j and w-degree n-2j.
    P = [{0}, {0}]
    tests = []
    for n in range(2, 34):
        P.append(P[-1] ^ {j + 1 for j in P[-2]})
        assert P[n] == {j for j in range(1 + n // 2) if comb(n - j, j) % 2}
        if n % 2 == 0:
            continue
        d = n - 1
        assert 0 in P[n] and all(n - 2 * j > 0 for j in P[n])
        for m in range(2, 12, 2):
            assert 2 ** (d // 2 - 1) * (m // 2) ** (d // 2) == m ** (d // 2) // 2
        tests.append((d, sorted(P[n])))
    products = 0
    for k in range(1, 6):
        for deg in product([2, 4, 6], repeat=k):
            terms = [
                deg[:j] + (0,) + deg[j + 1 :]
                for j, h in enumerate(deg)
                if h == min(deg)
            ]
            assert len(set(terms)) == len(terms) > 0
            products += 1
    return {"ruling_tests": tests, "product_multidegrees": products}


def half_at_thirteen():
    p = 13

    def check(P):
        x, y = P
        assert (y * y - x**3 + 25 * x) % p == 0

    def chord(P, Q):
        x, y = P
        z, w = Q
        m = (
            (3 * x * x - 25) * pow(2 * y, -1, p)
            if P == Q
            else (w - y) * pow(z - x, -1, p)
        ) % p
        u = (m * m - x - z) % p
        return u, (m * (x - u) - y) % p

    R, S = [((-10 + 5 * i) % p, (25 + 25 * i) % p) for i in (5, 8)]
    A, B, C = (8, 0), (5, 0), (0, 0)
    assert chord(R, (S[0], -S[1])) == A and chord(A, B) == C
    halves = [R, S, chord(R, B), chord(R, C)]
    assert len(set(halves)) == 4
    for x in halves:
        check(x)
        assert chord(x, x) == (9, 6)
    for x, y in (A, B, C):
        check((x, y))
        assert (-x % p, 5 * y % p) == (B if x == 8 else A if x == 5 else C)
    return halves


def deadlines():
    # A=2, C=1, B=3. The second label bit records the fixed point C.
    def turn(x, e):
        return x ^ (e * (x >> 1))

    records = []
    for mode in ("origins", "orientation", "common", "independent"):
        keys = [
            (i, j, r)
            for i, j, r in product(range(2), range(2), range(4))
            if (mode == "independent" or i == j)
            and (mode != "orientation" or not r)
            and (mode != "origins" or not i)
        ]
        for promise in (False, True):

            def message(i, j, r, promise=promise):
                if not promise:
                    return i, j, r
                return i ^ j, (r & 1) ^ (j * (1 ^ (r >> 1)))

            replies = {}
            blocks = set()
            late = {}
            for key in keys:
                i, j, r = key
                block = message(*key)
                blocks.add(block)
                for x, y in product(range(4), repeat=2):
                    D = turn(x, i) ^ turn(y, j) ^ r
                    if promise and D < 2:
                        continue
                    assert replies.setdefault((block, x, y), D) == D
                    late.setdefault((x, y), set()).add(D)
            # At a fixed first bit of the relative origin, distinct maps on
            # this common domain force different early messages.
            clique = [k for k in keys if not promise or k[2] < 2]
            reps = {message(*k): k for k in clique}
            assert set(reps) == blocks
            for b, c in combinations(blocks, 2):
                assert any(
                    (b, x, y) in replies
                    and (c, x, y) in replies
                    and replies[b, x, y] != replies[c, x, y]
                    for x, y in late
                )
            records.append(
                (mode, promise, len(blocks), max(len(z) for z in late.values()))
            )
    return records


def unit_digit(p, x):
    assert x % p
    n = x ** (p - 1) - 1
    order = 0
    while n % p == 0:
        order += 1
        n //= p
    return (p, x, order, n * pow(p - 1, -1, p) % p)


def regulators():
    # Exact scroll scale and the two normalized contractions.
    D = 4 * 33**4

    def graph(t):
        A = t * t + 13 * t + 49
        B = t * t + 5 * t + 1
        D0 = t**4 + 14 * t**3 + 63 * t * t + 70 * t - 7
        return A * B**3 - D0**2

    # Degree <=8, nine evaluations.
    assert all(graph(t) == 1728 * t for t in range(9))
    # Weighted action of composition by G on P, G.
    for a, b in product(range(-5, 6), repeat=2):
        c, d = 7 * b, a
        assert (7 * d, c) == (7 * a, 7 * b)
        assert 6 * c * c + 42 * d * d == 7 * (6 * a * a + 42 * b * b)
    # The quadratic coefficient field at 13 has basis (1,s), s^2=7.
    p = 13
    mod = p * p
    assert all(h * h % p != 7 for h in range(p))

    def mul(z, w):
        return (
            (z[0] * w[0] + 7 * z[1] * w[1]) % mod,
            (z[0] * w[1] + z[1] * w[0]) % mod,
        )

    a = tuple(j * pow(-3, -1, mod) % mod for j in (11, 4))
    assert mul(a, (2, -1)) == (2, 1) and mul(a, (a[0], -a[1])) == (1, 0)
    r = (1, 0)
    for _ in range(14):
        r = mul(r, a)
    assert r == (1, 26) and pow(5, 12, mod) == 14
    return {
        "scroll_gram": [D, D],
        "k3_gram": [6, 42],
        "digits": [
            unit_digit(p, x) for p in (3, 5, 7, 13) for x in (5, 7, 35) if x % p
        ],
        "norm_one_mod_169": a,
        "fourteenth_power": r,
    }


def scroll_prices():
    archive = (
        Path(__file__).resolve().parents[2] / "artifacts/campaign61/scroll_normal.json"
    )
    S = json.loads(archive.read_text())
    g = S["families"][0]["gram"]
    cross = S["cross"]
    plus = [(g[h], g[h - 2]) for h in range(33)]
    minus = [(cross[-h], cross[2 - h]) for h in range(33)]
    assert [plus[i] for i in [0, 2, 32, 3, 1, 12]] == [
        (4, 0),
        (0, 4),
        (1, 0),
        (0, 1),
        (1, 1),
        (-2, 1),
    ]

    def max_line(rows, p):
        def det(x, y):
            d = x[0] * y[1] - x[1] * y[0]
            return d % p if p else d

        return max(sum(det(x, y) == 0 for y in rows) for x in rows)

    out = {}
    for stock, V in (("plus", plus), ("minus", minus), ("both", plus + minus)):
        stats = []
        for r in (1, 2):
            rows = [(s * x, s * y) for s in (1, -1)[:r] for x, y in V]
            left = sorted(
                (v for v in rows if v[0] % 2 and not v[1] % 2), key=lambda v: abs(v[1])
            )
            right = sorted(
                (v for v in rows if v[1] % 2 and not v[0] % 2), key=lambda v: abs(v[0])
            )
            diag = [v for v in rows if v[0] % 2 and v[1] % 2]
            assert len(left) == len(right)
            u = sum(y == 0 for x, y in left)
            assert u == sum(x == 0 for x, y in right)
            z = len(diag)
            assert z <= u and len(left) <= 2 * u - z
            prefix = [
                v
                for i in range(len(left))
                for v in (
                    (left[i], right[i], diag[i]) if i < z else (left[i], right[i])
                )
            ]
            assert all(max(abs(x), abs(y)) <= 2 for x, y in prefix)
            prices = []
            for d in range(1, len(left) + z + 1):
                n = max((3 * d + 1) // 2, 2 * d - z)
                installed = prefix[:n]
                for prime in (2, 3, 5, 7, 0):
                    assert len(installed) - max_line(installed, prime) >= d
                prices.append(n)
            stats.append(
                {"units": u, "mixed": len(left) - u, "diag": z, "prices": prices}
            )
        out[stock] = stats
    return out


def parameter(N, M):
    assert gcd(N, M) == 1 and (N + M) % 2 == 1
    assert 8 * 8 * (2 * M) ** 2 < N * N + M * M
    places = [(13, 8), (13, 5), (709, 613), (709, 96)]
    if M > 1:
        places.extend([(5, 2), (17, 4)])
    samples = []
    for p, i in places:
        assert all(p % q for q in range(2, isqrt(p) + 1))
        assert not (i * i + 1) % p
        # Lift the selected Gaussian branch modulo p^2.
        (j,) = [k for k in range(i, p * p, p) if (k * k + 1) % (p * p) == 0]
        a = (M * j - N) * pow(N + M * j, -1, p * p) % (p * p)
        d = [a, (1 - a) % (p * p), a * pow(a - 1, -1, p * p) % (p * p)]
        assert all(x % p not in (0, 1) and (x + 1) % (p * p) for x in d)
        row = [int(x % p == p - 1) for x in d]
        assert sum(row) == 1
        samples.append((p, i, [x % p for x in d], row))
    required = {(0, 1, 0), (0, 0, 1)}
    if M > 1:
        required.add((1, 0, 0))
    for ell in (5, 13, 17, 709):
        assert {tuple(row) for p, _, _, row in samples if p != ell} == required
    return samples


def tests_on_chart():
    # Check the three coordinate changes and both conic/differential identities
    # after reduction in fields where the marked square root i is given.
    out = []
    for p, i in ((13, 5), (17, 4)):

        def L(a, x, p=p):
            return x * (x - 1) * (x - a) % p

        def div(a, b, p=p):
            return a * pow(b, -1, p) % p

        count = 0
        for a, x in product(range(2, p - 1), range(2, p)):
            if x == a:
                continue
            assert L(1 - a, 1 - x) == -L(a, x) % p
            assert L(div(a, a - 1), div(x, x - 1)) == div(
                L(a, x), (1 - a) * (x - 1) ** 4
            )
            assert L(div(1, a), div(1, x)) == div(L(a, x), a * x**4)
            assert (
                (x - a) * (a * x - 1) + (x - a) ** 2 - (a + 1) * (x - a) * (x - 1)
            ) % p == 0
        for a, t in product(range(2, p - 1), range(1, p)):
            if not ((1 - t * t) * (a + t * t) * (1 + a * t * t)) % p:
                continue
            x = div(a * t * t + 1, t * t + a)
            z = i * t * (x - a) % p
            assert z * z % p == (x - a) * (a * x - 1) % p
            xprime = div(2 * t * (a * a - 1), (t * t + a) ** 2)
            assert div(xprime * xprime, L(a, x)) == div(
                4 * t * t * (a + 1), (1 - t * t) * (a + t * t) * (1 + a * t * t)
            )
            assert div(-x * (x - 1) * z, L(a, x)) == -i * t % p
            count += 1
        out.append((p, count))
    return out


def run():
    return {
        "transfer": grassmann(),
        "halves": half_at_thirteen(),
        "deadlines": deadlines(),
        "regulators": regulators(),
        "prices": scroll_prices(),
        "arc": [parameter(32, 1), parameter(21154, 85)],
        "chart": tests_on_chart(),
    }


if __name__ == "__main__":
    emit(run)
