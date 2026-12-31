"""LX. Graded heat probes, loop spectra and literal overlap controls."""

import random
from itertools import combinations, pairwise, product
from math import asin, comb, log, pi

import numpy as np
import sympy as sy

from ..lvi_pilot.transport import E, mul
from .measured import SPLIT, TICKS, phase, save

BITS = np.array(list(product([0, 1], repeat=4)), dtype=np.int64)


def thermal(rates):
    z = 8 + (np.array(rates) - 8) * BITS
    return np.array(
        [sum(z[:, i] * z[:, j] for i, j in combinations(range(4), 2)), z.prod(axis=1)]
    )


def minor(rows):
    """Integer pivots with an independent nonzero determinant certificate."""
    x = rows.copy() % 1009
    available = list(range(len(rows)))
    chosen = []
    for i in range(16):
        j = next((k for k in available if x[k, i]), None)
        if j is None:
            return []
        chosen.append(j)
        available.remove(j)
        y = x[j] * pow(int(x[j, i]), -1, 1009) % 1009
        x = (x - x[:, i, None] * y[None, :]) % 1009
    return chosen


def sensor():
    rng = random.Random(600315)
    draws = [[rng.randint(1, 8) for _ in range(4)] for i in range(10)]
    cert = []
    all_bound = 0
    for omit in combinations(range(10), 2):
        X = np.vstack(
            [
                np.ones((1, 16), dtype=np.int64),
                *(thermal(row) for i, row in enumerate(draws) if i not in omit),
            ]
        )
        kept = minor(X)
        assert len(kept) == 16
        Y = sy.Matrix(X[kept].tolist())
        Z = Y.inv()
        assert Z * Y == sy.eye(16)
        # Read top and pair sums, with known mass. Error in either raw reading <= e.
        factors = [0] + [64, 4096] * 8
        cost = max(
            sum(abs(Z[i, j]) * factors[k] for j, k in enumerate(kept))
            for i in range(16)
        )
        cert.append(
            {
                "omitted": omit,
                "discard": next(i for i in range(17) if i not in kept),
                "infinity_price": str(cost),
            }
        )
        all_bound = max(all_bound, cost)
    common = sy.Matrix(
        np.vstack([thermal([i] * 4) for i in range(1, 9)]).tolist()
    ).rank()
    assert common == 5
    return {
        "attenuation_eighths": draws,
        "common_rank": common,
        "worst_price": float(all_bound),
        "inverse_certificates": cert,
    }


def A(q):
    # A_q(c,d)=(c,qd) in the Theory 315 convention.
    return sy.Matrix([x[:4] + mul(q, x[4:]) for x in E]).T


def auto(G):
    return all(
        tuple(G * sy.Matrix(mul(x, y)))
        == mul(tuple(G * sy.Matrix(x)), tuple(G * sy.Matrix(y)))
        for x in E
        for y in E
    )


def loop():
    q = [x[:4] for x in E[:4]]
    H = [A(x) for x in q]
    Q = A(tuple(-i for i in q[-1]))
    assert all(auto(G) for G in [*H, Q])
    assert H[1] * H[2] == H[3]
    assert H[1] * H[2] * Q.T == sy.diag(1, 1, 1, 1, -1, -1, -1, -1)
    spectra = []
    for weights in [*product([0, 1], repeat=4), (2, 3, 5, 7)]:
        T = sum(weights)
        d = sum(i * i for i in weights)
        for k in [H[3], Q]:
            X = sy.zeros(16)
            for w, G in zip(weights, [*H[:3], k], strict=True):
                D = (-G).row_join(sy.eye(8))
                X += w * D.T * D
            t = sy.Symbol("x")
            desired = (t * (t - 2 * T) * ((t - T) ** 2 - d)) ** 4
            assert X.charpoly(t).as_expr() == desired.expand()
        spectra.append({"weights": weights, "mass": T, "squared": d})
    # Noncentral substitution, alternativity at the same left input.
    e = sy.Matrix([[0, 1], [0, 0]])
    f = e.T
    z = tuple(
        i - j
        for i, j in zip(
            mul(mul(E[1], E[2]), E[4]), mul(E[1], mul(E[2], E[4])), strict=True
        )
    )
    defect = sy.kronecker_product(sy.Matrix(z), e * f - f * e)
    assert defect.norm() ** 2 == 8
    return {"orientation_weights": spectra, "noncentral_defect_square": 8}


