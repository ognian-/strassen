"""Recover actual outputs of prior source panels, retaining setters."""

from functools import cache
from zlib import decompress

import numpy as np

from .common import past


def zeta(X):
    y = X.copy()
    for i in range(len(X).bit_length() - 1):
        m = y.reshape(-1, 2, 1 << i, *X.shape[1:])
        m[:, 1] += m[:, 0]
    return y


def ids(X):
    x = np.ascontiguousarray(X.reshape(len(X), -1))
    keys = x.view(f"V{x.shape[1] * x.itemsize}").ravel()
    return np.unique(keys, return_inverse=True)[1].reshape(-1)


@cache
def oldcube():
    a = past(24, "harmonics")
    mats = []
    for w, h in a["ranks"]:
        mat = np.frombuffer(decompress(bytes.fromhex(h)), dtype=np.uint8).reshape(-1, 4)
        inv = np.left_shift(np.int64(1), w - mat.astype(np.int64))
        mats.append(inv)
    rows = np.stack(mats, axis=1)
    signs = np.array([(-1) ** i.bit_count() for i in range(65536)])
    E = zeta((rows[:, :, :2] - rows[:, :, 2:]) * signs[:, None, None])
    U = rows[0, :, :2] - zeta(rows[:, :, :2] * signs[:, None, None])
    return a, E, U


def indices(axes):
    M = np.arange(1 << len(axes))
    return np.bitwise_or.reduce([((M >> i) & 1) << j for i, j in enumerate(axes)])


def historical(ix):
    a, E, U = oldcube()
    p = a["menus"][ix]
    index = np.stack([indices(p), indices(p[:-1] + p[-2:-1])], axis=1)
    err = E[index].transpose(0, 2, 1, 3)
    card = U[index].transpose(0, 2, 1, 3)
    x, y = [np.abs(err[np.arange(16384) | 1 << j]) for j in (12, 13)]
    tie = (x <= y).astype(np.int8) + 2 * (y <= x).astype(np.int8)
    assert (tie[:, :, 1] == 3).all()
    return {
        "error": err,
        "actual": card,
        "ties": tie,
        "left": (tie == 2).astype(np.int8),
    }


def ten():
    a, E, _ = oldcube()
    labels = (898, 1037, 1038, 19419, 1288, 1068, 1124, 7215, 1127, 1136)
    idx = indices([a["bases"].index(b) for b in labels])
    v = E[idx, 0, 0]
    assert v[953] == v[954] == -(2**30)
    assert v[955] == -(2**29)
    return v


def six(i):
    data = past26()
    X = np.array(
        [
            [
                [a, int(a == p), e, w[0].bit_count(), w[0]]
                for a, p, e, w in h["records"][i]
            ]
            for h in (data, data["other"])
        ],
        dtype=np.int64,
    )
    alias = np.array([m & 15 | (16 if m & 48 else 0) for m in range(64)])
    return np.stack([X, X[:, alias, :]], axis=2).transpose(1, 0, 2, 3)


@cache
def past26():
    return past(26, "harmonics")["digits"]


def live(keys):
    L = np.zeros(len(keys), dtype=np.int64)
    for i in range(len(keys).bit_length() - 1):
        block = keys.reshape(-1, 2, 1 << i)
        dst = L.reshape(-1, 2, 1 << i)
        dst[:, 0] |= (block[:, 0] != block[:, 1]).astype(np.int64) << i
    for i in range(len(keys).bit_length() - 1):
        dst = L.reshape(-1, 2, 1 << i)
        dst[:, 0] |= dst[:, 1]
    return L
