"""Frozen depth-eight extension to the entire feasible tree population."""

import json
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..fortyfour.compiler import c, order
from ._forests import CLUSTERS, FIXED, OPEN, axes, base, expand, synthesize
from .forests import stats


def source():
    def row(t, G):
        return [len(G), *(j for i in G for j in (i, *map(abs, t["ops"][i - 19][1:])))]

    t = base()
    data = [len(t["outputs"]), *map(abs, t["outputs"]), *row(t, FIXED)]
    for j, (A, G) in enumerate(zip(axes(), CLUSTERS, strict=True)):
        data.append(len(A))
        for i in range(len(A)):
            label = [0] * 5
            label[j] = i
            v = synthesize(tuple(label))
            c.replay(v, order(v))
            data.extend(row(v, G))
    return " ".join(map(str, data)) + "\n"


def describe(rows, cond, price):
    k = rows[:, 0]
    out = []
    for j, limit in [(1, 8), (9, 12)]:
        depth, c, a, b, flag, gate, prior, earlier = rows[:, j : j + 8].T
        ix = np.array([OPEN.index(i) for i in gate])
        base = cond[k, ix]
        assert np.all(c >= base)
        if j == 1:
            assert np.array_equal(flag, (cond[k, 0] < 255).astype(int))
            assert np.array_equal(gate, np.where(flag == 1, 19, 39))
        loss = c - price[k]
        wins = depth <= limit
        sample = []
        for d in np.unique(depth):
            h = np.flatnonzero(depth == d)
            p = h[loss[h].argmax()]
            sample.append(rows[p].tolist())
        out.append(
            {
                "depths": stats(depth),
                "seen": int(wins.sum()),
                "prior": [
                    int(prior.sum()),
                    int(earlier.sum()),
                    rows[prior == 0][:2].tolist(),
                ],
                "work": [int(a.sum()), int(b.sum())],
                "regrets": stats(loss),
                "on_time": int(loss[wins].sum()),
                "first": int((base - price[k]).sum()),
                "after": int((c - base).sum()),
                "opt": int((loss == 0).sum()),
                "samples": sample,
            }
        )
    return {"n": len(k), "policies": out}


def run(times, inputs):
    hist = set(json.loads((inputs / "focus.json").read_text())["ids"])
    costs = expand(json.loads((inputs / "forests.json").read_text())["index"])
    price = costs.min(1)
    K = np.flatnonzero(price)
    with TemporaryDirectory() as d:
        path = Path(d) / "walks"
        check_call(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                str(Path(__file__).with_name("walks.cpp")),
                "-o",
                str(path),
            ]
        )
        text = check_output(
            [str(path)], input=source() + "\n".join(map(str, K)) + "\n", text=True
        )
    U = np.fromstring(text, sep=" ", dtype=np.int64).reshape(-1, 17)
    assert np.array_equal(K, U[:, 0])
    H = np.array([i in hist for i in K])
    return [describe(X, costs, price) for X in [U, U[H], U[~H]]]
