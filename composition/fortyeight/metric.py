"""Kron response and its derivative, plus marked Work2 contractions."""

from math import sqrt

import numpy as np

from ..retrospective.topology import contract, faces, flow, pairing, work2_loops


def disk(r, v):
    D, J = np.zeros((2, 6, 6))
    for f in ((0, 1, 4), (1, 5, 4), (1, 2, 5), (2, 3, 5), (3, 4, 5), (3, 0, 4)):
        s = sum(r[i] for i in f)
        rho = sqrt(np.prod(r[list(f)]) / s)
        rate = (sum(v[i] for i in f) - sum(v[i] * r[i] for i in f) / s) / 2
        for i, j in zip(f, f[1:] + f[:1]):
            e = np.eye(6)[i] - np.eye(6)[j]
            W = np.outer(e, e) * rho / (r[i] + r[j])
            D += W
            J += W * (rate - (r[i] * v[i] + r[j] * v[j]) / (r[i] + r[j]))
    A = np.vstack([np.eye(4), -np.linalg.solve(D[4:, 4:], D[4:, :4])])
    return A.T @ D @ A, A.T @ J @ A


def run(times, inputs):
    r = np.array([1.0, 1.4, 0.8, 1.3, 0.51, 0.73])
    v = np.eye(6)[4]
    S, J = disk(r, v)
    h = 1e-5
    error = np.max(
        abs(
            (disk(r * np.exp(v * h), v)[0] - disk(r * np.exp(-v * h), v)[0]) / (2 * h)
            - J
        )
    )
    assert error < 1e-8 and np.max(np.triu(S, 1)[np.triu_indices(4, 1)]) < 0
    assert np.allclose(S, disk(2 * r, v)[0]) and np.allclose(disk(r, np.ones(6))[1], 0)
    loops = work2_loops()
    full = {k: flow(x) for k, x in loops.items()}
    new = {k: flow(contract(x)) for k, x in loops.items()}

    def gram(L):
        return np.array([[pairing(a, b) for a in L.values()] for b in L.values()])

    R = gram(full) - gram(new)
    marked = {k: set(x) for k, x in new.items()}
    for j, k in enumerate(loops):
        marked[k].add(("resource", tuple(R[j].nonzero()[0])))
    assert faces(marked) == faces({k: set(x) for k, x in full.items()})
    assert np.array_equal(
        gram(full), [[len(x & y) for x in marked.values()] for y in marked.values()]
    )
    from fractions import Fraction

    seam = [str(Fraction(x + 1, 2 * x + 1) - Fraction(1, 2)) for x in (1, 2)]
    assert np.allclose(disk(2 * r, v / 2)[1], J / 2)
    return {
        "response": S.tolist(),
        "sensitivity": J.tolist(),
        "error": float(error),
        "correction": R.tolist(),
        "rank": int(np.linalg.matrix_rank(R)),
        "panels": faces(marked),
        "seam": seam,
    }
