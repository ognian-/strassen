"""Four prepared dyads and two readings for an erased shared turn."""

from itertools import combinations, permutations, product

import numpy as np

from ..fortyseven.common import past
from ..sixty.lieorders import cd
from ._write import emit


def run():
    old = past(60, "lieproducts")["public"]["example"]["integral_three"]
    x, y = [np.asarray(old[k]) for k in ("x", "y")]
    e = np.eye(8, dtype=int)
    E = cd(8).transpose(0, 2, 1)

    def place(a, b):
        J = E[a[0]] @ E[a[1]]
        K = E[b[0]] @ E[b[1]]
        M = np.array([J, K, -J @ K])
        basis = np.vstack(
            [np.vstack([v, -J @ v, -K @ v, J @ K @ v]) for v in (e[0], e[4])]
        )
        return basis, M

    S, _ = place((4, 5), (4, 6))
    v = np.ones(5, dtype=int)
    U = np.array([[0, 1, -1, 0], [0, 0, 1, 1]])
    V = np.array([[1, 1, 1, -1], [1, 1, -1, 1]])
    shifts = []
    ranks = []
    for i in [0, 1]:
        a, b = (
            x[5 * i : 5 * i + 5, 4 * i : 4 * i + 4],
            y[5 * i : 5 * i + 5, 4 * i : 4 * i + 4],
        )
        signs = np.array([1, 1, 1, (-1) ** i])
        u, w = U * signs, V * signs
        delta = u.T @ w - (a.T * v) @ b
        assert np.array_equal(delta, np.diag(np.diag(delta)))
        shifts.append(np.diag(delta).tolist())
        cheap = []
        for c in product(range(3), repeat=5):
            if not any(c):
                continue
            R = (a.T * np.array(c)) @ b % 3
            if all(
                (R[h, j] * R[k, l] - R[k, j] * R[h, l]) % 3 == 0
                for h, k, j, l in permutations(range(4))
            ):
                cheap.append(c)
            assert np.any(R - np.diag(np.diag(R)))
        ranks.append(cheap)
    # Can the same per-cycle parity construction have height one?
    ix = ~np.eye(4, dtype=bool)
    triples = [np.array(p) for p in product((-1, 0, 1), repeat=4)]
    atoms = {
        np.outer(a, b)[ix].astype(np.int8).tobytes() for a in triples for b in triples
    }
    low = []
    for signs in product([-1, 1], repeat=4):
        target = ((x[:5, :4].T * np.asarray([1, *signs])) @ y[:5, :4])[ix].astype(
            np.int8
        )
        if any(
            (target - np.frombuffer(z, dtype=np.int8)).tobytes() in atoms for z in atoms
        ):
            low.append(signs)
    results = []
    for a, b in permutations(list(combinations(range(4, 8), 2)), 2):
        if not set(a) & set(b):
            continue
        T, M = place(a, b)
        perm = S.T @ T
        assert np.array_equal(perm.T @ perm, e)
        raw = np.array([np.outer(z @ perm, w @ perm) for z, w in zip(x, y)])
        for q, goal in zip(old["read"], M):
            assert np.array_equal(
                goal,
                np.einsum("i,ijk->jk", q["terms"], raw)
                + perm.T @ np.diag(q["coordinate_terms"]) @ perm,
            )
        charges = []
        for i in range(2):
            Z = np.zeros((4, 8), dtype=int)
            Z[:, 4 * i : 4 * i + 4] = np.diag([1, 1, 1, (-1) ** i])
            first = U @ Z @ perm
            second = V @ Z @ perm
            delta = perm.T @ Z.T @ np.diag(shifts[i]) @ Z @ perm
            for j in range(5):
                rest = first.T @ second - delta
                for k, r in enumerate(v):
                    if k != j:
                        rest -= r * raw[5 * i + k]
                assert np.array_equal(rest * v[j], raw[5 * i + j])
            charges.append([int(abs(z).max()) for z in (first, second, delta)])
        results.append([a, b, charges])
    return {
        "signs": v.tolist(),
        "left": U.tolist(),
        "right": V.tolist(),
        "diagonal": shifts,
        "cuts": ranks,
        "small": low,
        "returns": results,
    }


if __name__ == "__main__":
    emit(run)