def rot(n, v):
    x = sy.eye(n)
    x[:2, :2] = sy.Matrix([[1 - v * v, -2 * v], [2 * v, 1 - v * v]]) / (1 + v * v)
    return x


def charts():
    J = sy.Matrix([[-1, 1, -1], [-1, -3, 3], [2, 0, 0], [-1, 1, -1]])
    S = sy.Matrix([[-1, 0, 0, 1]])
    r = sy.Matrix([1, -1, 1, 1])
    v = sy.Matrix([0, 1, 1])
    h = sy.Matrix([3, 2, 4, 3])
    P0 = v * v.T / 2
    P1 = h * h.T / 38
    K = (J.T * J + P0).inv() * J.T
    assert S * J == sy.zeros(1, 3)
    assert K * J == sy.eye(3) - P0 and J * K + S.T * S / 2 == sy.eye(4) - P1
    assert P1 * r == 4 * h / 19 and P1 * J[:, 0] == sy.zeros(4, 1)
    samples = []
    for u in [sy.Rational(1, 3), sy.Rational(1, 2), sy.Rational(2, 3)]:
        G = [[rot(3, i * u), rot(4, (i + 2) * u), sy.eye(1)] for i in range(3)]
        d = [[y * u * J * x.T, S * y.T] for x, y, _ in G]
        # Distinct pointwise automorphisms on overlapping charts.
        B = []
        for i in range(3):
            s = i * u
            q = [(1 - s * s) / (1 + s * s), 0, 0, 0]
            q[(i % 3) + 1] = 2 * s / (1 + s * s)
            B.append(A(tuple(q)))
        assert all(auto(F) for F in B)
        x = sy.Matrix(E[4])
        L = A(((1 - u * u) / (1 + u * u), 2 * u / (1 + u * u), 0, 0))
        M = (sy.eye(8) - L)[4:, 4:]
        w = sy.zeros(4, 1).col_join(M.inv() * x[4:, :])
        power = 2 * w.dot(w)
        assert w - L * w == x and power == (1 + u * u) / (2 * u * u)
        for i, j, k in product(range(3), repeat=3):
            for m in range(3):
                assert G[k][m] * G[j][m].T * G[j][m] * G[i][m].T == G[k][m] * G[i][m].T
            assert B[k] * B[j].T * B[j] * B[i].T == B[k] * B[i].T
            for m in range(2):
                assert (
                    d[j][m] * G[j][m] * G[i][m].T
                    == G[j][m + 1] * G[i][m + 1].T * d[i][m]
                )
            T = B[j] * B[i].T
            assert T * B[i] * x == B[j] * x
            assert B[i] * w - B[i] * L * B[i].T * (B[i] * w) == B[i] * x
        assert d[0][0] != d[1][0]
        # Weighted heat trace integral = 8 times the primitive cost.
        transverse = sy.Matrix.vstack(
            (-sy.eye(4)).row_join(sy.eye(4)), (-L[4:, 4:]).row_join(sy.eye(4))
        )
        assert (transverse.T * transverse).inv().trace() == 8 * power
        samples.append([str(u), str(power)])
    return {"primitives": samples, "cocycles": 3 * 27 * 3, "chain": 3 * 9 * 2}


