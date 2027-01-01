"""What the pure-label receiver loses without a real structure."""

from sympy import I, Matrix, diag, eye, zeros

from ..sixty.choicesbase import emit
from .spinorplanes import L
from .spinorplanes import R as RIGHT
from .spinorsigns import encode


def run():
    A = [Matrix(m.tolist()) for m in L]
    B = [Matrix(m.tolist()) for m in RIGHT]
    identity = eye(8)
    units = identity.columnspace()
    u, v = units[1] + I * units[2], units[1] - I * units[2]
    w = units[3]
    F = identity + 2 * (w * u.T - u * w.T) - 2 * u * u.T

    def left(x):
        return sum((n * m for n, m in zip(x, A, strict=True)), zeros(8))

    def right(x):
        return sum((n * m for n, m in zip(x, B, strict=True)), zeros(8))

    def intersection(X, Y):
        return 8 - X.row_join(Y).rank()

    for p in (u, v):
        assert (p.T * p)[0] == 0
    expand = lambda m: m.applyfunc(lambda z: z.expand())
    assert (u.T * v)[0] == 2 and expand(F * u) == u
    assert expand(F.T * F) == identity and F.det() == 1 and F * units[0] == units[0]
    assert F.H * F != identity
    seen = [
        intersection(side(x), expand(F * side(expand(F.T * x))))
        for x in (u, v)
        for side in (left, right)
    ]
    assert seen[:2] == [4, 4] and seen[2] < 4
    # Compare exactly the same x,y, allowing their lifts to differ.
    J = A[1] * A[2]
    C = identity[:, 4:]
    E = C + I * J * C
    p = -A[1] * C
    q = A[1] * C
    value = p.T * E + E.T * q
    assert F * E == E
    assert left(u) * p == E and right(u) * q == E
    assert F * left(u) * p == E and F * right(u) * q == E
    assert value == (F * p).T * E + E.T * F * q
    assert expand(F * left(F.T * v) * F.T) != left(v)
    y = F * left(F.T * units[4]) * F.T * units[5]
    assert y == F * units[1] and y != units[1]
    # Complementary pure planes and one normal form. Work on exactly
    # two columns per eigenspace and solve using bilinear pairing only.
    corrections = []
    jets = []
    base = Matrix.hstack(*left(u).columnspace())
    extra = Matrix.hstack(*left(v).columnspace())
    chart = base.row_join(extra)
    inverse = chart.inv()
    u0 = inverse[:4, :] * u
    for f in (identity, F):
        lhs = expand(f * left(f.T * units[1]) * f.T)
        other = expand(f * left(f.T * units[2]) * f.T)
        assert lhs * units[2] == w
        P = expand(C + I * lhs * other * C)
        Q = expand(C - I * lhs * other * C)
        assert P.row_join(E).rank() == 2
        P = E
        p = -lhs * P / 2
        q = lhs * P / 2
        assert expand((lhs + I * other) * p) == P
        assert expand((-lhs - I * other) * q) == P
        Omega = expand(p.T * P + P.T * q)
        assert Omega == value
        U = Matrix.hstack(*P.columnspace())
        V = Matrix.hstack(*Q.columnspace())
        W = U.row_join(V)
        assert W.rank() == 4
        assert U == P[:, [0, 1]]
        action = expand(-(V.T * U).inv().T * Omega[:2, :2].T)
        assert expand(lhs * U) == expand(V * action)
        assert expand(lhs * V) == expand(-U * action.inv())
        K = diag(-I, -I, I, I)
        assert expand(-lhs * W * K) == expand(other * W)
        corrections.append(encode(action))
        # A single left plane along u + t - (t^2/4) v, in one fixed
        # ambient splitting. The first graph coefficient loses the
        # difference of the transports. The second restores it.
        lu = expand(lhs + I * other)
        lv = expand(lhs - I * other)
        assert lu == left(u)
        assert expand(f * right(f.T * u) * f.T) == right(u)
        Z = expand(-lv * base / 4)
        assert expand(lu * Z) == base
        for t in (1, 2, -1):
            point = base + t * Z
            assert expand((lu + t * identity - t**2 * lv / 4) * Z) == point
            assert expand(point.T * point) == zeros(4)
        N = expand(inverse * Z)
        S, K = N[:4, :], N[4:, :]
        first, second = K, expand(-K * S)
        for scale, offset in ((1, 0), (3, -1), (-1, 2)):
            R = scale * first
            Q = offset * first + scale**2 * second
            project = expand(base * R.inv() * inverse[4:, :])
            # Recover both jet coefficients with unknown change of time.
            a = 1 / expand(project * units[0])[1]
            assert a == scale and expand(a * project) == lu
            raw = expand(extra * R / a - base * R.inv() * Q / a)
            mismatch = expand(v.T * raw * u0)[0] / 2
            Z0 = expand(raw - base * mismatch)
            assert Z0 == Z
            recovered = expand(
                -4 * Z0 * inverse[:4, :] * (identity - Z0 * inverse[:4, :] * lu)
            )
            assert recovered == lv
        for R in (first, second):
            assert all(p.is_integer for x in 16 * R for p in x.as_real_imag())
        jets.append([encode(16 * first), encode(16 * second)])
    assert jets[0][0] == jets[1][0] and jets[0][1] != jets[1][1]
    changed = v + 2 * w - u
    c = I / 2
    assert expand(changed.T * changed)[0] == 0 and expand(u.T * changed)[0] == 2
    shifted = expand(F * left(expand(F.T * changed)) * F.T)
    assert expand(shifted * units[0]) == changed
    lift = expand(-left(v) * base / 4)
    altered = expand(-shifted * base / 4)
    assert altered == expand(lift + c * base)
    for z in (1, 2, -1, I):
        alt = z / (1 - c * z)
        assert expand((1 - c * z) * (base + alt * altered)) == expand(base + z * lift)
    # Fix the full left plane at 1+i e_1. A shear of the complementary
    # spectral space moves the right plane but preserves the left plane.
    h = units[0] + I * units[1]
    r, s = left(h) * units[2], left(h) * units[4]
    g = identity + r * s.T - s * r.T
    assert (
        g.T * g == identity and g.det() == 1 and g * h == h and g * units[0] == units[0]
    )
    guard = [intersection(X, g * X) for X in (left(h), right(h), left(h.conjugate()))]
    assert guard[0] == 4 and guard[1] < 4 and guard[2] < 4
    return {
        "shear": encode(F),
        "pure": seen,
        "normal": encode(value),
        "product": encode(y),
        "recovered": corrections,
        "ordinary": guard,
        "jets_times_sixteen": jets,
        "unmarked_complement": encode(changed),
    }


if __name__ == "__main__":
    emit(run)
