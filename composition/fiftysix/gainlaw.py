"""Contracting phases, interacting carries and graph observations."""

from collections import Counter
from itertools import product
from math import factorial, gcd
from time import perf_counter

from sympy import Matrix, eye

from ..lvi_pilot.calibration import valuation as val

MARKS = (
    (1, 2),
    (-1, 2),
    (3, 2),
    (-3, 2),
    (1, 4),
    (1, 3),
    (3, 5),
    *(
        (sign * (3 * m + 2), 2 * m)
        for t in range(1, 7)
        for m in ((1 << t) + 1,)
        for sign in (1, -1)
    ),
)


def phase(a, b, n):
    assert b % 2 == 0 and a % 2 and abs(a) < 2 * b
    q = 1 << n
    x = 0
    for _ in range(n + 1):
        x = (b * (1 + x * x) * pow(a, -1, q)) % q
    assert (b * (1 + x * x) - a * x) % q == 0
    return x


def poly(c, x):
    z = 0
    for v in reversed(c):
        z = z * x + v
    return z


def bits(x):
    return [int(y) for y in bin(x)[2:][::-1]]


def chart(x, beta, q):
    z = 0
    for b in bin(x)[2:]:
        z = (z * beta + int(b)) % q
    return z


def trace(a, b, n):
    v = [2, a]
    for _ in range(n - 1):
        v.append(a * v[-1] - b * b * v[-2])
    return v


def cyclic(a, b, n):
    P = Matrix(n, n, lambda i, j: int(j == (i + 1) % n))
    return int((b * (P * P + eye(n)) - a * P).det())


def path(a, b, n, offset):
    """Integer pair representing real parts in basis 1, sqrt(4b^2-a^2)."""
    ph = [(1, 0)]
    D = 4 * b * b - a * a
    for _ in range(n + offset):
        x, y = ph[-1]
        ph.append((a * x - D * y, x + a * y))
    # e^{ij theta}=(x+i sqrt(D)y)/(2b)^j
    total = n + offset
    B = (2 * b) ** total

    def reading(x):
        c = -4 * n * B
        u = 0
        for j in range(n):
            s = 2 * ((x >> (n - 1 - j)) & 1) - 1
            for t, horizontal, h in (
                (0, 1, 0),
                (j + offset, 1 + s, 2),
                (j + 1 + offset, 1 - s, -2),
                (0, 1, 0),
            ):
                f = (2 * b) ** (total - t)
                c += horizontal * ph[t][0] * f
                u -= h * ph[t][1] * f
        return c, u

    base, root = reading(0)

    def calibrated(x):
        z, r = reading(x)
        assert r == root and (z - base) % (1 << total) == 0
        return (z - base) >> total

    return calibrated


def validate(a, b):
    assert gcd(a, b) == 1 and abs(a) < 2 * b
    u = trace(a, b, 13)
    d = [0] + [cyclic(a, b, k) for k in range(1, 14)]
    assert d == [2 * b**j - u[j] for j in range(14)]
    w = [d[j] - b * d[j - 1] for j in range(1, 14)]
    assert w == [b * u[j - 1] - u[j] for j in range(1, 14)]
    report = {"determinants": d[1:], "coefficients": w, "v2b": val(b, 99)}
    for offset in (0, 1):
        for n in range(1, 10):
            g = path(a, b, n, offset)
            q = 1 << (n * report["v2b"])
            basis = [b**i * w[n + offset - 1 - i] for i in range(n)]
            data = [g(x) for x in range(1 << n)]
            assert all(
                y == sum(t * p for t, p in zip(bits(x), basis))
                for x, y in enumerate(data)
            )
            if b % 2:
                assert q == 1
                continue
            beta = phase(a, b, n * report["v2b"])
            sol = [z * pow(g(1), -1, q) % q for z in data]
            assert sol == [chart(x, beta, q) for x in range(1 << n)]
            assert len(set(sol)) == 1 << n
    return report


