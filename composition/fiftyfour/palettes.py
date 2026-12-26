"""Which exact sign palettes survive a fixed binary list? Count and build them."""

from collections import Counter
from itertools import product

import numpy as np

from ..fiftythree._pairing import integral_basis
from ._paired import act, canonical, check, coordinate_matrices, groups, sampled
from .splittings import gl_lifts, signed


def need(s):
    return int(bool(s & 3 and s & 12)) + 2 * int(bool(s & 5 and s & 10))


def linked(h, edges):
    parts = [{j} for j in range(h)]
    for edge in edges:
        p = set().union(*(parts[i] for i in edge))
        for i in p:
            parts[i] = p
    return sorted({tuple(sorted(x)) for x in parts})


def label_data(c, F):
    X, _, H = coordinate_matrices(c, F)
    G = canonical(c)
    rows = groups(G)
    # Rows of T_s live on the occurrences of s, in the order of the edited pairs.
    trace = {}
    for s, k in rows.items():
        z = H[15][1][:, [j // 6 for j in k]] @ H[s][0] % 2
        trace[s] = [list(map(int, np.flatnonzero(col))) for col in z.T]
    components = [
        linked(len(c), [z for s in rows if need(s) & a for z in trace[s]])
        for a in (1, 2)
    ]
    return X, H, rows, trace, components


def colors(h, parts):
    for bits in product(range(2), repeat=sum(map(len, parts))):
        x = [0] * h
        j = 0
        for b, blocks in enumerate(parts):
            for block in blocks:
                for i in block:
                    x[i] += bits[j] << b
                j += 1
        yield x


def palette(c, data, x):
    tag = {}
    for s, cols in data[3].items():
        tag[s] = []
        for edge in cols:
            r = {x[i] & need(s) for i in edge}
            if len(r) != 1:
                return None
            tag[s].append(r.pop())
    z = [0] * len(c)
    for v in set(c):
        for j, t in zip(
            [j for j, u in enumerate(c) if u == v], tag[15 - (1 << v)], strict=True
        ):
            z[j] = t
    assert Counter(z) == Counter(x)
    return z, tag


def lift(M):
    return [A.astype(int) for A in integral_basis(M)]


def realize(c, F, data, z, tag):
    """Use a binary triple basis on each corner, then ordinary basis lifts per sign."""
    X, H, rows, _, _ = data
    X, Y = lift(X)
    Z = np.zeros_like(X)
    V = Z.copy()
    for v in set(c):
        ix = np.flatnonzero(np.array(c) == v)
        I = np.ix_(ix, ix)
        Z[I], V[I] = lift(H[15 - (1 << v)][0])
    E = signed(c, [(-1) ** (t & 1) for t in z], [(-1) ** (t >> 1) for t in z])
    W = act(E, X @ Z, V @ Y, Z, V)
    out = [None] * len(F)
    dest = groups(F)
    for s, k in rows.items():
        ix = [j // 6 for j in k]
        A = V[np.ix_(ix, ix)] @ H[s][0] % 2
        for t in set(tag[s]):
            I = [i for i, j in enumerate(ix) if z[j] & need(s) == t]
            J = [i for i, j in enumerate(tag[s]) if j == t]
            assert len(I) == len(J)
            U, T = lift(A[np.ix_(I, J)])
            S = W[k[I[0]]][0]
            assert all(np.array_equal(W[k[i]][0], S) for i in I)
            B = np.vstack([W[k[i]][1] for i in I])
            R = np.column_stack([W[k[i]][2] for i in I])
            for j, u in enumerate(J):
                out[dest[s][u]] = (S.copy(), T[j] @ B, R @ U[:, j])
    check(c, out, F)
    return out


def count(c, palettes, a):
    if a == 1:
        return 1, 1
    group = term = 0
    for z, tag in palettes:
        e = sum(n * n for n in Counter(c).values()) - sum(
            n * n for n in Counter(zip(c, z, strict=True)).values()
        )
        group += 2 ** ((a - 2) * e)
        lines = 2 ** ((a - 1) * e)
        for t in tag.values():
            for n in Counter(t).values():
                lines *= gl_lifts(n, a)
        term += lines
    return gl_lifts(len(c), a) * group, gl_lifts(len(c), a) * term


def run(times, inputs):
    hist = Counter()
    witness = {}
    for c, F, X, Y in sampled():
        data = label_data(c, F)
        assert np.array_equal(data[0], X)
        parts = data[-1]
        A = [palette(c, data, x) for x in colors(len(c), parts)]
        assert all(A) and len(A) == 2 ** sum(map(len, parts))
        assert sum(
            palette(c, data, x) is not None for x in product(range(4), repeat=len(c))
        ) == len(A)
        key = (len(c), len(parts[0]), len(parts[1]))
        hist[key] += 1
        if key in witness:
            continue
        # Construct all palettes on one list of each observed component size.
        for z, tag in A:
            realize(c, F, data, z, tag)
        witness[key] = [
            "".join(map(str, c)),
            len(A),
            *[list(count(c, A, a)) for a in range(2, 6)],
        ]
    return {"classes": [[*k, hist[k], *witness[k]] for k in sorted(hist)]}
