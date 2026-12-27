"""Exact maximal minors via a binary lift and a certified Hadamard bound."""

from math import gcd, isqrt, lcm, prod

import numpy as np


def enc(a):
    return [
        int.from_bytes(b, "little")
        for b in np.packbits(a & 1, axis=1, bitorder="little")
    ]


def binary(a):
    piv = {}
    rows = []
    for i, x in enumerate(enc(a)):
        y = 1 << i
        while x:
            t = x.bit_length() - 1
            if t not in piv:
                piv[t] = x, y
                rows.append(i)
                break
            u, v = piv[t]
            x ^= u
            y ^= v
    return rows, piv


def exact(a, b):
    # Floating dot products of small integers. Even the sum of absolute
    # products fits, independent of BLAS summation order.
    assert int(np.max(abs(a))) * int(np.max(abs(b))) * a.shape[1] < 2**53
    return (a.astype(float) @ b.astype(float)).astype(np.int64)


def inverse(a, bits=20):
    n = len(a)
    k = (n + 7) // 8
    piv = binary(a)[1]
    assert len(piv) == n
    rows = []
    for i in range(n):
        x, y = piv[i]
        x ^= 1 << i
        while x:
            t = x.bit_length() - 1
            y ^= rows[t]
            x ^= 1 << t
        rows.append(y)
    u = np.frombuffer(b"".join(y.to_bytes(k, "little") for y in rows), np.uint8)
    b = np.unpackbits(u.reshape(n, k), axis=1, bitorder="little")[:, :n].astype(
        np.int64
    )
    power = 1
    while power < bits:
        power = min(bits, 2 * power)
        mask = (1 << power) - 1
        b = (2 * b - exact(b, exact(a, b) & mask)) & mask
    assert np.array_equal(exact(a, b) & mask, np.eye(n, dtype=int))
    return b


def size_bound(a):
    n = len(a)
    _, _, v = np.linalg.svd(a.astype(float), full_matrices=False)
    scale = 1 << 28
    Q = np.rint(scale * v.T).astype(np.int64)
    U, V = np.divmod(Q, 1 << 14)
    high, low, cross = exact(U.T, U), exact(V.T, V), exact(V.T, U)
    assert (int(np.max(abs(high))) << 28) + (int(np.max(abs(cross))) << 15) + int(
        np.max(abs(low))
    ) + scale**2 < 2**63
    gram = (
        (high << 28)
        + ((cross + cross.T) << 14)
        + low
        - scale**2 * np.eye(n, dtype=np.int64)
    )
    assert n * int(np.max(abs(gram))) < 2**63
    assert 2 * int(np.max(np.sum(abs(gram), axis=0))) < scale**2
    floor = (
        scale**4
        + scale**2 * int(gram.trace())
        - sum(x * x for x in gram.ravel().tolist())
    )
    assert floor > 0
    Y = exact(a, Q)
    norms = [sum(x * x for x in c) for c in Y.T.tolist()]
    return isqrt(prod(norms) // (floor * scale ** (2 * n - 4)))


def reconstruct(a, m):
    r, s = m, a
    p, q = 0, 1
    while 2 * s * s > m:
        k = r // s
        r, s = s, r - k * s
        p, q = q, p - k * q
    return abs(q) // gcd(q, s)


def lifted(a, queries, bound, bits=20):
    # Recover the primitive relation y A = d w for each queried row w.
    n = len(a)
    mask = (1 << bits) - 1
    inv = inverse(a, bits)
    A = a.astype(float)
    B = inv.astype(float)
    peak = int(np.max(abs(a)))
    assert n * mask * peak < 2**53
    r = queries.copy()
    chunks = []
    for step in range((2 * bound.bit_length() + bits + 120) // bits):
        assert n * mask * int(np.max(abs(r))) < 2**53
        b = (r @ B).astype(np.int64) & mask
        r = r - (b @ A).astype(np.int64)
        assert not np.any(r & mask)
        r >>= bits
        chunks.append(b)
    m = 1 << (bits * len(chunks))
    # Each coordinate is one integer, least significant chunk first.
    cutoff = isqrt(m // 2)
    for i, w in enumerate(queries):
        starts = np.stack([z[i] for z in chunks]).T.tolist()

        def unpack(word):
            t = 0
            for b in reversed(word):
                t = (t << bits) + b
            return t

        x = [unpack(t) for t in starts]
        d = 1
        for z in x:
            if min(z * d % m, -z * d % m) > cutoff:
                d = lcm(d, reconstruct(z, m))
        y = [(z * d + m // 2) % m - m // 2 for z in x]
        # Congruence is guaranteed by each lifting step. This strict
        # bound makes the congruence an equality over the integers.
        assert n * int(np.max(abs(a))) * max(map(abs, y)) + d * int(np.max(abs(w))) < m
        assert gcd(*y, d) == 1 and 0 < d <= bound
        yield d, y


def certificate(a, queries):
    h = size_bound(a)
    for i, (d, y) in enumerate(lifted(a, queries, h)):
        if h >= 2 * d:
            continue
        j = next((k for k, t in enumerate(y) if t and gcd(t, d) == 1), None)
        if j is not None:
            return {"det_abs": d, "added": i, "replaced": j, "other_abs": abs(y[j])}
    raise ValueError("No coprime minor pair certified")


def adjugate_residues(a, d):
    # Lift the adjugate up to its global sign.
    mod = 1 << 20
    b = inverse(a)
    err = exact(a, b) - np.eye(len(a), dtype=int)
    assert not np.any(err & (mod - 1))
    u = (b - ((exact(b, err >> 20) & (mod - 1)) << 20)) & ((1 << 40) - 1)
    # Multiply using two 20-bit pieces.
    low = d & (mod - 1)
    high = (d >> 20) & (mod - 1)
    v = (u & (mod - 1)) * low
    w = (u >> 20) * low + (u & (mod - 1)) * high
    return (v + ((w & (mod - 1)) << 20)) & ((1 << 40) - 1)


def candidates(a, queries, d):
    q = adjugate_residues(a, d)
    assert a.shape[0] * int(np.max(abs(queries))) * (1 << 40) < 2**62
    from scipy.sparse import csr_matrix

    r = (csr_matrix(queries) @ q) & ((1 << 40) - 1)
    return np.argwhere((r == 1) | (r == (1 << 40) - 1)).tolist()
