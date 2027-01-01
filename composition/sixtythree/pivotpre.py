"""Two fixed continuation inputs with independent projective gains."""

import numpy as np

from ..sixtyone.spinorplanes import L
from ._write import emit


def run():
    # Gaussian integers. Every operation below stays below 10^10.
    I = 1j
    E = np.eye(8, dtype=complex)
    _one, a, b, w, p, *_ = E
    u, v = a + I * b, a - I * b

    def left(x):
        return np.einsum("i,ijk->jk", x, L)

    U = left(u)

    def wedge(x, y):
        return np.outer(x, y) - np.outer(y, x)

    def proportional(x, y):
        return (np.any(x) == np.any(y)) and not np.any(wedge(x, y))

    def vector(v):
        assert np.all(v.real == v.real.astype(int)) and np.all(
            v.imag == v.imag.astype(int)
        )
        return [[int(z.real), int(z.imag)] for z in v]

    tape = []
    for s in (-2, 1, I, 0, 1 - I):
        F = E + 2 * s * wedge(w, u) - 2 * s**2 * np.outer(u, u)
        B = np.array([F @ left(F.T @ x) @ F.T for x in E])
        assert np.array_equal(np.einsum("i,ijk->jk", u, B), U)
        assert np.array_equal(F.T @ F, E)
        tape.append(B)
    labels = []
    for i in range(1, 8):
        for j in range(1, 8):
            if i == j or (i, j) == (1, 2):
                continue
            labels.append(E[i] + I * E[j])
    P = U @ p
    labels.extend([P, p - I * E[5], v + 2 * p - u, v + 2 * w - u, w + I * p, P + u])
    results = []
    for h in labels:
        assert not h @ h and not proportional(u, h)
        readings = []
        operators = []
        for B in tape:
            M = np.einsum("i,ijk->jk", h, B)
            operators.append(M)
            readings.append([M @ v, M @ p, M @ P])
        which = []
        hidden = not np.any(U @ h)
        for i, X in enumerate(readings):
            for j0, Y in enumerate(readings[:i]):
                assert (not np.any(operators[i] @ operators[j0])) == hidden
                mask = sum((1 << j) for j in range(2) if not proportional(X[j], Y[j]))
                assert mask
                assert not all(proportional(X[j], Y[1 - j]) for j in range(2))
                assert not (proportional(X[0], Y[2]) and proportional(X[2], Y[0]))
                if h @ u:
                    assert mask & 2 and not proportional(X[2], Y[2])
                else:
                    assert mask & 1
                which.append(mask)
        results.append([vector(h), which, [vector(t) for t in readings[0]], hidden])
    return {
        "unordered_pairs": len(labels) * 10,
        "labels": results,
        "heights": [
            max(
                max(abs(x) for x in np.r_[t.imag.flatten(), t.real.flatten()])
                for t in tape
            )
        ],
    }


if __name__ == "__main__":
    emit(run)
