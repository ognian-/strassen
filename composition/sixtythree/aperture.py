"""One ordered return to a named doubling generator. The bit uses a live date."""

from functools import cache
from itertools import combinations, permutations, product

import numpy as np

from ..sixtytwo.aperture import ROWS, advance, balls, history, table
from ._write import emit

I = np.eye(3, dtype=int)


def block(A, B):
    W = np.eye(8, dtype=int)
    W[1:4, 1:4] = A
    W[5:, 5:] = B
    return W


def pull(M, W):
    return np.einsum("pq,ipr,ia,rb->aqb", W, M, W, W)


def charts():
    M = table()
    R = np.roll(I, 1, axis=0)
    S = np.diag([-1, -1, 1])
    U = S @ R.T @ S
    E = np.eye(8, dtype=int)
    F = np.diag([1] * 4 + [-1] * 4)
    T = []
    G = [
        W
        for v in permutations(I.tolist())
        for k in product([1, -1], repeat=3)
        if round(np.linalg.det(W := np.array(v) @ np.diag(k))) == 1
    ]
    assert len(G) == 24
    for A in [R.T, U]:
        labels = [I, R, A]
        laws = [pull(M, block(X, I)) for X in labels]
        for X, N in zip(labels, laws, strict=True):
            assert np.array_equal(M[:4, :4, :4], N[:4, :4, :4])
            assert np.array_equal(N, pull(N, F))
            assert np.array_equal(N[1:4, 5:, 4].T, X)
            assert all(np.array_equal(N[0, :, j], E[j]) for j in range(8))
        triples = [int(np.trace(X.T @ Y)) for X, Y in combinations(labels, 2)]
        answers = [X.T @ Y @ X.T @ Z for X, Y, Z in permutations(labels)]
        # Evaluate the ordered returned word, using the actual right
        # multiplications in the named laws, not an installed trace map.
        for (X, Y, Z), K in zip(permutations(laws), answers, strict=True):
            actual = X[:, :, 4].T @ Y[:, :, 4].T @ X[:, :, 4].T @ Z[:, :, 4].T
            assert np.array_equal(actual[1:4, 1:4], K)
        T.append(
            (
                laws,
                {
                    "mixed": [a.tolist() for a in labels],
                    "pairs": triples,
                    "steps": [int(np.trace(a)) for a in answers],
                },
            )
        )
    assert T[0][1]["pairs"] == T[1][1]["pairs"] == [0, 0, 0]
    assert [set(r["steps"]) for _, r in T] == [{3}, {-1}]
    frames = []
    for A, B in product(G, repeat=2):
        mask = sum(
            1 << j
            for j in range(3)
            if np.array_equal(T[1][1]["mixed"][j] @ A, B @ T[0][1]["mixed"][j])
        )
        if mask.bit_count() >= 2:
            W = block(A, B)
            assert all(
                np.array_equal(T[0][0][j], pull(T[1][0][j], W))
                for j in range(3)
                if mask >> j & 1
            )
            frames.append([mask, A.tolist(), B.tolist()])
    assert {v[0] for v in frames} == {3, 5, 6}
    fourth = 2 * np.ones((3, 3), dtype=int) - 3 * I
    assert np.array_equal(fourth @ fourth.T, 9 * I)
    # 3 times the rotation matrix of the common half-turn.
    values = [[int(np.trace(fourth.T @ np.array(X))) for X in r["mixed"]] for _, r in T]
    assert values == [[-3, 6, 6], [-3, 6, -2]]
    return {"models": [r for _, r in T], "frames": frames, "fourth": values}


@cache
def legal(counts, c):
    # The additional late observation is either trusted or
    # falls under the same one-error contract as the old rows.
    if c != "damaged":
        return balls(counts, "algebra", c == "trusted")
    R = [i for i, t in zip(ROWS, counts, strict=True) for _ in range(t)] + [4]
    groups = {}
    for h in range(8):
        _, w, _, P, u = history(h)
        acts = {(k, w, u) for k in P}
        raw = sum(((h & r).bit_count() % 2) << j for j, r in enumerate(R))
        for er in [0, *[1 << b for b in range(len(R))]]:
            key = raw ^ er
            groups[key] = groups.get(key, acts) & acts
    return all(groups.values())


def shifts():
    rows = {}
    initial = {(0, 0, 0, 0): (0, ())}
    for t in range(1, 6):
        initial = advance(initial, t, 2, 0)
    initial = {v: s for v, s in initial.items() if balls(v, "stable")}
    for rule in ["blind", "trusted", "damaged"]:
        for label in ["other", "vacate", "last"]:
            if rule == "blind" and label != "other":
                continue
            entries = []
            banks = {0: initial}
            for j in range(6, 19):
                old = banks[0]
                banks = {s: advance(V, j, 2, 0) for s, V in banks.items()}
                if label != "other":
                    banks[j] = old
                best = None
                for t, bank in banks.items():
                    if (label == "vacate" and not t) or (label == "last" and j != t):
                        continue
                    feasible = [
                        (cost, t or j, v, path)
                        for v, (cost, path) in bank.items()
                        if legal(v, rule)
                    ]
                    if feasible and (best is None or min(feasible) < best):
                        best = min(feasible)
                if best and (not entries or entries[-1][1][0] > best[0]):
                    entries.append([j, best])
            rows[rule + "_" + label] = entries
    return rows


def run():
    return {"gauges": charts(), "clocks": shifts()}


if __name__ == "__main__":
    emit(run)
