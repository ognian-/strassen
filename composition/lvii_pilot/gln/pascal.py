"""The full Lucas product, local elementary divisors and the nested row witnesses."""

import hashlib
import json
from collections import Counter
from itertools import combinations
from math import comb, factorial


def order(a, p):
    if not a:
        raise ValueError("use a precision bound for zero")
    c = 0
    while a % p == 0:
        a //= p
        c += 1
    return c


def cap(a, p, ell):
    return min(order(a, p), ell) if a else ell


def product(a, b):
    c = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                c[i + j] += x * y
    return c


def power(a, k):
    f = [1]
    for _ in range(k):
        f = product(f, a)
    return f


def jet(p, b):
    return [b**p - b, *(comb(p, i) * b ** (p - i) for i in range(1, p + 1))]


def toeplitz(f, m, d):
    return [
        [f[i - j] if 0 <= i - j < len(f) else 0 for j in range(d)] for i in range(m)
    ]


def smith(A, p, ell):
    """Exponents < ell only. A least-order pivot allows unit row elimination."""
    mod = p**ell
    A = [[x % mod for x in row] for row in A]
    out = []
    while A and A[0]:
        h, i, j = min(
            (
                (cap(a, p, ell), i, j)
                for i, row in enumerate(A)
                for j, a in enumerate(row)
                if a
            ),
            default=(ell, 0, 0),
        )
        if h == ell:
            break
        row = A.pop(i)
        u = row.pop(j)
        d = p**h
        unit = pow(u // d, -1, mod)
        for v in A:
            x = v.pop(j)
            if x:
                assert x % d == 0
                t = unit * (x // d) % mod
                for l, w in enumerate(row):
                    v[l] = (v[l] - t * w) % mod
        out.append(h)
    assert out == sorted(out)
    return out


def checks(m, b, k):
    """Ordinary monomial columns of check, using Euclidean division in Z[X]."""
    if b is None:
        return [[int(i == j and j >= k) for i in range(m)] for j in range(m)]
    rem = [comb(k, j) * (-b) ** (k - j) for j in range(k + 1)]
    columns = []
    for j in range(m):
        a = [int(i == j) for i in range(m)]
        for t in range(j - k, -1, -1):
            c = a[t + k]
            for i, y in enumerate(rem):
                a[t + i] -= c * y
        columns.append(a)
    return columns


def original(n, q, p, k, K, b):
    """Multiply the three factors, working columnwise in the unshifted basis."""
    assert n >= 1 and q >= p >= 1 and min(k, K) >= 0
    m = n * q
    outer = checks(m, b, K)
    columns = []
    for r, v in enumerate(checks(n, b, k)):
        for s in range(q):
            a = [0] * m
            for i, y in enumerate(v):
                w = int(i == r) - y
                if w:
                    for j, z in enumerate(outer[p * i + s]):
                        a[j] += w * z
            columns.append(a)
    return list(map(list, zip(*columns, strict=True)))


def interactions(x, S, p):
    return sum(order(x - y, p) for y in S if y != x)


def energy(S, p, h):
    """Energy relative to the first k positions, computed from the occupancies."""
    a = len(S)
    t = h * (sum(S) - comb(a, 2)) - sum(order(factorial(i), p) for i in range(a))
    b = p
    while b <= max(S, default=0):
        t += sum(comb(z, 2) for z in Counter(x % b for x in S).values())
        b *= p
    return t


def schedule(m, k, p, h):
    """Append one row at a time, retaining an optimal minor at every size."""
    assert m >= 0 and k >= 0 and h >= 1
    S = set(range(k))
    cost = {x: h * x + interactions(x, S, p) for x in S if x < m}
    powers = []
    rows = []
    for x in range(k, k + m):
        if x < m:
            a = x
            price = 0
        else:
            c = h * x + interactions(x, S, p)
            price, a = min((c - order(x - y, p) - v, y) for y, v in cost.items())
            S.remove(a)
            S.add(x)
            del cost[a]
            for y in cost:
                cost[y] += order(y - x, p) - order(y - a, p)
        rows.append(a)
        powers.append(price)
    assert sorted(rows) == list(range(m))
    assert powers == sorted(powers) and sum(powers) == k * m * h
    return powers, rows


def block_test(m, k, p, h):
    prices, rows = schedule(m, k, p, h)
    B = toeplitz(power([p**h, 1], k), m, m)
    assert smith(B, p, k * m * h + 1) == prices
    count = 0
    for j in range(1, m + 1):
        all_rows = range(min(m, k + j))
        cand = [
            energy(set(range(k + j)) - set(R), p, h) for R in combinations(all_rows, j)
        ]
        award = set(range(k + j)) - set(rows[:j])
        assert energy(award, p, h) == min(cand) == sum(prices[:j])
        count += len(cand)
    return count


def trinomial(p, h):
    return [p**h, p, *([0] * (p - 2)), 1]


def model(p, b, k, ell):
    """Return a shift, stride, height or a polynomial when two slopes interact."""
    h = cap(b**p - b, p, ell)
    if b % p == 0 or h == 1:
        return 0, p, h, None
    if h == ell:
        return k, p - 1, 1, None
    return 0, 1, h, power(trinomial(p, h), k)


def profile(n, q, p, k, K, b, ell):
    assert q >= p >= 2 and n >= 1 and ell >= 1 and k >= 0 and K >= 0
    if b is None:
        r = min(n, k)
        return [0] * max(0, p * (r - 1) + q - K) if r else []
    if n <= k:
        return []
    d = p * (n - 1 - k) + q
    shift, step, h, f = model(p, b, k, ell)
    m = max(0, min(K, p * k + d) - shift)
    if f:
        return smith(toeplitz(f, m, m), p, ell)[:d]
    powers = []
    for r in range(min(step, m)):
        length = (m - r + step - 1) // step
        powers += schedule(length, k, p, h)[0]
    return sorted(t for t in powers if t < ell)[:d]


def cutoff(p, b, k, ell):
    """Largest K giving zero for n>k and a finite marked point."""
    shift, step, h, f = model(p, b, k, ell)
    if f:
        return next(i for i, t in enumerate(f) if t % p**ell)
    j = max(t for t in range(k + 1) if h * t + order(comb(k, t), p) < ell)
    return shift + step * (k - j)


def full_test(n, q, p, k, K, b, ell):
    A = original(n, q, p, k, K, b)
    actual = smith(A, p, ell)
    guess = profile(n, q, p, k, K, b, ell)
    assert actual == guess, (n, q, p, k, K, b, ell, actual, guess)
    if b is not None and n > k:
        assert bool(actual) == (K > cutoff(p, b, k, ell))
        f = power(jet(p, b), k)
        d = p * (n - k - 1) + q
        assert actual == smith(toeplitz(f, K, d), p, ell)
        # Control the truncation theorem separately from the height model.
        assert actual == smith(toeplitz(f, K, K), p, ell)[:d]
    return actual


def carries(p, k):
    return [order(comb(k, j), p) for j in range(k + 1)]


def records(prices, h):
    best = None
    ans = []
    for j in range(len(prices) - 1, -1, -1):
        w = h * j + prices[j]
        if best is None or w < best:
            ans.append(j)
            best = w
    return ans[::-1]


def minimum_height(p, k):
    e = 0
    while p ** (e + 1) <= k:
        e += 1
    return 1 + max(e - order(k + 1, p), 0)


def run():
    totals = Counter()
    sha = hashlib.sha256()
    for p in (2, 3, 5, 7):
        for k in range(1, 161):
            costs = carries(p, k)
            h = minimum_height(p, k)
            assert len(records(costs, h)) == k + 1
            if h > 1:
                assert len(records(costs, h - 1)) < k + 1
            totals["carry_rows"] += 1
        for m in range(1, 8):
            for k in range(9):
                for h in (1, 2):
                    totals["choices"] += block_test(m, k, p, h)
                    totals["blocks"] += 1
    examples = []
    for p, k, ell, b in (
        (3, 4, 2, 2),
        (3, 4, 2, 1),
        (3, 4, 2, 0),
        (3, 3, 2, 2),
        (2, 3, 3, 5),
        (3, 8, 3, 8),
        (2, 7, 11, 2),
    ):
        n, q = k + 1, p
        L = cutoff(p, b, k, ell)
        assert not full_test(n, q, p, k, L, b, ell)
        first = full_test(n, q, p, k, L + 1, b, ell)
        f = power(jet(p, b), k)
        assert f[L] % p**ell
        examples.append(
            {
                "p": p,
                "k": k,
                "precision": ell,
                "mark": b,
                "threshold": L,
                "sufficient": p * max(0, k - ell),
                "next": first,
                "leading_integer": f[L],
            }
        )
    cases = []
    for p in (2, 3, 5):
        for b in (None, -1, 0, 1, 2, p, p * p, 1 - p**2):
            for k in range(4):
                for e in (0, 1, 2):
                    n = k + e
                    if not n:
                        continue
                    q = p + (k + e) % 2
                    for K in sorted({0, 1, k * p, k * p + 1, n * q, n * q + 2, p + 2}):
                        cases.append((n, q, p, k, K, b, 5))
    for p in (2, 3, 5):
        for h in (2, 3):
            for b in (1 - p**h, 1 + p**h, 1 + (p + 1) * p**h):
                for k in (3, 4):
                    for K in (p + 1, k * p - 1, k * p + 1):
                        cases.append((k + 1, p, p, k, K, b, 12))
    for c in sorted(set(cases), key=repr):
        n, q, p, k, K, b, ell = c
        exponents = full_test(*c)
        sha.update(json.dumps([c, exponents]).encode() + b"\n")
        totals["matrix"] += 1
        if n > k and b is not None:
            totals["finite"] += 1
            totals["tall"] += int(K > p * (n - k - 1) + q)
            totals["two_slopes"] += int(model(p, b, k, ell)[-1] is not None and k > 0)
        elif b is None:
            totals["infinite"] += 1
        else:
            totals["zero_input"] += 1
    nested = []
    for p, m, k, h in ((2, 3, 7, 1), (3, 3, 8, 1), (2, 20, 32, 1), (3, 27, 24, 2)):
        price, row = schedule(m, k, p, h)
        nested.append({"p": p, "m": m, "k": k, "h": h, "spectrum": price, "rows": row})
    observed = []
    for k in (11, 13, 16, 19, 31, 32):
        costs = carries(2, k)
        observed.append(
            {
                "k": k,
                "costs": costs,
                "minimum_height": minimum_height(2, k),
                "visible_at_one": records(costs, 1),
            }
        )
    return {
        "cases": dict(totals),
        "profiles_sha256": sha.hexdigest(),
        "thresholds": examples,
        "nested": nested,
        "observers": observed,
    }
