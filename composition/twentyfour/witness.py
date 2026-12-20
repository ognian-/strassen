"""Recover separate endpoint changes from a pooled jet and a minimum common menu."""

from collections import Counter, defaultdict
from itertools import combinations, product
from math import comb, gcd
from time import perf_counter

from .jets import (
    SIZES,
    VALUES,
    convolution,
    forward,
    inverse,
    profile,
    smith,
    theorem,
    val,
)


def tangent(a, b, j):
    """Integer columns of 6^(3j) times the derivative of the truncated inverse."""
    A, B = [], []
    for i in range(1, j + 1):
        ua = ub = 0
        for k in range(i + 1):
            c = comb(j + k - 1, k) * comb(j + i - k - 1, i - k)
            if k:
                ua += c * k * a ** (k - 1) * b ** (i - k)
            if k < i:
                ub += c * (i - k) * a**k * b ** (i - k - 1)
        A.append(ua * 6 ** (j - i))
        B.append(ub * 6 ** (j - i))
    # Independent first-order forward check, with epsilon^2 = 0.
    from .jets import inverse

    def factor(t):
        return [comb(j, i) * (-t) ** i * 6 ** (j - i) for i in range(j + 1)]

    def dx(t):
        return [0] + [-i * comb(j, i) * (-t) ** (i - 1) * 6 ** (j - i) for i in range(1, j + 1)]

    g = forward(a, b, j)
    s = [v * 6 ** (j - i) for i, v in enumerate(inverse(a, b, j))]
    for col, dg in ((A, convolution(dx(a), factor(b), j)), (B, convolution(factor(a), dx(b), j))):
        assert all(x + y == 0 for x, y in zip(convolution(g, [0] + col, j), convolution(dg, s, j)))
    return A, B


