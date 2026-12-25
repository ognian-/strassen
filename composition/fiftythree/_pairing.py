"""Equality in the 2-by-2 edit price. Labels, grouped ranks and product lists."""

from collections import Counter
from itertools import pairwise, product
from math import factorial, prod

import numpy as np

from .rigidboxes import evaluation, rank, target


def labels(v):
    """Integer masks for the six products of one pair with missing corner v."""
    return [
        1 << (v ^ 2),
        1 << (v ^ 1),
        (1 << (v ^ 2)) + (1 << (v ^ 3)),
        (1 << (v ^ 1)) + (1 << (v ^ 3)),
        15 ^ (1 << v),
        15,
    ]


def signatures(raw, perms):
    def score(s, perm):
        key = sum(((s >> i) & 1) << j for i, j in enumerate(perm))
        return [v[key - 1] for v in raw]

    sig = [[a for perm in perms for a in score(s, perm)] for s in range(1, 16)]
    distinct = {}
    for j, w in enumerate(sig, 1):
        distinct.setdefault(tuple(w), []).append(j)
    assert [v for v in distinct.values() if len(v) > 1] == [[6, 9, 15]]
    for indices in distinct.values():
        span = {0}
        for s in indices:
            span |= {a ^ s for a in span}
        assert all(indices == [a] for a in span if a.bit_count() == 1)

    for v in range(4):
        for perm in perms:
            cost = np.sum([score(s, perm) for s in labels(v)[2:]], axis=0)
            assert cost.tolist() == [T[15] + T[16 + perm[v ^ 3]] for T in raw]
        for mask in (6, 9, 15):
            active = sum((mask & s).bit_count() % 2 for s in labels(v))
            diag = np.array([[(mask >> i) & 1 for i in range(4)]])
            full = diag.reshape(2, 2)
            drop = full.copy()
            drop[v // 2, v % 2] = 0
            assert active == rank(full) + rank(drop)
    return sig


def gl(n):
    return prod((1 << n) - (1 << i) for i in range(n))


def lines(n):
    return gl(n) // factorial(n)


def counts(d):
    """All and completely separated lists per matched grouping."""
    L = Counter(s for i, r in enumerate(d) for s in labels(i) for _ in range(r))
    return prod(map(lines, L.values())), prod(map(lines, d)), prod(map(gl, d))


def components(cap, perms):
    """Logarithm of the generating series via its Euler derivative."""
    rows = {}
    for n in range(1, cap + 1):
        for d in product(range(n + 1), repeat=4):
            if sum(d) != n:
                continue
            u, p, g = counts(d)
            r = n * u
            for a in product(*(range(v + 1) for v in d)):
                if not any(a) or a == d:
                    continue
                b = tuple(j - i for i, j in zip(a, d, strict=True))
                _, _, ga, ca = rows[a]
                ub, _, gb, _ = rows[b]
                choices, rem = divmod(g, ga * gb)
                assert not rem
                r -= sum(a) * ca * ub * choices
            c, rem = divmod(r, n)
            assert not rem and (c == p == 1 if n == 1 else 0 < c <= u - p)
            rows[d] = (u, p, g, c)
    return [
        [list(d), gl(sum(d)), *row]
        for d, row in rows.items()
        if d == max(tuple(d[i] for i in g) for g in perms)
    ]


def paired(corners, six):
    """Use the first h blocks for edits and the last h for the intact blocks."""
    h = len(corners)
    m = 2 * h
    F = []
    I = np.eye(2 * m, dtype=int)
    for j, v in enumerate(corners):
        rows = [i ^ (v // 2) for i in range(2)]
        cols = [i ^ 1 ^ (v % 2) for i in range(2)]
        ins = I[[c * m + j + r * h for c in cols for r in range(2)]]
        outs = I[[i * m + j + r * h for i in rows for r in range(2)]]
        for s, b, w in six:
            F.append((np.array(s)[[k ^ v ^ 1 for k in range(4)]], b @ ins, w @ outs))
    T = target(m)
    for j, v in enumerate(corners):
        T[v, (v % 2) * m + j, (v // 2) * m + j] = 0
    assert np.array_equal(evaluation(F), T)
    return F


def pack(x):
    return sum(int(z % 2) << i for i, z in enumerate(x))


def pieces(group):
    """All unordered binary bases in dimensions one and two."""
    if len(group) == 1:
        return [group]
    assert len(group) == 2
    (b, w), (c, z) = group
    return [group, [(b ^ c, w), (c, w ^ z)], [(b, w ^ z), (b ^ c, z)]]


def graph(F, m, record=False):
    """Components under block contraction, over F2."""
    mask = (1 << m) - 1
    edges = []
    parts = [1 << i for i in range(len(F))]
    for i, (_, a, b) in enumerate(F):
        for j, (_, c, d) in enumerate(F[:i]):
            if not any(
                ((x >> r) & (y >> s) & mask).bit_count() % 2
                for x, y in [(a, d), (c, b)]
                for r in (0, m)
                for s in (0, m)
            ):
                continue
            if record:
                edges.append((i, j))
            if parts[i] != parts[j]:
                union = parts[i] | parts[j]
                parts = [union if u & union else u for u in parts]
    return (len(set(parts)), edges)


def assembled(F, m):
    rows = [0] * 15
    for s, b, w in F:
        rows[s - 1] ^= sum(b << (2 * m * j) for j in range(2 * m) if (w >> j) & 1)
    return tuple(rows)


def enumerate_two(corners, six):
    terms = paired(corners, six)
    groups = {}
    base = [tuple(map(pack, t)) for t in terms]
    for s, b, w in base:
        groups.setdefault(s, []).append((b, w))
    a = assembled(base, 4)
    seen = set()
    stats = Counter()
    for choice in product(*(pieces(g) for g in groups.values())):
        F = tuple(
            sorted((s, b, w) for s, G in zip(groups, choice, strict=True) for b, w in G)
        )
        assert F not in seen and assembled(F, 4) == a
        seen.add(F)
        n, _ = graph(F, 4)
        assert n in (1, 2)
        stats[n] += 1
    assert counts([corners.count(v) for v in range(4)])[:2] == (len(seen), stats[2])
    return [list(corners), len(seen), stats[2], stats[1]]


def example(six):
    base = paired((1, 1), six)
    F = [[a.copy() for a in t] for t in base]
    assert np.array_equal(F[0][0], F[6][0])
    F[0][1] += F[6][1]
    F[6][2] -= F[0][2]
    assert np.array_equal(evaluation(F), evaluation(base))
    words = [tuple(map(pack, t)) for t in F]
    n, edges = graph(words, 4, True)
    assert n == 1
    return {"terms": [[x.tolist() for x in t] for t in F], "edges": edges}


def recover(corners, terms):
    """Extract the change of intact block basis from any optimal binary list.

    The first h blocks are edited, the last h untouched. The two outputs
    are the change on outputs and its inverse. Each is h by h.
    """
    h = len(corners)
    if not h or len(terms) != 6 * h or any(v not in range(4) for v in corners):
        raise ValueError("use one missing corner and six terms per pair")
    T = target(2 * h)
    for j, v in enumerate(corners):
        T[v, (v % 2) * 2 * h + j, (v // 2) * 2 * h + j] = 0
    if not np.array_equal(evaluation(terms) % 2, T):
        raise ValueError("wrong binary product array")
    H = np.zeros((4, h, h), dtype=int)
    U = np.zeros((h, h), dtype=int)
    V = U.copy()
    cols = np.arange(h) + 2 * h * (1 - np.asarray(corners) % 2)
    rows = np.arange(h) + 2 * h * (1 - np.asarray(corners) // 2)
    intact = np.arange(h, 2 * h)
    for s, b, w in terms:
        n = pack(s)
        if n.bit_count() != 3:
            continue
        i = (15 ^ n).bit_length() - 1
        H[i] ^= np.outer(w[intact] % 2, b[intact] % 2)
        U ^= np.outer(w[rows] % 2, b[intact] % 2)
        V ^= np.outer(w[intact] % 2, b[cols] % 2)
    X, Y = np.zeros_like(U), np.zeros_like(U)
    for j, v in enumerate(corners):
        Z = H[v] ^ H[v ^ 3]
        X[j, :] = U[j, :] @ Z % 2
        Y[:, j] = Z @ V[:, j] % 2
    assert np.array_equal(X @ Y % 2, np.eye(h, dtype=int))
    assert np.array_equal(X, U) and np.array_equal(Y, V)
    return X, Y


def change_basis(terms, L, R):
    h = len(L)
    W = np.eye(2 * h, dtype=int)
    B = W.copy()
    W[h:, h:], B[h:, h:] = L, R.T
    axes = np.kron(np.eye(2, dtype=int), W), np.kron(np.eye(2, dtype=int), B)
    return [(s % 2, axes[1] @ b % 2, axes[0] @ w % 2) for s, b, w in terms]


def integral_basis(A):
    """Integer lift and inverse of an invertible binary matrix, by row operations."""
    M = np.array(A, dtype=int) % 2
    n = len(M)
    if M.shape != (n, n):
        raise ValueError("the basis must be square")
    U = np.eye(n, dtype=object)
    V = U.copy()
    for i in range(n):
        active = np.flatnonzero(M[i:, i])
        if not len(active):
            raise ValueError("dependent binary columns")
        j = i + active[0]
        if i != j:
            M[[i, j]] = M[[j, i]]
            V[[i, j]] = V[[j, i]]
            U[:, [i, j]] = U[:, [j, i]]
        rows = np.flatnonzero(M[:, i])
        rows = rows[rows != i]
        M[rows] ^= M[i]
        V[rows] += V[i]
        U[:, i] -= U[:, rows].sum(axis=1)
    assert np.array_equal(U % 2, np.asarray(A) % 2)
    assert np.array_equal(V @ U, np.eye(n, dtype=int))
    assert max(np.sum(abs(W), axis=1).max() for W in (U, V)) <= 1 << n
    return U, V


def coefficients(A, B):
    """Coordinates of B in the independent binary columns of A."""
    n = A.shape[1]
    G = np.column_stack([A, B]).astype(int) % 2
    for i in range(n):
        j = i + np.flatnonzero(G[i:, i])[0]
        if i != j:
            G[[i, j]] = G[[j, i]]
        rows = np.flatnonzero(G[:, i])
        G[rows[rows != i]] ^= G[i]
    assert not G[n:].any()
    return G[:n, n:]


def lift(corners, terms, six=None):
    """Lift any optimal binary list at unrounded equality with no zero blocks.

    Each term is (short, input, output). Supply the edited blocks first,
    in corner order, then the intact ones. Restore any removed zero blocks
    by zero padding. Arbitrary-precision integers are used throughout the lift.
    """
    if six is None:
        from .rigidboxes import orbit

        six = orbit()[1]
    h = len(corners)
    F = [tuple(np.asarray(v, dtype=int) % 2 for v in term) for term in terms]
    X, Y = recover(corners, F)
    aligned = change_basis(F, X, Y)
    G = paired(corners, six)
    groups = {}
    for s, b, w in G:
        sign = s[np.flatnonzero(s)[0]]
        groups.setdefault(pack(s), []).append((s * sign, b * sign, w))
    H = [None] * len(F)
    for code, group in groups.items():
        s = group[0][0]
        assert all(np.array_equal(s, z) for z, _, _ in group)
        positions = [i for i, t in enumerate(F) if pack(t[0]) == code]
        W = np.column_stack([w for _, _, w in group])
        B = np.vstack([b for _, b, _ in group])
        C = coefficients(W, np.column_stack([aligned[i][2] for i in positions]))
        L, R = integral_basis(C)
        outputs = W @ L
        inputs = R @ B
        for i, b, w in zip(positions, inputs, outputs.T, strict=True):
            H[i] = (s, b, w)
    U, V = integral_basis(X)
    K = np.eye(2 * h, dtype=object)
    K[h:, h:] = V
    J = np.eye(2 * h, dtype=object)
    J[h:, h:] = U.T
    result = []
    for s, b, w in H:
        signed = (
            s,
            (J @ b.reshape(2, -1).T).T.ravel(),
            (K @ w.reshape(2, -1).T).T.ravel(),
        )
        result.append(signed)
    for f, t in zip(result, F, strict=True):
        assert all(np.array_equal(x % 2, y) for x, y in zip(f, t, strict=True))
    assert np.array_equal(
        sum(s[:, None, None] * np.outer(b, w) for s, b, w in result), evaluation(G)
    )
    return result


def regroupings(six):
    """All assignments through four pairs, each with a seeded choice of basis."""
    counts = []
    rng = np.random.default_rng(50153)
    for h in range(1, 5):
        histogram = Counter()
        height = Counter()
        for corners in product(range(4), repeat=h):
            F = paired(corners, six)
            L = np.eye(h, dtype=int)
            R = L.copy()
            if h > 1:
                for _ in range(5 * h + 1):
                    i, j = rng.choice(h, size=2, replace=False)
                    L[i] ^= L[j]
                    R[:, j] ^= R[:, i]
            G = change_basis(F, L, R)
            groups = {}
            for z, (s, _, _) in enumerate(G):
                groups.setdefault(pack(s), []).append(z)
            for slots in groups.values():
                for j, k in pairwise(slots):
                    G[j][1][:] ^= G[k][1]
                    G[k][2][:] ^= G[j][2]
            X, Y = recover(corners, G)
            signed = lift(corners, G, six)
            peak = int(max(max(abs(w)) for f in signed for w in f))
            assert peak <= (h * 2**h) ** 2
            height[peak] += 1
            assert np.array_equal(X, R) and np.array_equal(Y, L)
            T = change_basis(G, X, Y)
            words = [tuple(map(pack, t)) for t in T]
            assert assembled(words, 2 * h) == assembled(
                [tuple(map(pack, t)) for t in F], 2 * h
            )
            histogram[graph(words, 2 * h)[0]] += 1
        counts.append([h, 4**h, sorted(histogram.items()), sorted(height.items())])
    return counts


def run(raw, perms, six):
    return {
        "signatures": signatures(raw, perms),
        "labels": [labels(v) for v in range(4)],
        "small": [enumerate_two((0, v), six) for v in range(4)],
        "connected": example(six),
        "counts": components(8, perms),
        "inverse": regroupings(six),
    }
