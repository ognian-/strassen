"""Pay every reached question. A finite lower bound for arbitrarily deep menus."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from . import movement_leaf as leaf
from .movement_leaf import axes, prior, subsets, unrank


def data(X):
    readings = prior.read("stopwork")["readings"]
    tuples = np.array([unrank(int(i)) for i in X[:, 0, 0]])
    bits = []
    labels = []
    for j, (axis, s) in enumerate(readings[1:], 1):
        yes = np.array([tuple(s) in subsets(u) for u in axes()[axis]])[tuples[:, axis]]
        if 0 < yes.sum() < len(yes):
            labels.append(j)
            bits.append(yes)
    W = X[:, :, 1:3].sum(2)
    assert (X[:, :, 5:] - X[:, 0:1, 5:]).min() == 0 and W.min() >= 0 and W.max() < 10000
    E = (X[:, :, 5:] != X[:, 0:1, 5:]).any(2)
    W = np.where(E, 1000000, W)
    return (
        labels,
        np.array(bits, dtype=float),
        np.array(W - W.min(1, keepdims=True), dtype=float),
    )


def side(a, B, W, labels):
    m = a.sum()
    WW = a[:, None] * W
    t = WW.sum(0)
    S = B @ WW
    N = B @ a
    L = S.min(1)
    R = (t - S).min(1)
    # All products by indicators. Integer sums below 2^33.
    valid = (N > 0) & (N < m)
    J = np.where(valid, np.minimum(L, N) + np.minimum(R, m - N), np.inf)
    k = int(J.argmin())
    assert valid[k]
    return [
        int(m),
        int(t.min()),
        int(m + J.min()),
        labels[k],
        int(N[k]),
        int(L[k]),
        int(R[k]),
    ]


def solve(X):
    labels, B, W = data(X)
    assert len(labels) == 46 and W.max() * len(W) < 2**33
    charges = leaf.prior.read("movement_leaf", 61)
    n = len(X)
    fixed, j = charges["fixed"][1]
    work = W.sum(0).astype(np.int64).tolist()
    assert fixed - charges["oracle_lower"] == work[j] == min(work)
    trials = []
    for x, y in zip(labels, B, strict=True):
        children = [side(a, B, W, labels) for a in (1 - y, y)]
        bound = n + sum(min(v[1:3]) for v in children)
        trials.append([bound, x, children])
    best = min(trials)
    margin = best[0] + 48 - min(work)
    assert margin > 0
    return {"lower": trials, "fixed": work, "best": best, "margin": margin}


def run():
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / "leaf"
        leaf.compile_source(exe)
        _, menu, pick = leaf.prepare(leaf.prior.read("movement_guard", 61))
        return solve(leaf.prior.measure(exe, pick, menu))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
