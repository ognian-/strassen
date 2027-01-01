"""LXI. Calibrate the moving elliptic graph against actual octic deck actions."""

from itertools import product

import numpy as np

from .observations import emit
from .strata_octic import gram, marked, mat, z


def tangent():
    # z(q) is zeta**q in Q[zeta_8], with coordinates on 1,zeta,zeta^2,zeta^3.
    a, b, c, d = marked()
    full = mat()
    w = np.array([a + c - d, b + c + d])
    rho = np.array(
        [full[8 * ((i - 2) % 8) + j] for i, j in product(range(6), repeat=2)]
    )
    assert np.array_equal(w @ rho, np.array([w[1], -w[0]]))

    # Sign from the hypersurface density and orientation of the y5 chart.
    def dif(k):
        return int(k % 8 == 1) - int(k % 8 == 7)

    freq = (1, 1, 6, 5, 5)
    read = np.zeros(4, dtype=np.int64)
    for x, y, u, v, t in product(range(8), repeat=5):
        e = -sum(i * j for i, j in zip(freq, (x, y, u, v, t), strict=True))
        # y5 chart cycle, signed after the odd permutation, shifted by -1.
        read += z(e) * (-1) ** (x + y) * dif(x + v - 2 * u + 2) * dif(y + t + 2 - 2)
    assert np.array_equal(read, -1024 * z(2))

    def mult(p, q):
        return sum(p[i] * q[j] * z(i + j) for i, j in product(range(4), repeat=2))

    v1 = z(0) + z(1) - z(-1)
    v2 = z(-2) + z(1) + z(-1)
    lhs = mult(z(0) + z(2), -v1 + v2)
    rhs = mult(z(1) - z(3), 2 * z(0) - z(1) - z(3))
    assert np.array_equal(lhs, rhs)
    # Under the actual rotations of the two channels the four graph components
    # ++, +-, -+, -- have length 24576 each and are orthogonal.
    co = np.array([[1, 0, 0, -1], [0, -1, -1, 0]])
    assert np.array_equal(co @ co.T, np.eye(2, dtype=np.int64) * 2)
    maps = np.array([[-1, 1], [-1, -1]])
    images = maps @ w
    assert np.array_equal(images @ gram() @ images.T, 12288 * np.eye(2, dtype=np.int64))
    return {
        "period_scaled": read.tolist(),
        "coefficient": lhs.tolist(),
        "channels_twice": co.tolist(),
        "maps": maps.tolist(),
        "integral_four_times": (maps.T @ co).tolist(),
    }


def phases():
    def xy(x):
        # Rows give channel and sign of the induced pullback on H1 under v -> i^x*v.
        j = np.array([[0, -1], [1, 0]], dtype=np.int64)
        return np.linalg.matrix_power(j, x % 4)

    summands = np.zeros((4, 4), dtype=np.int64)
    profile = {}
    for b, d, q, h in product(range(8), repeat=4):
        if (b + d - 2 * (q + h)) % 8:
            continue
        assert (b - d) % 2 == 0
        # W on the second curve is fixed. v and w are scaled reciprocally.
        assert (2 * h - b - d + 2 * q) % 8 == 0
        profile[q % 4] = profile.get(q % 4, 0) + 1
        for j in range(4):
            summands[j] += (-1) ** (j // 2) * np.kron(xy(q + j)[0], xy(-q)[0])
    assert np.array_equal(
        summands[:2] + summands[2:], 512 * np.array([[1, 0, 0, -1], [0, -1, -1, 0]])
    )
    return {
        "by_q": profile,
        "translate_totals": summands.tolist(),
        "orders": [[128, 16, 128], [256, 8, 64], [512, 4, 32]],
    }


def run():
    return {"calibration": tangent(), "projector": phases()}


if __name__ == "__main__":
    emit(run)
