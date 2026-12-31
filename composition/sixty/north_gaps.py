"""A constructible split inside each adjacent pair of the disclosed seam grid."""

from fractions import Fraction as Q

from .north_rights import step, windows


def choose(sign, age, left, right, width):
    """Mid-grid search with strict room on the side opposite the old clip."""
    den = 1 << age
    v = 2 * (int((right + left) * den / 4)) + 1
    for i in range(512):
        end = v + (-i - 1 if i % 2 else i)
        Y = Q(end, den)
        if not left < Y < right:
            continue
        z = end
        rev = []
        M = den
        clear = width
        for t in range(age, 0, -1):
            if t < age and (sign * z + M) * clear.denominator <= M * clear.numerator:
                break
            d = next(
                d
                for d in range(-2, 3)
                if (z - d * M) % 3 == 0
                and (2 * abs(z - d * M) < 3 * M if t > 1 else z - d * M == 3 * sign)
            )
            rev.append(d)
            z = (z - d * M) // 3
            M //= 2
            clear *= Q(2, 3)
        else:
            assert z == sign
            return Y, tuple(reversed(rev))
    raise AssertionError((age, left, right))


def letters(steps):
    w = [0]
    for d in reversed(steps):
        w.append((d - 2 * w[-1]) % 4)
    return tuple(reversed(w))


def lift(steps, y, a, b):
    # Both starts must admit all shifts in [a,b] using the same radii.
    w = letters(steps)
    x = y
    r = 0
    n = len(steps)
    for i, d in enumerate(reversed(steps)):
        x = (x - d) * Q(2, 3)
        M = 8 << i
        r = (2 * r - d) * pow(3, -1, M) % M
    r += 1 << (5 * n + 24)
    N = round((2 * r - x) ** 2 / 4**n) * 4**n
    A = N
    B = N + 4**n
    R = r
    for i, h in enumerate(w):
        low, high = (-1, 1) if i < n else (b - 1, a + 1)
        assert r % 4 == h and (2 * r - high) ** 2 < A < B < (2 * r - low) ** 2
        if i < n:
            u = 3 * r + steps[i]
            assert u % 2 == A % 4 == B % 4 == 0
            A, B, r = 9 * (A // 4), 9 * (B // 4), u // 2
    assert B - A == 9**n
    return [N - 1, N - 1 + 4**n, R]


def gap(b, p):
    q = k = 3 * b + 64
    scale = Q(2, 3) ** q
    B = 2 * scale * Q(2, 3) ** k
    j = ((B.denominator - 1) // B.numerator).bit_length() + b + 12
    h = Q(1, 4 << b)
    R, suffix = choose(
        1,
        k,
        *[scale * (2 + h * (p + u)) * 4 / 9 for u in (Q(3, 4), Q(7, 8))],
        2 * scale,
    )
    P = R / scale
    l, prefix = choose(
        -1,
        j,
        *[1 - B / 2 * (P + (2 - h * (p + u)) * 4 / 9) for u in (Q(1, 4), Q(1, 2))],
        B,
    )
    N = 2 * (1 - l) / B - P
    U = Q(9, 4) * P - 2
    V = 2 - Q(9, 4) * N
    assert p * h < V < U < (p + 1) * h
    n = 2 + j + k + q
    assert n <= 11 * b + 300
    seq = prefix + suffix + (0,) * q
    # In the residue record, +2 and -2 make the same split.
    w = letters((*seq, 2))
    assert len(w) == n and w == letters((*seq, -2))
    A = ((-1, 1),)
    for i in range(n - 1):
        A = step(w[i], A, 1 << i, w[i + 1])
    assert len(A) == 2
    assert windows(0, A, 1 << (n - 1), 0, 4 << b) == [(-(1 << b), p), (p + 1, 1 << b)]
    sample = []
    if b == 5 and p == 0:
        sample = [
            list(w),
            lift((*seq, -2, 0), (p * h + U) / 2 - 1, Q(-1, 4), p * h),
            lift((*seq, 2, 0), ((p + 1) * h + V) / 2 + 1, (p + 1) * h, Q(1, 4)),
            lift((0,) * n, Q(0), Q(-1, 4), Q(1, 4)),
        ]
    return [p, l.numerator, R.numerator], [j, k, q, n], sample


def run():
    data = []
    for b in range(6):
        rows = []
        for p in range(-(1 << b), 1 << b):
            r, t, s = gap(b, p)
            rows.append(r)
            if s:
                sample = s
        data.append({"b": b, "lengths": t, "separated": rows})
    return {"series": data, "lift": sample}
