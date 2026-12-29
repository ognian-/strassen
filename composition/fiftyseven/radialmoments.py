"""Independent polynomial trial profiles using Bessel moments by parts."""

from mpmath import mp


def norm(k):
    z = mp.besseljzero(0, 1)
    K = 4 * mp.pi * mp.sqrt(3)
    h = [mp.mpf(1)]
    for i in range(1, 2 * k + 1):
        a = (1 - 2 * i**3 * h[-1] / (z * z)) / (2 * i + 1)
        assert 0 < a < h[-1]
        h.append(a)

    def energy(x, y):
        return K * x * y * h[x + y - 1]

    M = mp.matrix([[energy(i, j) for j in range(1, k + 1)] for i in range(1, k + 1)])
    y = mp.matrix([h[i] - mp.mpf(1) / (i + 1) for i in range(1, k + 1)])
    v = mp.cholesky_solve(M, y)
    Q = mp.matrix(
        [
            [
                h[i + j] + mp.mpf(1) / (i + j + 1) - h[i] / (j + 1) - h[j] / (i + 1)
                for j in range(1, k + 1)
            ]
            for i in range(1, k + 1)
        ]
    )
    assert abs(mp.fdot(M * v - y, M * v - y)) < mp.mpf("1e-100")
    return [
        k,
        *[mp.nstr(c, 14) for c in (h[1], -v[0], mp.fdot(v, y), mp.fdot(v, Q * v))],
    ]


def run(times, inputs):
    # High precision controls amplification in the moment recursion.
    def trial(d):
        with mp.workdps(d):
            return [norm(k) for k in (1, 2, 4, 8, 16, 24)]

    v = trial(240)
    assert v == trial(300)
    return v
