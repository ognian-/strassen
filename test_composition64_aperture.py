"""A second angle check in Cartesian coordinates and the anonymous two-probe obstruction."""

from math import acos, degrees, sqrt

import numpy as np

from composition.fiftyseven.choicesbase import past


def test_thresholds():
    A = past(64, "aperture")["stations"]
    for sites, p, fee, windows in A:
        for x, y in windows:
            a, b = [
                complex(v[0] + v[1] * sqrt(3), v[2] + v[3] * sqrt(3)) for v in (x, y)
            ]
            c = (a.conjugate() * b).real
            assert abs(c - p[0] - sqrt(3) * p[1]) < 2e-6
            assert abs(degrees(acos(c / (abs(a) * abs(b)))) / 4 - fee) < 1e-8
        assert (fee > 13) == (len(sites) == 3)


def test_transposition():
    def frame(a, b):
        q = b - (a @ b) * a
        q = q / np.linalg.norm(q)
        return np.array([a, q, np.cross(a, q)]).T

    H = np.diag([-1, -1, 1])
    J = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]])
    for t in (0, -0.8, 0.4, 0.9999):
        x = sqrt(1 - abs(t))
        a = np.array([x, 0, sqrt(abs(t))])
        b = np.array([0, x, np.sign(t) * a[-1]])
        S = frame(a, H @ b) @ frame(a, b).T
        assert np.allclose(S @ a, a) and np.allclose(S @ b, H @ b)
        assert np.linalg.matrix_rank(np.vstack([S - H @ S, S - J])) == 3
        assert not np.allclose(S @ (a + b), a + b)
    first, second = past(64, "aperture")["transport"]["pairs_25_order_625"]
    assert first[::2] == second[::2] and first[1] != second[1]
