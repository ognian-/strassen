"""A three-leg sign lift, physical parenthesizations and the movable pair bank."""

import itertools as it
from collections import Counter

import numpy as np

from composition.sixty.lieorders import Order, echelon, exact_divide
from composition.sixty.lieproducts import OMEGA, E, P, off

from ._write import emit
from .planes import frame_list

I = np.eye(8, dtype=int)
J = P[4, 5]
HALVES = [exact_divide(J + z * J @ OMEGA, 2) for z in [1, -1]]
U = E[1] @ E[4]
D = I.copy()
D[1, 1] = D[4, 4] = -1


def edge_numbers(m):
    return [
        (int(i), int(j)) for i, j in zip(*np.where(np.triu(m, 1) != 0), strict=True)
    ]


def pair_chart(o):
    counts = Counter()
    for _, g in frame_list(o):
        merged = exact_divide(g.T @ J @ g, 4)
        match = []
        for i in [0, 4]:
            nonzero = np.flatnonzero(merged[i])
            assert len(nonzero) == 1
            r = int(nonzero[0]) ^ i
            assert all(merged[j, j ^ r] in (-1, 1) for j in range(i, i + 4))
            match.append(r)
        counts[tuple(match)] += 1
    return {f"{i},{j}": v for (i, j), v in sorted(counts.items())}


def pentagon():
    cols = []
    for channel, t in it.product([0, 1], range(2)):
        M = HALVES[t]
        terms = []
        assert len(edge_numbers(M)) == 2
        for i, j in edge_numbers(M):
            z = np.outer(I[i] + I[j], I[j] - I[i])
            terms.append(M[i, j] * (z + np.diag(I[i] - I[j])))
            cols.append(np.kron(I[channel, :2], off(z)))
        assert np.array_equal(sum(terms), M)
    targets = np.array([[np.kron(I[c, :2], off(m)) for c in range(2)] for m in HALVES])
    assert np.array_equal(U @ J @ U.T, -J)
    assert np.array_equal(U @ HALVES[0] @ U.T, -HALVES[1])
    traces = []
    for k in range(9):
        early = [0, 2, 1, 3, 4, 6, 5, 7][:k]
        visits = []
        for t in (0, 1):
            scalar = sorted(set(early) | {2 * t, 2 * t + 1})
            both = sorted(set(scalar) | {4 + 2 * t, 5 + 2 * t})
            for group, goal in (
                (early, []),
                (scalar, [targets[t, 0]]),
                (both, list(targets[t])),
            ):
                if not group:
                    continue
                _, r = echelon(np.array([[cols[j] for j in group] + goal]), 101)
                assert r[0] == len(group)
            visits.append([len(scalar), len(both)])
        assert np.max(visits, axis=0).tolist() == [
            max(k, 2 + (k + 1) // 2),
            4 + (k + 1) // 2,
        ]
        traces.append(visits)
    return {"edges": [edge_numbers(z) for z in HALVES], "early_charges": traces}


def ordered(o):
    def lattice(M):
        return exact_divide(o.V @ M @ o.U, 2)

    T = lattice(U)
    B = lattice(D)
    C = o.C @ T @ o.C
    for A in [T, B, C]:
        assert np.array_equal(A.T @ o.G @ A, o.G)
    for x, y in it.product(I, repeat=2):
        for p, q, r in [(B, T, T), (C, B, C), (T, C, B)]:
            left = o.L(p @ x) @ (q @ y)
            right = r @ (o.L(x) @ y)
            assert np.array_equal(left, right)
    a = o.V @ (I[1] + I[2] + I[3])
    b = o.L(o.C @ a) @ o.V[:, 4]
    prod = o.L(a) @ b
    assert np.array_equal(prod, 3 * o.V[:, 4])
    naive = o.L(B @ a) @ (B @ b)
    assert (naive % 3).any() and not (o.L(B @ a) @ (T @ b) % 3).any()

    # A and B have norm three. The ordered product of left arrows has
    # index 3^8. Its image is contained in the intermediate of index 3^4.
    A = o.L(a) @ o.units.T
    Z = o.R(b) @ o.C @ o.units.T
    left = o.L(A.T) @ o.L(Z.T)
    right = o.R(Z.T) @ o.R(A.T)
    actual = left @ o.e
    assert np.array_equal(actual, right @ o.e)
    assert np.all(o.N(actual) == 9)
    assert np.all(o.N(A.T) == 3) and np.all(o.N(Z.T) == 3)

    def equal(P, Q):
        return ~np.any((P @ Q) % 9, axis=(-2, -1))

    first = ~np.any((o.L(o.C @ a) @ o.L(A.T)) % 3, axis=(-2, -1))
    second = ~np.any((o.R(o.C @ b) @ o.R(Z.T)) % 3, axis=(-2, -1))
    fixed = np.all(actual == prod, axis=-1)
    origL = equal(o.L(o.C @ b) @ o.L(o.C @ a), left)
    origR = equal(o.R(o.C @ a) @ o.R(o.C @ b), right)
    factL = equal(o.L(actual @ o.C.T), left)
    factR = equal(o.R(actual @ o.C.T), right)
    mixed = equal(o.L(Z.T @ o.C.T) @ o.L(A.T @ o.C.T), right)
    joint = np.column_stack([fixed, first, second, origL, origR, factL, factR, mixed])

    def classes(M):
        spaces, _ = echelon(M.transpose(0, 2, 1), 3)
        return len(np.unique(spaces[fixed], axis=0))

    def code(bits):
        return "".join(str(int(x)) for x in bits)

    evidence = {}
    for u, bits in zip(o.units, joint, strict=True):
        name = code(bits)
        z = evidence.setdefault(name, {"count": 0, "unit_doubled": (o.U @ u).tolist()})
        z["count"] += 1
    return {
        "naive_twice": (o.U @ naive).tolist(),
        "fixed": int(sum(fixed)),
        "intermediates": [classes(o.L(A.T)), classes(o.R(Z.T))],
        "classes": evidence,
    }


def run():
    data = {"pentagon": pentagon()}
    for name in ("graves", "double", "octaves"):
        o = Order(name)
        data[name] = {"moves": ordered(o), "chart": pair_chart(o)}
    return data


if __name__ == "__main__":
    emit(run)
