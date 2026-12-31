"""Per-necklace coverage when the integral generator may be chosen after one loss."""

import argparse
import json
from itertools import combinations
from pathlib import Path

import numpy as np

from ..fiftyseven import _records as old
from ..fiftyseven.supply import UNITS
from ..fiftysix._oriented import board
from ..fortyseven.common import past

D = 21
BUDGET = 758


def setup():
    _, W, _, _, pairs = board(7)
    v = past(56, "radiallag")["14"]["mixed"]["2/8"]["witness"]
    return W[pairs[:, 0]], np.array(v)


def base(A, v):
    p, U, C = old.inequalities(A)
    r = (A @ v + 10) % 21 - 10
    low = -BUDGET + (r + BUDGET) % 21
    high = BUDGET - (BUDGET - r) % 21
    return p, U, C, r, low, high


def worst(x, r):
    return np.maximum(abs(x), abs(r) + (r != 0))


def terminal(a, b, r, c):
    assert max(map(int, abs(c))) * BUDGET * len(a) < 2**60
    return int(
        np.minimum.reduce(
            [
                old.S * worst(x, r) + c * x
                for x in (
                    a,
                    b,
                    np.clip(r, a, b),
                    np.clip(r - D, a, b),
                    np.clip(r + D, a, b),
                )
            ]
        ).sum()
    )


def generate(A, v):
    J, _U, C, r, low, high = base(A, v)
    n = len(r)
    h = old.prepare(r % D, D, C)
    index = np.arange(n, dtype=np.int32)
    I = np.eye(n, dtype=np.int32)
    for sign in (-1, 1):
        m = sign * (abs(r + sign * D) - worst(r, r))
        L = np.hstack((-I * m, I * D))
        i, j = np.nonzero(L)
        z = np.r_[0, np.cumsum(np.bincount(i))]
        rhs = D * worst(r, r) - m * r
        h.addRows(n, rhs, np.full(n, old.hi.kHighsInf), len(i), z, j, L[i, j])
    count = 0

    def branch(a, b):
        nonlocal count
        count += 1
        assert count <= 3000
        if terminal(a, b, r, np.zeros_like(r)) > BUDGET * old.S:
            return []
        h.changeColsBounds(n, index, a, b)
        h.run()
        status = h.getModelStatus()
        if status == old.hi.HighsModelStatus.kInfeasible:
            _, ok, ray = h.getDualRay()
            assert ok
            dual = ray[: len(C)]
            y = None
        else:
            assert status == old.hi.HighsModelStatus.kOptimal
            sol = h.getSolution()
            dual = np.array(sol.row_dual[: len(C)])
            y = np.array(sol.col_value[:n])
        for scale in (1, -1) if y is not None else (759, -759, 3036, -3036):
            w = np.rint(dual * (old.S * scale)).astype(np.int64)
            if terminal(a, b, r, w @ C) > BUDGET * old.S:
                return " ".join(map(str, w.tolist()))
        assert y is not None
        q = (y - a) / D
        residual = abs(q - np.rint(q))
        i = int(np.argmax(residual))
        if residual[i] < 1e-6:
            i = next((k for k in J if a[k] != b[k]), None)
            if i is None:
                return None
        z = int(a[i] + min(int(np.floor(q[i])), (b[i] - a[i]) // D - 1) * D)
        z = max(z, int(a[i]))
        t, u = b.copy(), a.copy()
        t[i], u[i] = z, z + D
        return [i, z, branch(a, t), branch(u, b)]

    return branch(low, high)


def verify(A, v, tree):
    J, U, C, r, low, high = base(A, v)
    survivors = []
    nodes = 0

    def check(a, b, t):
        nonlocal nodes
        nodes += 1
        if t is None:
            assert np.array_equal(a[J], b[J])
            z = U @ a[J]
            y = A @ z
            assert np.all(y >= a) and np.all(y <= b) and not np.any((z - v) % D)
            assert int(worst(y, r).sum()) <= BUDGET
            survivors.append(z.tolist())
        elif isinstance(t, list) and t:
            i, z, l, h = t
            assert 0 <= i < len(a) and a[i] <= z < b[i] and (z - a[i]) % D == 0
            x, u = b.copy(), a.copy()
            x[i], u[i] = z, z + D
            check(a, x, l)
            check(u, b, h)
        else:
            if t:
                w = list(map(int, t.split()))
                assert len(w) == len(C)
                assert max(map(abs, w)) * int(abs(C).max()) * len(w) < 2**61
                c = np.array(w, dtype=np.int64) @ C
            else:
                assert t == []
                c = np.zeros_like(r)
            assert terminal(a, b, r, c) > BUDGET * old.S

    check(low, high, tree)
    return survivors, nodes


def run():
    A, v = setup()
    R = abs((A @ v[:, None] * UNITS + 10) % D - 10)
    mixed = [
        int(abs(R[:, i] - R[:, j]).sum()) for i, j in combinations(range(len(UNITS)), 2)
    ]
    assert 665 + min(mixed) / 2 > BUDGET
    data = {}
    for k in UNITS:
        tree = generate(A, k * v)
        S, t = verify(A, k * v, tree)
        costs = []
        pairs = []
        for i, z in enumerate(S):
            y = abs(A @ z)
            costs.append([int(y.sum()), int(y.sum() + np.count_nonzero(y))])
            for j, u in enumerate(S[:i]):
                x = abs(A @ u)
                pairs.append([i, j, int(np.maximum(y, x).sum())])
        data[k] = {
            "tree": tree,
            "visits": t,
            "feasible": S,
            "costs": costs,
            "pairs": pairs,
        }
    return {"mixed": mixed, "classes": data}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
