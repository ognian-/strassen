"""Completed Abel charts, the actual kernel and its change under a local frame."""

import sympy as sp

from ._descentcheck import equal


def run(times, inputs):
    X, a, b, s, u, v, h, c, Y = sp.symbols("X a b s u v h c Y")

    def f(A, B):
        return B**2 - s * A * B - A**3

    # Basis X-a, Y-b of the moving ideal.
    M = sp.Matrix([[b, X**2 + X * a + a**2 + s * b], [X - a, s * X - b]])
    equal(M.trace(), s * X)
    equal(M.det(), -(X**3) - f(a, b))
    # Matrix of multiplication by Y on X, x-u upstairs.
    A = u * (u - s)
    B = A * (s - u)
    K = sp.Matrix([[u * X, X - A], [X**2, (s - u) * X]])
    H = sp.Matrix([[u - s, 1], [1, 0]])
    assert H.det() == -1
    assert (M.subs({a: A, b: B}) * H - H * K).applyfunc(sp.expand).is_zero_matrix
    equal(f(A, B), 0)
    equal(f(a, s * a - b), f(a, b))
    # Derivative in both deformation variables at the nonfree point.
    tangent = sp.Matrix.hstack(
        *[M.diff(t).subs({a: 0, b: 0, X: 0}).reshape(4, 1) for t in (a, b)]
    )
    assert tangent[[2, 0], :].det() == -1
    # Change of conductor generator c+h*x.
    shifted = (c + s * h) * u / (c + h * u)
    equal(shifted - u, -h * A / (c + h * u))
    equal(shifted * (shifted - s), A * c * (c + s * h) / (c + h * u) ** 2)
    equal(sp.diff(shifted, u), c * (c + s * h) / (c + h * u) ** 2)
    # Centre at half the second branch. A local normalized point has
    # x=v+s/2, alpha=X=v^2-s^2/4, beta=Y-sX/2=v*alpha.
    alpha = v * v - s * s / 4
    beta = alpha * v
    equal(f(alpha, beta + s * alpha / 2), 0)
    equal(f(X, Y + s * X / 2), Y**2 - X**2 * (X + s**2 / 4))
    return {
        "ideal": [list(map(str, k)) for k in M.tolist()],
        "kernel": [list(map(str, k)) for k in K.tolist()],
        "change": [list(map(str, k)) for k in H.tolist()],
        "reflection": [str(a), str(s * a - b)],
        "tangent": [list(map(str, k)) for k in tangent.tolist()],
        "frame_change": str(shifted),
    }
