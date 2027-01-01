"""LXIV. Certify the marked Kummer integral with dyadic polynomial bounds."""

from fractions import Fraction
from math import comb, isqrt, lcm

from ._write import emit

N = 124
S = 1 << 200
steps = 24
L = lcm(*range(1, 2 * N + 8))


def polynomial(values, a):
    x, y = zip(*values)
    return [
        (
            sum(
                x[j] * comb(j, k) * a ** (j - k) * steps ** (len(values) - 1 - j)
                for j in range(k, len(x))
            ),
            sum(
                y[j] * comb(j, k) * a ** (j - k) * steps ** (len(values) - 1 - j)
                for j in range(k, len(x))
            ),
        )
        for k in range(len(x))
    ]


def mul(z, w):
    a, b = z
    c, d = w
    return a * c - b * d, a * d + b * c


def convolution(a, b):
    z = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                z[i + j] += x * y
    return z


def approximation(p, i):
    g = polynomial(p, i)
    D = 1025 * steps ** (len(p) - 1)
    a, b = g[0]
    m = a * a + b * b
    radius = isqrt((D * D * S**4) // m)
    z = [
        (
            isqrt((radius + a * D * S * S // m) // 2),
            -(1 if b >= 0 else -1) * isqrt((radius - a * D * S * S // m) // 2),
        )
    ]
    for n in range(1, N):
        h = k = 0
        for j in range(1, min(n + 1, len(g))):
            x, y = mul(z[-j], g[j])
            h -= (2 * n - j) * x
            k -= (2 * n - j) * y
        z.append(((a * h + b * k) // (2 * n * m), (a * k - b * h) // (2 * n * m)))
    x, y = zip(*z)
    xx, yy = convolution(x, x), convolution(y, y)
    xy = convolution(x, y)
    err = [[0, 0] for _ in range(len(g) + len(xx) - 1)]
    for j, pair in enumerate(g):
        for k, (u, v, t) in enumerate(zip(xx, yy, xy)):
            a, b = mul((u - v, 2 * t), pair)
            err[j + k][0] += a
            err[j + k][1] += b
    err[0][0] -= D * S * S
    res = Fraction(sum(abs(a) + abs(b) for a, b in err), D * S * S)
    size = Fraction(sum(abs(x) + abs(y) for x, y in z), S)
    assert z[0][0] > abs(z[0][1])
    return x, y, res, size


def holomorphic():
    p = [(1025, 0), (0, 0), (6142, -256), (0, 0), (1025, 0)]
    # First term u^4*(2-u^2)^3 plus 4*(2-u^2)(1-u^2)^2
    q = [(a, 0) for a in (8, 0, -20, 0, 8216, 0, -12304, 0, 6150, 0, -1025)]
    # (2-u²)(1-u²)^2=2-5u²+4u⁴-u⁶
    A = B = J = prev = 0
    err = 0
    norm = 0
    for i in range(steps):
        x, y, e, u = approximation(p, i)
        # (1+v²)²-4av², a=−(1023−64i)/1025
        A += sum(b * (L // k) for k, b in enumerate(x, 1))
        B += sum(b * (L // k) for k, b in enumerate(y, 1))
        f, g, d, c = approximation(q, i)
        assert not any(g)
        err = max(err, e, d)
        norm = max(norm, u, c)
        m = convolution(f, [steps**2 - i**2, -2 * i, -1])
        prim = [b * (L // k) for k, b in enumerate(m, 1)]
        J += sum(
            b * (L // k) for k, b in enumerate(convolution(f, prim), 2)
        ) + prev * sum(b * (L // k) for k, b in enumerate(f, 1))
        prev += sum(prim)
    # A=8*(A+iB)/(S*steps*L); M² K=8*J/(S²*steps⁴*L²)
    den = 32 * (A * A - B * B) + 2 * A * B
    Q = Fraction(2 * J, steps**2 * den)

    assert err < Fraction(1, 10**57) and norm < 13
    assert 800 < Fraction(den * 64, (S * steps * L) ** 2) < 900
    assert 0 < Q < 1
    tol = Fraction(1, 10**52)
    # Consecutive integral fractions trapping the entire certified interval.
    a, b, c, d = 0, 1, 1, 1
    while True:
        mediant = Fraction(a + c, b + d)
        if mediant < Q - tol:
            a, b = a + c, b + d
        elif mediant > Q + tol:
            c, d = a + c, b + d
        else:
            break
    assert c * b - a * d == 1
    assert Fraction(a, b) < Q - tol < Q + tol < Fraction(c, d)
    assert b + d > 10**24
    lower = ((Q - tol) * 10**50).__floor__()
    upper = ((Q + tol) * 10**50).__ceil__()
    margin = min(b * (Q - tol) - a, c - d * (Q + tol))
    scale = 10**36
    return {
        "places": steps,
        "terms": N,
        "residual_times_10to62": (10**62 * err).__ceil__(),
        "norm_ceiling": norm.__ceil__(),
        "times_10to50": [lower, upper],
        "approx_times_10to60": (Q * 10**60).__floor__(),
        "left": [a, b],
        "right": [c, d],
        "excluded_through": b + d - 1,
        "margin_times_10to36": (scale * margin).__floor__(),
    }


def logarithms():
    rows = []
    for p in (13, 709):
        # Pair multiplication in Z[sqrt(7)] via its two split scalar maps if available.
        roots = [i for i in range(p) if i * i % p == 7]
        D = p * p
        P = pow(5, p - 1, D)
        assert P % p == 1
        first = (P - 1) // p * pow(p - 1, -1, p) % p
        if roots:
            data = []
            for r in roots:
                w = next(u for u in range(r, D, p) if u * u % D == 7)
                amp = (2 + w) * pow(2 - w, -1, D) % D
                v = pow(amp, p - 1, D)
                assert v % p == 1
                data.append([r, (v - 1) // p * pow(p - 1, -1, p) % p])
            assert data[0][1] and (data[0][1] + data[1][1]) % p == 0
        else:
            # a = -(11+4 sqrt(7))/3
            x, y = 1, 0
            u, v = (-11 * pow(3, -1, D)) % D, (-4 * pow(3, -1, D)) % D
            for _ in range(p + 1):
                x, y = (x * u + 7 * y * v) % D, (x * v + y * u) % D
            assert x == 1 and y % p == 0
            data = [["anti", y // p * pow(p + 1, -1, p) % p]]
        assert first and data[0][1]
        square_roots = [i for i in range(p) if i * i % p == p - 1]
        axes = []
        for i in square_roots:
            a = (i - 32) * pow(32 + i, -1, p) % p
            b = (1 - a) % p
            c = a * pow(a - 1, -1, p) % p
            axes.append([i, a, b, c, int(b == p - 1), int(c == p - 1)])
        rows.append({"prime": p, "five": first, "graph": data, "cuts": axes})
    return rows


def run():
    return {"holomorphic": holomorphic(), "projections": logarithms()}


if __name__ == "__main__":
    emit(run)
