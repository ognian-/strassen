"""Exact rank versus Hamming distance for two by two by m multiplication.

All lower-certificate calculations use the binary field. The constructive
side is evaluated over the integers. No rank optimizer is used at replay.
"""

from collections import Counter
from itertools import product

import numpy as np

from .eight import kernel, matrix
from .rigidboxes import evaluation, mixed, orbit, rank, standard, target, transpose
from .weighted import compositions, contribution

ARCS = tuple(product(range(2), range(2), range(4)))
WEIGHTS = (10, 17, 2, 14)
SECOND = (2, 3, 0, 2)


def bits(width, *rows):
    return np.array([[(v >> j) & 1 for j in range(width)] for v in rows])


def maps():
    identity = np.eye(1, dtype=int)
    K = np.array(
        [np.kron(np.eye(3, dtype=int), mixed(v)) for v in np.eye(4, dtype=int)]
    )
    U = bits(12, 18, 35, 72, 140, 260, 520, 1026, 2051)
    V = bits(12, 1, 32, 76, 132, 258, 528, 1024, 2048).T
    D = np.array([0, 1, 1, 0]).reshape(4, 1, 1)
    B = np.array(
        [
            bits(6, 40, 9, 33, 38, 40, 41),
            bits(6, 45, 42, 6, 56, 9, 26),
            bits(6, 5, 36, 20, 38, 29, 32),
            bits(6, 2, 36, 8, 18, 42, 4),
        ]
    )
    keep = bits(6, 1, 2)
    return [
        (K, U, V),
        (D, identity, identity),
        (np.ones_like(D), identity, identity),
        (B, keep, keep.T),
    ]