def diffuse():
    # Build the actual derivation defect L(D)=D(xy)-Dx*y-x*Dy.
    e = np.eye(8)
    X = np.array([[mul(x, y) for y in E] for x in E], dtype=int)
    cols = []
    for x, y in product(e, repeat=2):
        D = np.outer(x, y)
        L = X @ D.T - np.einsum("ai,ajk->ijk", D, X) - np.einsum("aj,iak->ijk", D, X)
        cols.append(L.ravel())
    L = np.asarray(cols, dtype=int).T
    G = sy.Matrix((L.T @ L).tolist())
    spectrum = {int(k): v for k, v in G.eigenvals().items()}
    assert spectrum == {0: 14, 8: 1, 20: 7, 24: 35, 36: 7}
    probes = []
    for bits in (8, 16, 32, 64):
        D = asin(1 / (bits * log(2))) / pi
        D2 = asin(1 / ((bits + 0.5) * log(2))) / pi
        assert D < min(
            min(phase(p)[0] / TICKS, 0.5 - phase(p)[0] / TICKS) for p in (5, 41)
        )
        probes.append(
            {
                "bits": bits,
                "flat4": D2,
                "flat2": 2 * D2 + 4 * D,
                "power4": asin(2.0 ** (-bits - 0.5)) / pi,
                "diffuse_excess": sum(
                    v * 2.0 ** (-bits) / k**0.5 for k, v in spectrum.items() if k
                ),
            }
        )
    return {"spectrum": spectrum, "thresholds": probes}


def carries(n, k, p):
    c = 0
    j = p
    while j <= n:
        c += int(k % j > n % j)
        j *= p
    return c


def pascal():
    angles = [phase(p)[0] for p in SPLIT]

    def scalar(c, w):
        return sum(max(0, w - a) * m for a, m in zip(angles, c, strict=True))

    def size(c):
        return np.prod([p**j for p, j in zip(SPLIT, c, strict=True)], dtype=object)

    words = set()
    tests = {}
    total = 0
    for n in range(61):
        seen = []
        for k in range(n + 1):
            c = tuple(carries(n, k, p) for p in SPLIT)
            # Kummer's floor summands, with the original Pascal product as control.
            assert comb(n, k) % size(c) == 0
            words.add(c)
            total += 1
            for j, d in enumerate(seen):
                if d == c:
                    continue
                A = scalar(c, TICKS // 2) - scalar(d, TICKS // 2)
                B = scalar(c, 3 * TICKS // 10) - scalar(d, 3 * TICKS // 10)
                if B == 0:
                    tests.setdefault("collapsed", [n, j, k, d, c])
                if A * (size(c) - size(d)) < 0:
                    tests.setdefault("reversed", [n, j, k, d, c])
            seen.append(c)
    scores = sorted(scalar(c, TICKS // 2) for c in words)
    gap = min(b - a for a, b in pairwise(scores))
    assert gap > 10**6
    return {"words": len(words), "gap_ticks": gap, "positions": total, "tests": tests}


def sampled():
    a = phase(5)[0] / TICKS
    eps = 2.0 ** (-16)

    def f(x):
        t = np.sin(2 * pi * x)
        return np.exp(-1 / np.maximum(1e-10, t)) * (t > 0)

    out = {}
    for n in (64, 256, 1024, 4096):
        x = (np.arange(n) + 0.5) / n
        L = 2 * (f(x) ** 2 + f(x + a) ** 2)
        sharp = np.mean((x > 0.5) & ((x + a) % 1 > 0.5))
        observed = np.mean(L <= eps * eps)
        expected = 0.5 - a + asin(1 / (16.5 * log(2))) / pi
        assert abs(observed - expected) <= 1 / n and abs(sharp - (0.5 - a)) <= 1 / n
        row = {}
        for gamma in (0.25, 0.5, 1.0):
            price = np.mean(0.5 + 0.5 / x ** (2 * gamma))
            T = x ** (2 * gamma)
            small = 2 * T / (np.sqrt(1 + T) * (np.sqrt(1 + T) + 1))
            heat = np.mean(4 / small + 4 / (4 - small))
            assert abs(heat / price - 8) < 1e-11
            row[str(gamma)] = float(f"{price:.12g}")
        out[n] = {"sharp": float(sharp), "threshold": float(observed), "power": row}
    return out


if __name__ == "__main__":
    save(
        {
            "sensor": sensor(),
            "loop": loop(),
            "charts": charts(),
            "diffuse": diffuse(),
            "pascal": pascal(),
            "midpoints": sampled(),
        }
    )