def observations(A, B, p, k, same):
    q = p**k
    ea = max(0, k - min(val(x, p) for x in A))
    eb = max(0, k - min(val(x, p) for x in B))
    M = [[x + y] if same else [x, y] for x, y in zip(A, B)]
    dims = smith(M, p, k)
    loss = (max(ea, eb) if same else ea + eb) - sum(k - v for v in dims)
    # Enumerate physical input amplitudes, retaining only distinct observable
    # summands. Multiple input representatives may give the same answer.
    groups = defaultdict(set)
    left = [tuple(x * h % q for x in A) for h in range(q)]
    right = [tuple(x * h % q for x in B) for h in range(q)]
    for h, second_value in ((i, i) for i in range(q)) if same else product(range(q), repeat=2):
        pooled = tuple((x + y) % q for x, y in zip(left[h], right[second_value]))
        groups[pooled].add((left[h], right[second_value]))
    assert len(groups) == p ** sum(k - v for v in dims)
    assert all(len(s) == p**loss for s in groups.values())
    if not loss:
        return loss, [], None
    zero = groups[(0,) * len(A)]
    good = [i for i in range(len(A)) if len({x[i] for x, y in zero}) == len(zero)]
    assert good == [i for i, x in enumerate(A) if val(x, p) == k - ea]
    assert all(len({x[i] % (q // p) for x, y in zero}) < len(zero) for i in range(len(A)))
    for pooled, L in groups.items():
        seen = set()
        for x, y in L:
            key = x[good[0]]
            assert key not in seen
            seen.add(key)
            assert tuple((v - u) % q for u, v in zip(x, pooled)) == y
    return loss, good, sorted(zero)[1]


def rank2(m):
    a, b, c, d = m
    return 2 if a * d != b * c else int(any(m))


def support_control():
    diagonal = (2, 0, 0, 3)
    records = []
    for q in (2, 3, 6):
        local = []
        for full in (False, True):
            for H in range(13):
                pool = [
                    ([v for v in range(-H, H + 1) if (x - v) % q == 0] if full or x else [0])
                    for x in diagonal
                ]
                good = [v for v in product(*pool) if rank2(v) == 1]
                if good:
                    local.append([H, len(good), min(good)])
                    break
            else:
                local.append(None)
        records.append([q, local])
    pilot = (8, 6, 12, 9)
    assert rank2(pilot) == 1 and all((x - v) % 6 == 0 for x, v in zip(diagonal, pilot))
    return dict(pilot=pilot, minimum=records)


def evaluate(A, B, k, same):
    out = []
    need = []
    for p in (2, 3):
        loss, good, alt = observations(A, B, p, k, same)
        out.append([p, loss, good])
        if loss:
            need.append(set(good))
    common = sorted(set.intersection(*need)) if need else []
    count = 0 if not need else 1 if common else 2
    menu = [common[0]] if common else sorted({min(x) for x in need})
    assert len(menu) == count
    # Reconstruct a common signed input using the very same selected addresses.
    N = 6**k
    u, v = -7, -7 if same else 11
    pooled = [(a * u + b * v) % N for a, b in zip(A, B)]
    separate = [A[i] * u % N for i in menu]
    reconstructed = []
    for p in (2, 3):
        q = p**k
        for x, y in ((i, i) for i in range(q)) if same else product(range(q), repeat=2):
            if all((t - x * a - y * b) % q == 0 for a, b, t in zip(A, B, pooled)) and all(
                (A[i] * x - t) % q == 0 for i, t in zip(menu, separate)
            ):
                reconstructed.append([x, y])
                break
        else:
            raise AssertionError("no compatible amplitude")
    q, r = 2**k, 3**k
    h, second_value = [(a + q * ((b - a) * pow(q, -1, r) % r)) % N for a, b in zip(*reconstructed)]
    assert all((h - u) * a % N == (second_value - v) * b % N == 0 for a, b in zip(A, B))
    return [k, same, out, menu, [h, second_value]]


def transfers(a, b, A, B, menu, k, same):
    """Reverse test on actual last digits with common denominator at both primes."""
    j = len(A)
    N = 6**k
    bounds = [theorem(a, b, j, p)[-1] for p in (2, 3)]
    C = 2 ** bounds[0] * 3 ** bounds[1]
    f = forward(a, b, j)

    def tower(u, v):
        x, y = a + N * u, b + N * v
        S = inverse(x, y, j)
        assert [profile(S, p)[-1] for p in (2, 3)] == bounds
        g = forward(x, y, j)
        assert all((h - second_value) % N == 0 for h, second_value in zip(g, f))
        top = tuple(C * w // 6 ** (2 * j + i) for i, w in enumerate(S))
        assert convolution(g, top, j) == [C] + [0] * j
        return tuple(v % N for v in top)

    rows = []
    digits = ((i, i) for i in range(6)) if same else product(range(6), repeat=2)
    for u, v in digits:
        left = tuple(u * x % N for x in A)
        right = tuple(v * x % N for x in B)
        pooled = tuple((x + y) % N for x, y in zip(left, right))
        full = pooled, tuple(left[i] for i in menu)
        rows.append(((u, v), pooled, full, (left, right), tower(u, v)))

    def failure(src, dst):
        seen = {}
        for r in rows:
            x = seen.setdefault(r[src], r)
            if x[dst] != r[dst]:
                return x[0], r[0]
        return None

    assert not failure(2, 3)
    if not failure(1, 4):
        compressed = []
    else:

        def good(i):
            seen = {}
            for digits, h, _, (x, y), top in rows:
                if seen.setdefault((h, x[i]), top) != top:
                    return False
            return True

        one = next((i for i in range(j) if good(i)), None)
        if one is not None:
            compressed = [one]
        else:
            assert len(menu) == 2 and not failure(2, 4)
            compressed = menu
    return [len({r[4] for r in rows}), failure(1, 4), failure(2, 4), failure(4, 3), compressed]


def run(times, inputs):
    logs = []
    hist = Counter()
    changes = Counter()
    for j in SIZES:
        start = perf_counter()
        for a, b in product(VALUES, repeat=2):
            A, B = tangent(a, b, j)
            minor = gcd(*(A[i] * B[h] - A[h] * B[i] for i, h in combinations(range(j), 2)))
            assert bool(minor) == (a != b)
            content = gcd(*A, *B)
            checks = []
            for normalized in (False, True):
                d = content if normalized else 1
                u, v = [[x // d for x in col] for col in (A, B)]
                rows = []
                for k, same in product((1, 2, 3), (False, True)):
                    data = evaluate(u, v, k, same)
                    hist[normalized, same, int(a == b), len(data[3])] += 1
                    if normalized:
                        z = transfers(a, b, u, v, data[3], k, same)
                        assert not z[2]
                        changes[same, int(bool(z[1])), int(bool(z[2])), int(bool(z[3]))] += 1
                        data.append(z)
                    rows.append(data)
                checks.append(rows)
            logs.append(
                dict(
                    j=j, a=a, b=b, left=A, right=B, minor_gcd=minor, content=content, checks=checks
                )
            )
        times[str(j)] = perf_counter() - start
    return dict(
        control=support_control(),
        hist=sorted(hist.items()),
        transfers=sorted(changes.items()),
        logs=logs,
    )