def square(swap, flip, i):
    return (i // 2 + (i % 2) * 2 if swap else i) ^ flip


def orientations():
    for rev, k in product(range(2), range(4)):
        yield rev, tuple(square(rev, k, i) for i in range(4))


def change(e, perm):
    i, j, s = ARCS[e]
    return perm[2 * i + j] * 4 + perm[s]


def orient(T, rev, perm):
    return [change(e, perm) for e in (reversed(T) if rev else T)]


def cost(G, P, Q):
    # Minimum rank with all entries in the unobserved rectangle free.
    return rank(P @ G) + rank(G @ Q) - rank(P @ G @ Q)


def core(M, T=(), path=True):
    L, P, Q = M
    G = matrix(L, [ARCS[i] for i in T], path)
    I = np.eye(2 * (len(T) + int(path)), dtype=int)
    return cost(G, np.kron(I, P), np.kron(I, Q))


def leaf(M, i):
    L, P, Q = M
    # Quotient the output by im(L[i^1]), restrict the input to ker(L[i^2]).
    # Retain exactly those observed rows and columns which still descend.
    R = kernel(L[i ^ 1].T)
    C = kernel(L[i ^ 2]).T
    p = kernel(kernel(P) @ R.T)
    q = kernel(kernel(Q.T) @ C).T
    return cost(R @ L[i] @ C, p, q)


def panel(M):
    L, P, Q = M
    assert rank(P) == len(P) and rank(Q) == Q.shape[1]
    units = [
        cost(sum(x * ((s >> i) & 1) for i, x in enumerate(L)), P, Q)
        for s in range(1, 16)
    ]
    return [
        *units,
        core(M),
        *(leaf(M, i) for i in range(4)),
        *(core(M, [e], False) for e in range(16)),
    ]


def measurements(tests):
    raw = [panel(m) for m in tests]
    # Sum over the eight gauges. Indices 15, 16..19 and 20..35 are
    # the intact block, four surviving centers and sixteen single edits.
    average = np.zeros((4, 36), dtype=int)
    for _, g in orientations():
        labels = [
            sum(((s >> i) & 1) << g[i] for i in range(4)) - 1 for s in range(1, 16)
        ]
        cols = [
            *labels,
            15,
            *(16 + g[i] for i in range(4)),
            *(20 + change(i, g) for i in range(16)),
        ]
        average += np.array(raw)[:, cols]
    first = np.array(WEIGHTS) @ average
    second = np.array(SECOND) @ average
    assert max(first[:15]) == 8 * 108 and max(second[:15]) == 8 * 20
    assert first[15] == 8 * 360 and second[15] == 8 * 66
    assert set(first[16:20]) == {8 * 72} and set(second[16:20]) == {8 * 14}
    assert Counter(int(first[20 + e]) for e in range(16) if e % 5) == {2596: 8, 2312: 4}
    return {
        "raw": raw,
        "sums": average.tolist(),
        "main": first.tolist(),
        "tie": second.tolist(),
    }


def adjacent(D, X, Y):
    # uD in row(Y), uX in row(D). Every left null vector of the cycle
    # is determined by the common value uX at this junction.
    Z = kernel(np.vstack([D, Y]).T)[:, : len(D)]
    H = Z @ X % 2
    return rank(H) + rank(D) - rank(np.vstack([H, D]))


def pair_loss(M, scalar):
    L, P, Q = M
    G = matrix(L, [], True)
    R = np.kron(np.eye(2, dtype=int), P)
    C = np.kron(np.eye(2, dtype=int), Q)
    A = [matrix(L, [e]) ^ G for e in ARCS]
    X = [R @ x for x in A]
    Y = [(x @ C).T for x in A]
    D = R @ G
    F = (G @ C).T
    assert rank(D) == len(D) and rank(F) == len(F)
    assert rank(D @ C) == (len(G) if scalar else rank(D) + rank(F) - core(M))
    rows = np.zeros((16, 16), dtype=int)
    for i, j in product(range(16), repeat=2):
        rows[i, j] = adjacent(D, X[i], X[j])
        if not scalar:
            rows[i, j] += adjacent(F, Y[j], Y[i])
    return rows


def cycles(tests):
    # J has a direct l + number-of-arcs formula. D has ordinary rank.
    P = [pair_loss(tests[j], j == 1) for j in (0, 1, 3)]
    A = np.zeros((16, 16), dtype=int)
    for rev, perm in orientations():
        v = [change(i, perm) for i in range(16)]
        for H, j in zip(P, (0, 1, 3), strict=True):
            block = H[v, :][:, v]
            A += WEIGHTS[j] * (block.T if rev else block)
    costs = [[rank(r @ x @ c) for x in w] for w, r, c in tests]
    # Scalar D is invertible along a path. J gains one per arc.
    per_arc = (
        2 * (WEIGHTS[0] * sum(costs[0]) + WEIGHTS[3] * sum(costs[3])) - 8 * WEIGHTS[2]
    )
    assert per_arc == 444
    spare = 8 * (360 - 288) - per_arc
    assert spare == 132 and A.max() == 576 and 5 * spare > A.max()
    exceptions = []
    for n in range(2, 5):
        for v in product(range(16), repeat=n):
            if any(A[i, j] < spare * n for i, j in zip(v, v[1:] + v[:1], strict=True)):
                continue
            assert len(set(v)) == 1 and v[0] % 5 == 0
            pieces = [
                sum(core(M, orient(v, rev, g), False) for rev, g in orientations())
                for M in tests
            ]
            total = sum(x * w for x, w in zip(pieces, WEIGHTS, strict=True))
            assert total > 8 * 288 * n
            exceptions.append([v, pieces, total])
    assert len(exceptions) == 12
    return {
        "arc": costs,
        "path_loss": per_arc,
        "raw_pairs": [h.tolist() for h in P],
        "cycle_loss": A.tolist(),
        "short_cycles": exceptions,
    }


def reductions():
    # The value 6 represents that degree and every higher degree.
    def side(n, mask):
        return 15 if n == 6 else contribution(n, mask)[0]

    table = []
    special = []
    for a, b, mask in product(range(7), range(7), range(16)):
        h = mask.bit_count()
        if h > min(a, b):
            continue
        x, y = max(a - 1, 0), max(b - 1, 0)
        undos = x + y - min(x, y, h)
        value = side(a, mask) + side(b, transpose(mask))
        table.append([a, b, mask, undos, value])
        if value >= 3 * undos or (a, b, mask) == (4, 4, 15):
            continue
        assert sorted((a, b)) == [1, 3] and h == 1 and value == 5
        marked = mask if a == 3 else transpose(mask)
        repeat = (marked.bit_length() - 1) ^ 1
        # The only bad pattern supplies the missing code twice.
        count = 0
        for z in compositions(2, 5):
            n = [int((marked >> i) & 1) + z[i] for i in range(4)]
            if not any(n[j] * n[j + 1] for j in (0, 2)):
                continue
            unique = any(
                n[i] == 1 and not marked >> i & 1 and n[i ^ 1] for i in range(4)
            )
            if unique:
                continue
            assert z[repeat] == 2
            count += 1
        assert count == 1
        special.append([a, b, mask, repeat])
    assert len(table) == 416 and len(special) == 8
    contribution.cache_clear()
    compositions.cache_clear()
    return {"charges": table, "double_supplies": special}


def bound(m, k):
    """Minimum rank with at most k edits, including k >= 4m."""
    if m < 1 or k < 0:
        raise ValueError("positive block count and nonnegative edit budget required")
    return max(0, (7 * m + 1) // 2 - k, (6 * (4 * m - k) + 6) // 7)


def construction(m, k, six=None):
    """Produce integral triples with the indicated optimum, in target(m) order."""
    if m < 1 or k < 0:
        raise ValueError("positive block count and nonnegative edit budget required")
    if six is None:
        six = orbit()[1]
    units = np.eye(2 * m, dtype=int)
    short = np.eye(4, dtype=int)
    n = max(0, 4 * m - k)
    if 2 * k <= m:
        paired = m // 2
        changed = k
        left = 4 * (m % 2)
    else:
        paired, left = divmod(n, 7)
        changed = paired
    assert 4 * (m - 2 * paired) >= left
    words = []
    seven = standard().reshape(7, 3, 4)
    for h in range(paired):
        a = h * 2
        sites = units[[a, a + 1, m + a, m + a + 1]]
        for x, y, z in six if h < changed else seven:
            words.append((np.asarray(x), np.asarray(y) @ sites, np.asarray(z) @ sites))
    for j in range(left):
        i, c = divmod(j % 4, 2)
        h = 2 * paired + j // 4
        words.append((short[j % 4], units[c * m + h], units[i * m + h]))
    return words


def signed():
    six = orbit()[1]
    rows = []
    for m in range(1, 21):
        a = target(m)
        ans = []
        for k in range(4 * m + 2):
            words = construction(m, k, six)
            assert len(words) == bound(m, k)
            v = a - evaluation(words)
            assert int(v.sum()) == min(4 * m, k) == np.count_nonzero(v)
            assert v.min() >= 0 and v.max() <= 1
            ans.append(len(words))
        assert next(i for i, d in enumerate(ans) if d <= 2 * m) == (5 * m + 2) // 3
        rows.append(ans)
    return {"six": six, "ranks": rows}


def run(times, inputs):
    from . import _pairing

    tests = maps()
    observations = measurements(tests)
    integral = signed()
    return {
        "weights": WEIGHTS,
        "second": SECOND,
        "local": reductions(),
        "observations": observations,
        "cycles": cycles(tests),
        "integral": integral,
        "pairing": _pairing.run(
            observations["raw"], [g for _, g in orientations()], integral["six"]
        ),
    }
