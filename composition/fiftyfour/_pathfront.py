"""Path multiplicities before an arbitrary sequence of positive radius steps."""

from ctypes import CDLL, c_int

import numpy as np
from numpy.ctypeslib import ndpointer

from ._compass import board
from ._prioritysets import build


def matrices(kind):
    b = board(kind)
    r = np.asarray([[b.radius(i, j) for j in range(1, 33)] for i in range(1, 33)])
    assert np.array_equal(r, r.T)
    all_ = np.asarray([r == j for j in range(int(r.max()) + 1)], dtype=np.int64)
    assert np.array_equal(all_[0], np.eye(32))
    return np.triu(all_[1:]), all_


def compute(kind, so):
    keep = CDLL(str(so)).frontier
    keep.argtypes = [
        c_int,
        ndpointer(dtype=np.int64, flags="C_CONTIGUOUS"),
        ndpointer(dtype=np.int32, flags="C_CONTIGUOUS"),
    ]
    keep.restype = c_int
    matrices_, _ = matrices(kind)
    F = np.ones((1, 32), dtype=np.int64)
    labels = [()]
    yield F, labels
    for _ in range(32):
        n = len(F)
        G = np.ascontiguousarray(
            (matrices_ @ F.T).transpose((0, 2, 1)).reshape((-1, 32))
        )
        indices = np.empty(len(G), dtype=np.int32)
        m = keep(len(G), G, indices)
        if not m:
            assert not G.any()
            return
        I = indices[:m]
        F = G[I]
        labels = [(int(i) // n + 1, *labels[int(i) % n]) for i in I]
        yield F, labels
    raise AssertionError("positive edges are acyclic")


def compiler():
    return build("pathfront", flags=("-fPIC", "-shared"))
