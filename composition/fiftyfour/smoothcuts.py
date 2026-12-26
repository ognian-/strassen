"""Backward prices at every cut of every canonical walk."""

from base64 import b64decode, b64encode

import numpy as np

from ..fiftythree._forests import expand
from ..fiftythree.forests import stats
from ._reassoc import census
from .common import old


def keys():
    return np.flatnonzero(expand(old("forests")["index"]).min(1))


def unpack(s):
    return (
        np.frombuffer(b64decode(s["floors"]), dtype=np.uint8)
        .reshape(-1, 2)
        .astype(np.int64)
    )


def describe(X, z):
    k, e, w, a, b, c, u, v, r, m, h, l, g, i, y, q = X[:, :16].T
    G = X[:, 16:]
    assert np.array_equal(a, expand(z["index"])[k].min(1))
    assert [stats(b), stats(c)] == z["floors"][:2]
    assert stats(a - b - c) == z["delta"]
    assert np.array_equal(G.sum(1), u - a)
    assert np.array_equal(G[:, :18].sum(1), m - a)
    assert (u == v + r).all() and (h + y >= b).all() and (l + q >= c).all()
    base = old("walks")[0]["policies"][0]
    assert e.sum() == base["work"][0] and stats(u - a) == base["regrets"]
    D = np.vstack([m - a, h - b, l - c, G[:, 18], y, q, u - m - G[:, 18]])
    special = []
    for j in sorted(
        {int(x) for x in [*G.argmax(0), *D.argmax(1), w.argmax(), (u - a).argmax()]}
    ):
        special.append(X[j].tolist())
    groups = []
    for t in np.unique(g):
        A = g == t
        groups.append([int(t), int(A.sum()), stats(i[A]), stats(G[A, 18])])
    data = {
        "count": len(k),
        "all": X[:, 1:12].sum(0).tolist(),
        "per_gate": groups,
        "by_step": G.sum(0).tolist(),
        "worst": G.max(0).tolist(),
        "positive": (G > 0).sum(0).tolist(),
        "lower_bounds": [stats(d) for d in D],
        "extrema": special,
        "floors": b64encode(X[:, 4:6].astype(np.uint8).tobytes()).decode("ascii"),
    }
    assert np.array_equal(unpack(data), X[:, 4:6])
    return data


def run(times, inputs):
    z = old("forests")
    return describe(census("smoothcuts", keys(), "", 64), z)
