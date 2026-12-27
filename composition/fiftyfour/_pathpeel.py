"""Positive suffix vectors. Equal vectors may be merged before prepending."""

from collections import Counter
from ctypes import CDLL, c_int
from functools import cache
from itertools import product

import numpy as np
from numpy.ctypeslib import ndpointer

from ._angular import elements, mask, rows, transpose
from ._pathfront import matrices
from ._prioritysets import build


def compiler():
    return build("pathpeel", flags=("-fPIC", "-shared"))


class Peel:
    def __init__(self, lib):
        h = CDLL(str(lib))
        t = ndpointer(dtype=np.int16, flags="C_CONTIGUOUS")
        u = ndpointer(dtype=np.uint32, flags="C_CONTIGUOUS")
        self.block = h.block
        self.block.argtypes = [c_int, t, t, u, u]
        self.block.restype = c_int

    def residual(self, X, Q, G):
        assert len(G) == 32 and X.shape == (len(Q), 32) and 32 * len(X) < 1 << 31
        assert np.min(X) >= 0 and X.sum(axis=1).max() < 32768
        assert all(g == 0 or g & (1 << i) for i, g in enumerate(G))
        assert all(G[j] & (1 << i) for i, g in enumerate(G) for j in elements(g))
        out = np.empty(len(Q), dtype=np.uint32)
        d = self.block(len(Q), X, Q, np.array(G, dtype=np.uint32), out)
        assert np.count_nonzero(out) == d
        return out


def layers():
    B, _ = matrices("square")
    X = np.ones((1, 32), dtype=np.int16)
    yield X
    for _ in range(32):
        assert X.sum(axis=1).max() <= 6334
        # The full product is at most the preceding row sum per entry.
        G = np.ascontiguousarray(
            (B.astype(np.int16) @ X.T).transpose((0, 2, 1)).reshape(-1, 32)
        )
        V = np.unique(G.astype("<i2", copy=False).view("V64"))
        M = V.view("<i2").reshape(-1, 32).astype(np.int16, copy=False)
        X = M if M[0].any() else M[1:]
        if not len(X):
            return
        yield X
    raise AssertionError("positive moves are acyclic")


@cache
def relation(o, r):
    return transpose(rows(o)[r - 1])


def short_words(o, n, binary):
    # The leading radius is positive. Subsequent zero letters can be removed
    # or inserted at their public positions. A leading zero fixes the first label.
    B, _ = matrices("square")
    for d in range(n):
        for suffix in product(range(1, 6), repeat=d):
            v = np.ones(32, dtype=np.int64)
            for s in reversed(suffix):
                v = B[s - 1] @ v
            if not v.any():
                continue
            for r in range(1, 6):
                Z = relation(o, r)
                D = Counter()
                for i, a in enumerate(Z):
                    if v[i] and a:
                        D[a] += int(v[i])
                if not D:
                    continue
                q = max(sum(w for a, w in D.items() if a >> j & 1) for j in range(32))
                yield (
                    (r, *suffix),
                    1 << (q - 1).bit_length() if binary else q,
                    tuple(sorted(D.items())),
                )


def reproduce(G, V, q):
    # Simple reverse greedy answer, using one bit of the palette per name.
    live = mask(i for i, w in enumerate(V) if w and G[i])
    stack = []
    while live:
        for i in elements(live):
            if sum(int(V[j]) for j in elements(G[i] & live)) <= q:
                stack.append(i)
                live ^= 1 << i
                break
        else:
            return live, None
    names = [0] * 32
    for i in reversed(stack):
        used = 0
        for j in elements(G[i]):
            used |= names[j]
        code = 0
        for _ in range(int(V[i])):
            v = (used + 1) & ~used
            code |= v
            used |= v
        assert code.bit_length() <= q and code.bit_count() == V[i]
        names[i] = code
    return 0, names
