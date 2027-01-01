"""A three-height law. Exact primal, dual, and adaptive omission tests."""

from fractions import Fraction as F

from ._write import emit
from .diagonal import mass


def critical(n, x):
    return (2 * n - 1) * (1 - 2 * x) - 2 + x ** (n - 1) * (n + (n + 1) * x)


def noise(n, x):
    return 1 / (F(3, 2) + (2 - x + 2 / (1 + x)) / (x - x**n))


def bounds(n):
    lo, hi = F(0), F(1, 2)
    for _ in range(52):
        x = (lo + hi) / 2
        if critical(n, x) > 0:
            lo = x
        else:
            hi = x
    assert critical(n, lo) > 0 >= critical(n, hi)
    return lo, hi


def coefficients(n, x):
    l = (1 - 2 * x) / (2 - x ** (n - 1) * (n + (n + 1) * x))
    d = x * (1 - x) - l * (2 * x - x**n * (1 + x))
    B = 2 / (4 * (1 - l) + d)
    return [2 * B * (1 - l), -B, l * B]


def witnesses(n, x):
    """For each skipped query produce two laws giving exactly the same other readings."""
    delta = noise(n, x)
    q = coefficients(n, x)
    assert q[0] > 0 > q[1] and q[2] > 0
    E = 1 - q[0]
    assert E > 0

    def error(t):
        return 1 - (1 + t) * (q[0] + t * q[1] + t**n * q[2])

    def change(t):
        return error(t) - 1 - (1 + t) ** 2 * (q[1] + n * t ** (n - 1) * q[2])

    assert error(1) == E == -error(x) and change(x) == 0 < change(1)
    price = E + delta * sum(map(abs, q))

    def pair(z):
        W = (2 - 3 * delta) / (4 + z - z * z)
        B = (z * (1 + z) * W - delta) / 2
        return {F(0): 1 - B - W, F(1): B}, {z: W}

    def L(P):
        return sum(P.values())

    def m(P, j):
        return sum(w * (1 + t) * t**j for t, w in P.items())

    def meet(P, Q, j):
        lo = max(m(P, j) - delta * L(P), m(Q, j) - delta * L(Q))
        hi = min(m(P, j) + delta * L(P), m(Q, j) + delta * L(Q))
        assert lo <= hi
        return (lo + hi) / 2

    P, Q = pair(x)
    assert L(P) - L(Q) == price and L(P) + L(Q) == 1
    assert all(
        m(P, j) - m(Q, j) == s * delta
        for j, s in zip([0, 1, n], (1, -1, 1), strict=True)
    )
    assert all(abs(m(P, j) - m(Q, j)) < delta for j in range(2, n))

    # Perturb into strict feasibility on the two faces missing 0 or 1.
    # Smaller step in the common transcript for the face missing n.
    u = (x + x**n) * (1 + x) / 4
    for k in range(4, 100, 2):
        v = F(1, 2**k)
        if x + v >= F(1, 2):
            continue
        X, Y = pair(x + v * v)
        y = [meet(X, Y, j) if j == 0 or j == 1 else meet(P, Q, j) for j in range(n + 1)]
        Z = {
            0: ({0: P[0] + v, 1: P[1]}, {x: Q[x] - v, 1: u * v, 0: (1 - u) * v}),
            1: ({0: P[0] + v, 1: P[1] - v}, {x + v: Q[x] - v * v}),
            n: (X, Y),
        }

        def test(j, law, record=y):
            return min(law.values()) > 0 and all(
                abs(m(law, r) - t) <= delta * L(law)
                for r, t in enumerate(record)
                if r != j
            )

        if all(test(j, A) and test(j, B) for j, (A, B) in Z.items()):
            break
    else:
        raise AssertionError
    margins = [(L(A) - L(B)) / (L(A) + L(B)) - price for A, B in Z.values()]
    assert min(margins) > 0
    value = 3 + 2 * sum(w * mass(2 * j + 1) for w, j in zip(q, (0, 1, n), strict=True))
    return {
        "x": str(x),
        "coefficients": list(map(str, q)),
        "delta": str(delta),
        "risk": str(price),
        "pascal": str(value),
        "step": k,
        "transcript": list(map(str, y)),
        "margins": list(map(str, margins)),
    }


def run():
    out = []
    for n in (2, 3, 4, 5, 7, 9, 15, 31, 63, 127, 255):
        lo, hi = bounds(n)
        half = F(1, 2)
        a, b = noise(n, lo), noise(n, hi)
        c = noise(n, half)
        assert 0 < a <= b < c < F(6, 43)
        x = half - F(1, 8 * n)
        assert hi < x
        out.append(
            {
                "n": n,
                "bracket": [str(lo), str(hi)],
                "range": [float(a), float(b), float(c)],
                "upper": str(c),
                "sample": witnesses(n, x) if n <= 15 else None,
            }
        )
    return out


if __name__ == "__main__":
    emit(run)
