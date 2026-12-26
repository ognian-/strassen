"""A uniform off-support estimate, including integral products and actual edits."""

import numpy as np

from ..fiftythree import tradeoff as prior
from .opposite import maps, representatives

PRICES = (1, 1, 1, 1)


def tests():
    all_tests = maps()
    return [all_tests[0], prior.maps()[1], *all_tests[-2:]]


def eightfold(t):
    p = prior.panel(t)
    return [
        *[
            sum(
                p[sum(((s >> i) & 1) << g[i] for i in range(4)) - 1]
                for _, g in prior.orientations()
            )
            for s in range(1, 16)
        ],
        8 * p[15],
        2 * sum(p[16:20]),
        *[
            sum(p[20 + prior.change(e, g)] for _, g in prior.orientations())
            for e in range(16)
        ],
    ]


def prices():
    bills = [eightfold(M) for M in tests()]
    w = (np.array(PRICES) @ bills).tolist()
    P = max(w[:15])
    I = w[15]
    G = 2 * P + w[16]
    assert (P, I, G) == (96, 320, 256)
    assert I + G == 6 * P
    assert min(w[17 + e] - G for e in range(16) if e % 5) == 8
    assert {P - w[i] for i in [0, 1, 3, 7]} == {8}
    return {
        "readings": bills,
        "weights": PRICES,
        "sum": w,
        "product": P,
        "block": I,
        "deletion": G,
    }


def cycle_test(tests):
    A = np.zeros((16, 16), dtype=int)
    raw = []
    loss = np.zeros(16, dtype=int)
    for j, (t, k) in enumerate(zip(tests, PRICES, strict=True)):
        L, P, Q = t
        # The second observation is ordinary rank of an invertible diagonal.
        # All others have both full observed row and column ranks on a block.
        H = prior.pair_loss(t, j == 1)
        raw.append(H.tolist())
        if j != 1:
            R = np.kron(np.eye(2, dtype=int), P)
            S = np.kron(np.eye(2, dtype=int), Q)
            G = prior.matrix(L, [], True)
            K = prior.kernel((R @ G @ S).T)
            per = [
                prior.rank(K @ R @ (prior.matrix(L, [e]) ^ G) @ S) for e in prior.ARCS
            ]
            for _, g in prior.orientations():
                loss += k * np.array([per[prior.change(i, g)] for i in range(16)])
        for rev, g in prior.orientations():
            v = [prior.change(i, g) for i in range(16)]
            B = H[v, :][:, v]
            A += k * (B.T if rev else B)
    assert int(A.max()) == 76 and int(loss.max()) == 48
    return A, raw, loss


def binary_rank(A):
    packed = np.packbits(A.astype(np.uint8) & 1, axis=1, bitorder="little")
    pivots = {}
    for s in packed:
        m = int.from_bytes(s.tobytes(), "little")
        while m:
            i = m.bit_length()
            if i not in pivots:
                pivots[i] = m
                break
            m ^= pivots[i]
    return len(pivots)


def cost4(t, word):
    L, P, Q = t

    # Construct the observed matrices directly as arrays of little rectangles.
    # This avoids dense multiplications of several hundred rows.
    def rank(left, right):
        u, v = left.shape[0], right.shape[1]
        images = left @ L @ right
        h = len(word)
        G = np.kron(
            np.eye(h, dtype=int),
            np.block([[images[0], images[1]], [images[2], images[3]]]),
        )
        for j, e in enumerate(word):
            i, k, b = prior.ARCS[e]
            r = (2 * ((j + 1) % h) + i) * u
            c = (2 * j + k) * v
            G[r : r + u, c : c + v] ^= images[b]
        return binary_rank(G)

    A = np.eye(L.shape[-1], dtype=int)
    return rank(P, A) + rank(A, Q) - rank(P, Q)


def remaining(maps, A, increment, G):
    cases = []
    for n in range(2, 1 + int(A.max()) // increment):
        words = representatives(n, False, A, increment * n + 1)
        row = []
        for v, c in words:
            p = [
                sum(cost4(t, prior.orient(v, r, g)) for r, g in prior.orientations())
                for t in maps
            ]
            extra = sum(w * k for w, k in zip(p, PRICES, strict=True)) - G * n
            assert extra >= 8 * n
            row.append([v, c, p, extra])
        cases.append({"length": n, "orbits": row})
    return cases


def run(times, inputs):
    panel = prices()
    T = tests()
    A, raw, loss = cycle_test(T)
    increment = panel["block"] - panel["deletion"] - int(loss.max()) - 8
    assert increment == 8
    cases = remaining(T, A, increment, panel["deletion"])
    assert len(cases) == 8
    return {
        "prices": panel,
        "loss": loss.tolist(),
        "adjacent": raw,
        "pair_sum": A.tolist(),
        "cycles": cases,
        "off_per_unit": 4,
    }
