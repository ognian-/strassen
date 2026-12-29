"""The Legendre period, the higher polynomial and two invariant measurements."""

from hashlib import sha256
from itertools import product
from math import comb, isqrt


def old_panel(root):
    names = {
        "work-65.md": "2f3bf987d032a0fcc349c55a450d7fc4ef8c39ad37c923a6fe0a8a404446d987",
        "apoly/realization_monodromy.py": "b6b58c0b7a8ea93903b4210df5be6661a6efedd77ed370e4c16bb8c3aa1fed02",
        "experiments/exp80_realization_monodromy.py": "fcbdb012a64060465320c4bb0fb50621359ec9a13e5d0d55c62b3b1d291111a5",
    }
    assert all(
        sha256((root / name).read_bytes()).hexdigest() == v for name, v in names.items()
    )
    source = (root / "apoly/realization_monodromy.py").read_text()
    assert "SIGMA0_MATRIX: Matrix2 = ((1, 1), (0, 1))" in source
    assert "SIGMA1_MATRIX: Matrix2 = ((1, 0), (-1, 1))" in source
    return sorted(names)


def higher(p):
    # Coefficients in t, matrix in row order. q=t-t^2.
    H = [(1, 0, 0, 1)]
    for n in range(p):
        G = [[0] * 4 for _ in range(n + 2)]
        for j, h in enumerate(H):
            for i, a in enumerate(h):
                G[j][i] += a * (j - n)
                G[j + 1][i] += a * (2 * n - j)
            for i in [0, 2]:
                G[j + 1][i] += h[i + 1] * pow(4, -1, p)
                G[j][i + 1] += h[i]
                G[j + 1][i + 1] += h[i + 1] - h[i]
        H = [tuple(x % p for x in h) for h in G]
    return H


