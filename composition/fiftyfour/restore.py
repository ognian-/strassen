"""Exact syndrome and surviving-input prices on all triples."""

import json
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from subprocess import check_output
from subprocess import run as compile_cpp
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np
from scipy.optimize import linprog


def lower(H):
    """Integer certificate for 95 times the syndrome weight."""
    Q = 10**6
    count = 0
    for s in product((-1, 1), repeat=7):
        a = np.array([1, *s])
        mat = np.column_stack([H.T, -a])
        r = linprog(
            [0] * 45 + [-1],
            A_eq=mat,
            b_eq=np.zeros(8),
            bounds=[(-1, 1)] * 45 + [(0, None)],
            method="highs",
        )
        assert r.success
        # Round the dense part, then solve on the systematic slots.
        y = np.rint(r.x[:45] * (95 * Q / r.x[45])).astype(np.int64)
        y[:8] = 95 * Q * a - H[8:].T @ y[8:]
        assert np.max(abs(y)) <= Q and np.array_equal(H.T @ y, 95 * Q * a)
        count += 2
    return count


def report(H, res):
    rows = Counter()
    pairs = Counter()
    upper = Counter()
    widths = Counter()
    example = {}
    W = []
    count = 0
    best = []
    wanted = iter(
        (i, j, k, r) for i, j, k in combinations(range(45), 3) for r in range(3)
    )
    for line in res.splitlines():
        i, j, k, r, *data = map(int, line.split())
        assert (i, j, k, r) == next(wanted) and data and not len(data) % 11
        opts = np.array(data).reshape(-1, 11)
        cols = opts[:, 3:]
        V = H @ cols.T
        assert np.array_equal(
            V[[i, j, k]], np.repeat(np.eye(3, dtype=int)[:, r, None], len(opts), axis=1)
        )
        assert np.array_equal(abs(cols).sum(axis=1), opts[:, 0])
        assert np.array_equal(abs(V).sum(axis=0) - 1, opts[:, 2])
        assert (np.diff(opts[:, 0]) > 0).all() and (np.diff(opts[:, 2]) < 0).all()
        assert (opts[:, 2] + 1 >= 95 * opts[:, 0]).all()
        a, b = opts[[0, -1]]
        rows[int(a[0])] += 1
        pairs[int(b[0] - a[0])] += 1
        widths[len(opts)] += 1
        upper["norm"] = max(upper["norm"], int(a[0]))
        upper["raw_at_norm"] = max(upper["raw_at_norm"], int(a[2]))
        upper["raw"] = max(upper["raw"], int(b[2]))
        upper["gap"] = max(upper["gap"], int(a[2] - b[2]))
        count += 1
        ans = [i, j, k, r, opts.tolist()]
        for key, value in [
            ("norm", a[0]),
            ("raw", b[2]),
            ("gap", a[2] - b[2]),
            ("width", len(opts)),
        ]:
            if key not in example or value > example[key][0]:
                example[key] = [int(value), ans]
        if len(opts) > 1 and not best:
            best = ans
        W.append((int(a[0]), int(b[2])))
    assert next(wanted, None) is None and count == 42570
    return {
        "rows": count,
        "worst": upper,
        "syndrome": rows,
        "frontiers": widths,
        "extra": pairs,
        "changed": count - widths[1],
        "first": best,
        "records": example,
        "totals": list(map(sum, zip(*W))),
    }


def run(times, inputs):
    H = np.array(json.loads((inputs / "spares.json").read_text())["hybrid"]["columns"])
    assert (
        H.shape == (45, 8) and np.max(abs(H)) == 26 and np.array_equal(H[:8], np.eye(8))
    )
    t = perf_counter()
    bound = lower(H)
    times["dual"] = perf_counter() - t
    with TemporaryDirectory() as root:
        exe = Path(root) / "restore"
        compile_cpp(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                Path(__file__).with_suffix(".cpp"),
                "-o",
                exe,
            ],
            check=True,
        )
        t = perf_counter()
        result = check_output([exe], input=" ".join(map(str, H.ravel())), text=True)
        times["triples"] = perf_counter() - t
    return {"dual": bound, **report(H, result)}
