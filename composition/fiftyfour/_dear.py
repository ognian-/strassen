"""Policy prices above the column threshold. Inputs are in integer units."""


def plateau(e, q, r, U):
    k = (e - r) // (q + 9 * U)
    return max(k * q + r, e - 9 * (k + 1) * U)


def contest(a, b, d, q, U):
    assert a >= 0 and b >= 0
    e = d - q
    if e <= 0:
        return (b + 1) * d
    return (b + 1) * q + min(a * q, b * e + plateau(e, q, 0, U))


def prices(i, p, w, d, U):
    assert i >= 1 and p >= 17 * U and w > 0 and d > U
    A = (25 * i + 17) * U
    E = (25 * i) * U + p
    q = p - 9 * U

    def F(a, b):
        return contest(a, b, d, q, U)

    def cut(m):
        return w + max(A, (18 * i + 9 + 8 * (m - 1)) * U) if m else 0

    yield "R", [A + (i + 1) * d + w]
    yield "PR", [E + i * d + w]
    yield "P", [(2 * i + 1) * p]
    L = (26 * i) * U + p + F(i, i - 1)
    yield "PC", [w + max(E, (26 * i - 9) * U + p), L]
    yield "C", [cut(i + 1), (26 * i + 17) * U + min(d, q) + F(i, i - 1)]
    for m in range(1, i + 1):
        j = i + 1 - m
        D = [
            cut(m),
            8 * m * U + (2 * i + 1 - m) * p,
            8 * m * U + j * p + 9 * (i + m) * U + F(m, i - 1),
        ]
        for k in range(1, m):
            D.append(
                8 * m * U + (j + k) * p + 9 * (i + m - 2 * k) * U + F(m - k - 1, i - k)
            )
        yield f"{m}C", D


def optimum(i, p, w, d, U):
    return min(max(L) for _, L in prices(i, p, w, d, U))


def light(i, p, w, d, U):
    """E-normalized budgets for the remaining wedge below p=17."""
    assert i >= 1 and 16 * U < p < 17 * U and w > 0
    t, s = p - 16 * U, 17 * U - p
    assert d > t
    h = min(d, p - 9 * U)
    M = min(i * d + w, i * (h + t))
    N = U + min(w, (i - 1) * t)
    P = i * (2 * p - 25 * U)
    for m in range(i + 1):
        H = max(
            min(P - (p - 8 * U) * m - p * k, w + t * k - i * s)
            for k in range(i // 2 + 1)
        )
        if m == 0:
            yield m, [M, N, H]
        elif 8 * (m - 1) <= 7 * i + 8 and d <= p - 9 * U and w > i * t and i * d >= U:
            yield m, [i * (h + t) + m * s, w + s, H, N]
