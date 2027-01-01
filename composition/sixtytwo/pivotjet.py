"""Unknown accelerations, moving complementary labels, and orthogonal probes."""

from sympy import I, Matrix, diag, eye, zeros

from ..sixtyone.spinorplanes import L
from ._write import emit


def reduce(X):
    return X.applyfunc(lambda z: z.expand())


def packed(x):
    return [str(a) for a in reduce(x)]


def run():
    basis = [Matrix(m.tolist()) for m in L]
    E = eye(8)
    unit, a, b, w, *_tail = E.columnspace()
    u, v = a + I * b, a - I * b

    def left(x):
        return reduce(sum((q * M for q, M in zip(x, basis)), zeros(8)))

    U = left(u)
    B = left(v)
    X = Matrix.hstack(u, unit + I * w, *U[:, 4:].columnspace())
    A = -B * X / 4
    assert U * A == X and X.rank() == 4
    prior = reduce(X.row_join(A).inv())
    pi = diag(0, 0, 1, 1)
    tests = []
    # h is pure null, orthogonal to u, and not a multiple of u.
    h = E[:, 4] + I * E[:, 6]
    assert (h.T * h)[0] == (h.T * u)[0] == 0
    assert X.row_join(left(h)).rank() == 6
    for s in (-2, 1, 2 * I):
        F = reduce(E + 2 * s * (w * u.T - u * w.T) - 2 * s**2 * u * u.T)
        assert reduce(F.T * F) == E and F * unit == unit

        def moved(x, F=F):
            return reduce(F * left(reduce(F.T * x)) * F.T)

        assert moved(u) == U
        c = I * s
        B1 = moved(v)
        assert reduce(-B1 * X / 4 - A) == c * X * pi
        diff = reduce(B1 - B)
        assert diff[4:, 4:].rank() == 4
        recovery = reduce((left(h) - moved(h)) * v)
        assert recovery == diff * h
        assert reduce(U * recovery) == reduce(4 * c * U * h)
        assert not (U * h).is_zero_matrix
        height = max(
            abs(q)
            for i in range(8)
            for val in moved(E[:, i])
            for q in val.as_real_imag()
        )
        rows = []
        for alpha, xi, mu in [(0, zeros(8, 1), 0), (1, E[:, 4], 1), (-I, h, -1)]:
            eta = alpha * w + xi
            adjusted = reduce((alpha + I * c / 2) * w + xi + c * U * xi)

            def label(z):
                return reduce(v - 4 * z - 4 * (z.T * z)[0] * u)

            p = label(eta)
            q = label(adjusted)
            assert all(
                reduce(x.T * x)[0] == 0 and reduce(u.T * x)[0] == 2 for x in (p, q)
            )
            P = reduce(-left(p) * X / 4)
            Q = reduce(-moved(q) * X / 4)
            assert reduce(Q - P) == c * X / 2
            D = reduce(prior[4:, :] * (mu * E - left(p) / 4) * A)
            changed = reduce(prior[4:, :] * ((mu + c / 2) * E - moved(q) / 4) * A)
            fixed = reduce(prior[4:, :] * (mu * E - moved(q) / 4) * A)
            assert D == changed and reduce(D - fixed) == c * eye(4) / 2
            for z in [1, -1, 3]:
                assert reduce((1 - z * c / 2) * X + z * Q) == reduce(X + z * P)
            rows.append([packed(p), packed(q), packed(D)])
        tests.append([str(c), str(height), packed(recovery), rows])
    return {"basis": packed(X), "witnesses": tests}


if __name__ == "__main__":
    emit(run)
