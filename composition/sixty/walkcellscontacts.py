"""LX. Whole hidden intervals over exposed six-way source laws."""

from mpmath.ctx_iv import MPIntervalContext

from .walkcells import chart, save

N = 10**8
S = 10**5


def floor(a, b):
    return a // b


def ceil(a, b):
    return -((-a) // b)


def phi_upper(a, l, d):
    # Phi(l,a,d)=l^2/a integral of (1-s)/(1+(ld/a)s).
    # All arguments and results are measured in units of 1/N.
    b = l * d
    A = a * N
    if not l:
        return 0
    assert a > 0 and A + b >= 0
    # midpoint for concave and trapezoid for convex
    if b < 0:
        return ceil(
            sum(ceil(l * l * N * (8 - j), A * 8 + j * b) for j in (1, 3, 5, 7)), 4
        )
    return ceil(
        ceil(l * l, a)
        + 2 * sum(ceil(l * l * N * (4 - j), A * 4 + j * b) for j in (1, 2, 3)),
        8,
    )


def phi_lower(a, l, d):
    # Jensen with the probability weight 2(1-s).
    return floor(3 * l * l * N, 2 * (3 * a * N + l * d))


def trycell(box, left, right, coefficient):
    # scaled d=t-1; Q=coefficient/100.
    g, G, b, B, F, _z, Z, A, H, ell = box
    Q = coefficient
    L = b - ceil(Q * right, 100)
    U = B - floor(Q * left, 100)
    if Q < 0:
        L = b - ceil(Q * left, 100)
        U = B - floor(Q * right, 100)
    if not 0 < L <= U < N * 2:
        return False
    if g * N + min(L * left, U * left) <= 0:
        return False
    if (N - G) * N + min(x * y for x in (N - U, N - L) for y in (left, right)) <= 0:
        return False
    if left <= -N:
        return False
    Y = phi_upper(g, U, left) - phi_lower(2 * G, L, right)
    late = (
        Y
        + ceil((ell + (Q > 0)) * Q, 100)
        - phi_lower(N, N, right)
        - phi_lower(F, N, -left)
    )
    if late >= 0:
        return False
    star = max(
        phi_upper(N - G, max(0, N - L), left), phi_upper(N - G, max(0, U - N), -right)
    )
    early = (
        Y
        + star
        - phi_lower(N, N, right)
        - phi_lower(Z - g, L, -left)
        - floor((A if Q > 0 else H) * Q, 100)
    )
    return early < 0


def box(iv, lo, hi):
    s = iv.mpf([lo, hi]) / S
    _, _b, v, _, _, r = chart(iv, s)
    z = 1 / (2 * v)
    F = r ** (-(1 - s) / s)
    # logs computed only on slope intervals
    B = iv.ln(F) / iv.ln(2)
    A = s / (1 - s) * iv.ln(2)

    def pair(x):
        l = int((x * N).a) - 1
        h = int((x * N).b) + 2
        assert (x * N) > l and (x * N) < h
        return l, h

    return (*pair(1 - r), *pair(B), pair(F)[1], *pair(z), *pair(A), 69314718)


def parts(control):
    # Cheap proposal ranked by distance to the middle of allowed Y.
    def prove(i, j):
        left, right = i * (N // 10000), j * (N // 10000)
        g, G, b, B, *_ = control
        d = (left + right) / (2 * N)
        if d < -0.15:
            visible = (g + G) / (2 * N) + (b + B) * d / (2 * N)
            center = round(100 * (visible - 0.85 * (1 + d)) / (d**2))
        else:
            center = 30
        for Q in sorted(range(-6, 86, 2), key=lambda q: abs(q - center)):
            if trycell(control, left, right, Q):
                return [[j, Q]]
        if j - i <= 50:
            return []
        middle = (i + j) // 2
        a = prove(i, middle)
        if a:
            b = prove(middle, j)
            if b:
                return a + b
        return []

    return prove(start(control), 4200)


def allcells(iv, a, b):
    control = box(iv, a, b)
    if b - a <= 500:
        p = parts(control)
        if p:
            return [[b, p]]
    assert b - a >= 2, (a, b, control)
    m = (a + b) // 2
    return allcells(iv, a, m) + allcells(iv, m, b)


def start(control):
    return -8000 if control[1] < 55000000 else -9200


def tail(iv, control):
    from .walkcellstriple import entropy

    h = entropy(iv)
    g, G, b, _B, F, z, _Z, _A, _H, _ell = control
    g, G, z = iv.mpf(g) / N, iv.mpf(G) / N, iv.mpf(z) / N
    t = 1 + iv.mpf(start(control)) / 10000
    low = iv.exp(iv.ln(2) * (iv.mpf(b) / N))
    assert 25 * F <= 46 * N
    assert h(z, g) < h(z - g, 2 * g) - h(g, 1 - g) and z > 4
    assert h(t, 1 + low - t) < h(1, low) - 2 * G * iv.ln(2)


def shorten(iv):
    data = []
    for i in range(880, 900, 2):
        s = iv.mpf(i + 1) / 1000
        *_, k, r = chart(iv, s)
        j = (1 - k) / (2 - k)
        for t in (iv.mpf(i) / 1000, iv.mpf(i + 2) / 1000):

            def norm(*row, t=t):
                return sum(x ** (1 / t) for x in row) ** t

            R = (
                norm(1, k, k / 2, k * r)
                + norm(1 - k, (1 - k) / 2, j, j, (1 - k) * r)
                + norm(iv.mpf(1) / 2, 1 - j, 1 - j, 1, r)
                + 1
                - r
            )
            assert iv.ln(R) < (1 - t) * iv.ln("2.4506") + t * iv.ln(7)
        data.append(i + 1)
    return data


def sign(iv, left, right, positive):
    from .walkcellstriple import entropy

    h = entropy(iv)
    a, b, u, q, _k, r = chart(iv, iv.mpf([left, right]) / S)
    x = (1 - r) * u
    z = iv.mpf(1) / 2
    if u.b < iv.mpf(1) / 8 and u.a > x.b:
        aa, bb, qq, xx, uu = (
            (a.b, b.a, q.a, x.b, u.a) if positive else (a.a, b.b, q.b, x.a, u.b)
        )
        gap = (
            h(aa + bb, qq)
            - h(aa, qq)
            + 2 * xx * iv.ln(2)
            - h(z - xx, xx)
            + h(uu - xx, xx)
        )
        if gap > 0 if positive else gap < 0:
            return [right]
    assert right - left >= 2
    mid = (left + right) // 2
    return sign(iv, left, mid, positive) + sign(iv, mid, right, positive)


def run():
    iv = MPIntervalContext()
    iv.dps = 25
    assert 69314718 < iv.ln(2) * N < 69314719
    cells = allcells(iv, 60000, 88000)
    left = 60000
    payload = []
    for right, p in cells:
        control = box(iv, left, right)
        tail(iv, control)
        payload.append([right, start(control), p])
        left = right
    return {
        "plus": sign(iv, 60000, 69000, True),
        "minus": sign(iv, 71000, 88000, False),
        "R": N,
        "S": S,
        "midpoint_per_mille": shorten(iv),
        "tiles": payload,
    }


if __name__ == "__main__":
    save(run())
