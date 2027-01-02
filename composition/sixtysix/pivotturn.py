"""One undisclosed reversal in the physically transported nilpotent plane."""

from ..sixtyfour.pivotports import L, np
from ._write import emit


def run():
    E = np.eye(8, dtype=complex)
    one, a, b, w, *_ = E

    def left(x):
        return np.einsum("i,ijk->jk", x, L)

    u, v = a + 1j * b, a - 1j * b
    U, V = left(u), left(v)
    assert np.array_equal(U @ V + V @ U, -4 * E)
    g = V @ E[4]
    records = []
    for p in (0, 1, 2):
        l = p / 2
        h = g - l / 2 * (U @ g)
        assert (
            np.any(U @ h)
            and h @ v == h @ u == h @ h == 0
            and np.array_equal(V @ h, 2 * l * h + l * l * (U @ h))
        )
        for c in (0, 1, -1, 1j):
            z = -1j * c
            F = (
                E
                + 2 * z * (np.outer(w, u) - np.outer(u, w))
                - 2 * z * z * np.outer(u, u)
            )
            x = h + c * U @ h
            B = F @ left(F.T @ x) @ F.T
            assert np.array_equal(B, left(h) @ (E - c * U))
            for t in (0.0625, 0.125, 0.25, 0.375, -0.125, -0.25):
                q = one + t * v
                for d in (1, -1):
                    y = F @ (left(F.T @ q) @ (F.T @ x)) if d < 0 else B @ q
                    shift = 1 - 2 * l * t * d
                    v0 = shift * (h + c * U @ h) - l * l * t * d * U @ h
                    assert np.array_equal(y, v0)
        records.append(
            [
                l,
                [
                    2 * l * l * t / (1 - 4 * l * l * t * t)
                    for t in (0.0625, 0.125, 0.25, 0.375, -0.125, -0.25)
                ],
            ]
        )
    return records


if __name__ == "__main__":
    emit(run)
