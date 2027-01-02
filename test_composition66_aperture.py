"""Read the actual rotations in the three ports."""

import numpy as np

from composition.fiftyseven.choicesbase import past


def test_port():
    A = past(66, "aperture")
    E, B, C, D = map(np.array, A["rotations"])
    for P in [C, D]:
        assert all(
            np.trace(Y) == 0 and np.array_equal(Y.T @ Y, E) for Y in (B, P, B.T @ P)
        )
    assert [np.linalg.matrix_rank(np.vstack([B - E, P - E])) for P in (C, D)] == [2, 3]
    assert np.array_equal(C.T @ D, np.diag([1, -1, -1]))
    assert [x[-1] for x in A["frames"]] == [301, 401, 301]
    assert all(z == d + 2 * v for v, d, z, _ in A["motion"])