def carries(c):
    q = list(c)
    out = []
    for j in range(len(q) - 1):
        out.append(q[j] // 2)
        q[j + 1] += q[j] // 2
    t = q[-1] // 2
    while t:
        out.append(t)
        t //= 2
    while out and not out[-1]:
        out.pop()
    return out


def multiply(x, y):
    p = Counter(
        i + j
        for i in range(x.bit_length())
        if x >> i & 1
        for j in range(y.bit_length())
        if y >> j & 1
    )
    return [p[i] for i in range(max(p, default=0) + 1)]


def interaction(a, b):
    N = 128
    q = 1 << N
    beta = phase(a, b, N)
    v = val(5 * b - 2 * a, N)
    u = val(5 * b + 2 * a, N)
    assert val(beta - 2, N) == v and val(beta + 2, N) == u

    def verify(c):
        delta = chart(poly(c, 2), beta, q) - poly(c, beta)
        C = carries(c)
        assert (delta - (beta - 2) * poly(C, beta)) % q == 0
        if not C:
            assert not delta % q
            return -1
        assert C[-1] == 1
        # The resultant bound gives a valid stopping precision.
        t = val(delta, N)
        bound = v + (b ** (len(C) - 1) * sum(C) ** 2).bit_length() - 1
        assert bound < N and v <= t <= bound
        return t

    raw = [verify(c) for c in ([2], multiply(3, 3), [4])]
    assert raw == [v, v + 1, v + u]
    mul = Counter(verify(multiply(x, y)) for x, y in product(range(32), repeat=2))
    multi = Counter(verify(c) for c in product(range(5), repeat=4))
    return {
        "v": v,
        "minus": u,
        "predicted": raw,
        "products": sorted(mul.items()),
        "four_columns": sorted(multi.items()),
    }


def select(rows, cap):
    """Original generating row indices and Smith exponents modulo 2^cap."""
    q = 1 << cap
    active = list(enumerate(rows))
    use = []
    exponents = []
    while active and active[0][1]:
        t, i, j = min(
            (val(x, cap), i, j)
            for i, (_, r) in enumerate(active)
            for j, x in enumerate(r)
        )
        if t == cap:
            break
        ix, row = active.pop(i)
        use.append(ix)
        exponents.append(t)
        scale = pow(row[j] >> t, -1, q)

        def reduce(r, j=j, t=t, scale=scale, row=row):
            f = (r[j] >> t) * scale
            return [
                (x - f * y) % q
                for k, (x, y) in enumerate(zip(r, row, strict=True))
                if k != j
            ]

        active = [(i, reduce(r)) for i, r in active]
    return use, exponents


def tower(k, beta, cap=128):
    q = 1 << cap

    def evaluate(x):
        y = x if beta is None else chart(x, beta, q)
        return [pow(x, i, q) * pow(y, j, q) % q for i, j in product(range(k), repeat=2)]

    prev = [0]
    labels = [0]
    for depth in range(1, 2 * k * k + 1):
        nodes = [2 * x + bit for x in labels for bit in (0, 1)]
        take, profile = select([evaluate(x) for x in nodes], cap)
        labels = [nodes[i] for i in take]
        if prev == profile:
            assert len(profile) == (2 * k - 1 if beta is None else k * k)
            return {"depth": depth - 1, "orders": profile, "labels": labels}
        prev = profile
    raise AssertionError("lattice failed to stabilize")


def run(times, inputs):
    result = {}
    stamp = perf_counter()
    for a, b in MARKS:
        out = validate(a, b)
        if b % 4 == 2:
            out["carries"] = interaction(a, b)
            beta = phase(a, b, 128)
            out["quadratic"] = tower(2, beta)
            assert out["quadratic"]["orders"] == [0, 0, 1, out["carries"]["v"] + 1]
        result[f"{a}/{b}"] = out
    times["paths"] = perf_counter() - stamp
    for k in range(2, 7):
        stamp = perf_counter()
        data = {"diagonal": tower(k, None)}
        assert data["diagonal"]["orders"] == [
            val(factorial(i), 128) for i in range(2 * k - 1)
        ]
        for a, b in [(1, 2), (-1, 2), (11, 6), (17, 10)]:
            data[f"{a}/{b}"] = tower(k, phase(a, b, 128))
        result[f"degree{k}"] = data
        times[f"graph{k}"] = perf_counter() - stamp
    return result
