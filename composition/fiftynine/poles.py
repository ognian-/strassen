"""Residues of the optimal maximum direct coefficient, in the real turn chart."""

from fractions import Fraction as F
from itertools import combinations
from math import floor

from mpmath.ctx_iv import MPIntervalContext

from ..fiftyseven.contextdate import LINES

PHASE = ((F(1), F(0)), (F(0), F(1)), (F(-3, 5), F(4, 5)), (F(-3, 5), F(-4, 5)))


def total(i, j):
    (a, b), (c, d) = PHASE[i], PHASE[j]
    return (d - b) / (a * d - b * c), (a - c) / (a * d - b * c)


def root_box(iv):
    result = []
    for a, b in [(1, 2), (-1, F(-1, 2)), (F(-1, 2), 0)]:

        def g(x):
            return 4 * x**3 - 4 * x - 1

        a, b = F(a), F(b)
        for _ in range(120):
            c = (a + b) / 2
            if g(a) * g(c) > 0:
                a = c
            else:
                b = c
        assert g(a) * g(b) < 0
        result.append(iv.mpf([int(a * 2**121), int(b * 2**121)]) / 2**121)
    return result


def base(iv):
    t = root_box(iv)
    one = iv.mpf(1)
    rot = [(one, 0), (-one / 2, iv.sqrt(3) / 2), (-one / 2, -iv.sqrt(3) / 2)]
    rows = []
    velocity = []
    targets = []
    for site in range(9):
        k, j = divmod(site, 3)
        v = t[j]
        cs, sn = rot[k]
        x, y = cs / v, sn / v
        rows.append((1, x, y))
        r = v * (cs - 2 * sn) / (3 * v * v - 1)
        h = v * (sn + 2 * cs) / (3 * v * v - 3)
        velocity.append((0, r * x - h * y, h * x + r * y))
        # Invert the Fourier block by Lagrange cardinal polynomials.
        basis = []
        for a in range(3):
            for b in range(3):
                m = (b - a) % 3
                grid = t if m else [z * z for z in t]
                deg = a + b - 1 if m else a
                z = grid[j]
                u, w = [x for i, x in enumerate(grid) if i != j]
                val = (u * w, -u - w, 1)[deg] / ((z - u) * (z - w))
                val *= 2 * (3 * v * v - 1) / (v if m else 1)
                w1, w2 = rot[(-k * m) % 3]
                basis.append((val * w1, val * w2))
        targets.append(basis + [(b, -a) for a, b in basis])
    return rows, velocity, targets


def det(u, v, w):
    a, b, c = u
    d, e, f = v
    g, h, i = w
    return a * (e * i - f * h) + b * (f * g - d * i) + c * (d * h - e * g)


def change(M, j, v):
    return [v if i == j else w for i, w in enumerate(M)]


def interval(x):
    k = floor(float(x.mid) * 10**7)
    assert (k - 1) < x * 10**7 < (k + 2)
    return [k - 1, k + 2]


def run(times, inputs):
    iv = MPIntervalContext()
    iv.dps = 42

    def val(t):
        return iv.mpf(t.numerator) / t.denominator

    pairs = {
        str(i) + str(j): tuple(map(val, total(i, j)))
        for i, j in combinations(range(4), 2)
    }
    P, dP, D = base(iv)
    out = {}
    for line in LINES:
        a = [ord(x) - 97 for x in line]
        A = [P[i] for i in a]
        assert 0 in det(*A)
        speed = sum(det(*change(A, k, dP[j])) for k, j in enumerate(a))
        assert 0 not in speed
        tables = []
        for i in range(9):
            if i in a:
                continue
            co = [det(*change(A, k, P[i])) / speed for k in range(3)]
            readings = []
            for j in a:
                readings.append(
                    {
                        p: [co[a.index(j)] * (u * x + v * y) for x, y in D[j]]
                        for p, (u, v) in pairs.items()
                    }
                )
            options = {}
            for hit in (-1, *a):
                for pair in ["01"] if hit == -1 else pairs:
                    cells = [
                        readings[k][pair if j == hit else "01"] for k, j in enumerate(a)
                    ]
                    observation = [abs(sum(v)) for v in zip(*cells, strict=True)]
                    peak = max(range(18), key=lambda j: float(observation[j].mid))
                    # Bound ties without deciding the maximizer by floating point.
                    low, high = interval(observation[peak])
                    assert all(v * 10**7 < high for v in observation) and low > 0
                    options["-" if hit == -1 else chr(hit + 97) + pair] = [
                        low,
                        high,
                        peak,
                    ]
            tables.append([chr(97 + i), options])
        out[line] = {"slope": interval(speed), "residues": tables}
    return {"denominator": 10**7, "gain": [F(5, 4), F(15, 44)], "lines": out}