def hasse(p):
    return [comb((p - 1) // 2, i) ** 2 % p for i in range((p + 1) // 2)]


def prediction(p):
    P = hasse(p)
    v = [(a, i * a) for i, a in enumerate(P)]
    d = [[0] * 4 for _ in range(p + 1)]
    for (i, (a, b)), (j, (c, e)) in product(enumerate(v), repeat=2):
        for k, r in enumerate((-a * e, a * c, -b * e, b * c)):
            d[i + j][k] -= r
            d[i + j + 1][k] += r
    return [tuple(x % p for x in h) for h in d]


def slopes(p):
    P = hasse(p)
    ans = {}
    for t in range(2, p):
        a, b = 0, 0
        for j in range(len(P) - 1, -1, -1):
            a = (a * t + P[j]) % p
            b = (b * t + j * P[j]) % p
        assert a or b
        ans[t] = b * pow(a, -1, p) % p if a else -1
    return ans


def local(p):
    a = hasse(p)
    assert a == [comb(2 * k, k) ** 2 * pow(16, -k, p) % p for k in range(len(a))]
    assert sum(a) % p == (-1) ** (len(a) - 1) % p
    assert higher(p) == prediction(p)
    v = slopes(p)
    w = [p - 1, 2, pow(2, -1, p)]
    h = [v[t] for t in w]
    if p % 4 == 1:
        assert h == [(-pow(4, -1, p)) % p, (-pow(2, -1, p)) % p, 0]
        assert len(set(h)) == 3
    else:
        assert set(h) == {-1}
    chosen = [w[0]]
    if p > 3:
        t = next(t for t, x in v.items() if x != -1)
        for u in (
            t,
            pow(t, -1, p),
            1 - t,
            1 - pow(t, -1, p),
            pow(1 - t, -1, p),
            t * pow(t - 1, -1, p),
        ):
            if v[u % p] not in {v[r] for r in chosen}:
                chosen.append(u % p)
            if len(chosen) == 3:
                break
        assert len(chosen) == 3
    return {
        "prime": p,
        "slopes": len(set(v.values())),
        "hasse_roots": sum(s < 0 for s in v.values()),
        "harmonic": h,
        "test": [[t, v[t]] for t in chosen],
    }


def kernel(A, p):
    n = len(A[0])
    rows = {}
    for col in A:
        for i in range(n):
            if col[i] % p == 0:
                continue
            if i not in rows:
                u = pow(col[i], -1, p)
                rows[i] = [x * u % p for x in col]
                break
            a = col[i]
            col = [(x - a * t) % p for x, t in zip(col, rows[i])]
    return n - len(rows)


def shear_rows(d, p, steps):
    for up, c in [(True, 2), (False, -2)]:
        for target in range(d + 1):
            row = []
            for j in range(d + 1):
                k = j - target if up else target - j
                n = j if up else d - j
                row.append(
                    comb(n, k) * pow(c, k, p) % p if 0 < k <= min(n, steps) else 0
                )
            yield row


def dickson(d, p):
    return sum((d - a * (p + 1)) % (p * (p - 1)) == 0 for a in range(d // (p + 1) + 1))


def both(d, p):
    full = kernel(list(shear_rows(d, p, d)), p)
    assert full == dickson(d, p)
    jets = kernel(list(shear_rows(d, p, 1)), p)
    assert jets == (d // p + 1 if d % p == 0 else 0)
    # Keep every divided coefficient separately. A coefficient test
    # forces each monomial it moves to have zero input coefficient.
    filtered = []
    j = 1
    while j <= max(d, p):
        cnt = sum(
            not any(comb(n, k) % p for n in [i, d - i] for k in range(1, min(n, j) + 1))
            for i in range(d + 1)
        )
        assert cnt == (d // (p * j) + 1 if d % (p * j) == 0 else 0)
        meet = dickson(d // (p * j), p) if d % (p * j) == 0 else 0
        if d <= p * p + p + 1 and j <= p:
            aug = list(shear_rows(d, p, d))
            k = 1
            while k <= j:
                aug.extend(test_rows(d, p, k))
                k *= p
            assert kernel(aug, p) == meet
        filtered.append((j, cnt, meet))
        j *= p
    return d, full, jets, filtered


def test_rows(d, p, k):
    # Include the nonzero scalar y^k in the upper shear test.
    return [
        [(comb(a, k) % p if a == i else 0) for a in range(d + 1)]
        for i in range(k, d + 1)
    ]


def orders(D, p, f=1):
    q = p**f
    exp = []
    j = 1
    while j <= D:
        exp.append(j)
        j *= p
    pure = 2 * len(exp)
    prefix = [x for x in exp if x * (q + 1) <= D]
    pairs = [
        (x, y)
        for i, x in enumerate(exp)
        for j, y in enumerate(exp)
        if i < j and (j - i) % f == 0 and x + y <= D
    ]
    assert all(x in prefix or y in prefix for x, y in pairs)
    cliques = []
    for r in range(f):
        M = exp[r::f]
        b = sum(x in prefix for x in M)
        if b:
            C = M[: b + 1]
            assert len(C) == b + 1 and all(
                (x, y) in pairs for x in C for y in C if x < y
            )
            cliques.append(C)
    assert sum(len(c) - 1 for c in cliques) == len(prefix)
    return {
        "limit": D,
        "field_size": q,
        "alone": pure,
        "after_group": prefix,
        "pairs": len(pairs),
        "cliques": cliques,
    }


def check_punctures():
    def mul(A, B):
        return tuple(
            tuple(sum(u * v for u, v in zip(row, col)) for col in zip(*B)) for row in A
        )

    A = ((1, 1), (0, 1))
    B = ((1, 0), (-1, 1))
    g = mul(mul(B, mul(A, A)), ((1, 0), (1, 1)))
    h = mul(B, B)
    inf = ((-1, -2), (0, -1))
    assert g == ((3, 2), (-2, -1))
    assert mul(mul(g, h), inf) == ((1, 0), (0, 1))
    return [g, h, inf]


def run():
    data = [
        local(p) for p in range(3, 132, 2) if all(p % q for q in range(2, isqrt(p) + 1))
    ]
    actions = {}
    for p in [3, 5, 7, 11, 13]:
        degrees = sorted(set(range(2 * p + 4)) | {p * (p - 1), p * p, p * p + p + 1})
        r = [both(d, p) for d in degrees]
        actions[p] = {
            "count": len(r),
            "selected": [row for row in r if row[0] in [p, p + 1, p * (p - 1), p * p]],
        }
    prices = [
        orders(D, p, f)
        for p, f in [(3, 1), (3, 2), (5, 1), (7, 1), (7, 3)]
        for D in [10, 100, 1000, 1000000]
    ]
    return {
        "prices": prices,
        "higher": data,
        "work65": check_punctures(),
        "comparisons": actions,
    }
