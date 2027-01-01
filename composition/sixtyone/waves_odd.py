"""Odd distances after erasing all context except nine-coordinate changes."""

import argparse
import json
from itertools import combinations
from pathlib import Path

import numpy as np

from composition.sixty.instruments_return import CLASSES, probes, received, twoway


def obligations():
    T = probes()
    base = twoway(T)["even"]["questions"]
    out = [received(base, x) for x in CLASSES]
    cols = [m for m, x in T.items() if x in base] + [
        m for m, x in T.items() if x not in base
    ]
    E = [
        (i, j)
        for i, j in combinations(range(35), 2)
        if (out[i] ^ out[j]).bit_count() == 2
    ]
    P = {(i, j): k for k, (i, j) in enumerate(E)}
    values = np.array(
        [[((m >> i) ^ (m >> j)) & 1 for m in cols] for i, j in E], np.int64
    )
    tri = [
        [P[i, j], P[i, k], P[j, k]]
        for i, j, k in combinations(range(35), 3)
        if (i, j) in P and (i, k) in P and (j, k) in P
    ]
    A = values[tri].sum(1)
    assert not np.any(A % 2)
    F = np.vstack((values, A // 2))
    b = np.r_[np.ones(len(E), np.int64), np.full(len(tri), 2, np.int64)]
    assert F.shape == (616, 176)
    assert np.array_equal(F[:, :9].sum(1), np.r_[np.full(202, 2), np.full(414, 3)])
    return F, b


def program(mode):
    F, b = obligations()
    T = probes()
    base = twoway(T)["even"]["questions"]
    labels = [x for x in T.values() if x in base] + [
        x for x in T.values() if x not in base
    ]
    R = np.r_[np.full(9, -12), np.zeros(167, np.int64)]
    r = np.r_[np.full(9, 42), np.full(167, 13)]
    if mode == "small":
        r[np.array([j > 13 for j, x in labels])] = 0
    if mode == "mixed":
        mask = np.array([j not in (2, 3, 5, 7, 11) for j, x in labels], np.int64)
        assert not mask[:9].any()
        F = np.vstack((F, -mask))
        b = np.r_[b, -2]
    return F, b, R, r, 6 if mode == "short" else 7


def solve(mode):
    import highspy

    F, b, R, r, price = program(mode)

    h = highspy.Highs()
    h.silent()
    h.setOptionValue("threads", 1)
    h.setOptionValue("presolve", "off")
    h.setOptionValue("simplex_strategy", 1)

    c = np.ones(176)
    h.addCols(176, c, R, r, 0, [], [], [])
    i, j = np.nonzero(F)
    h.addRows(
        len(b),
        b,
        np.full(len(b), 1e4),
        len(i),
        np.searchsorted(i, np.arange(len(b) + 1)),
        j,
        F[i, j].astype(float),
    )
    step = 1 << 24
    count = 0

    def visit():
        nonlocal count
        count += 1
        assert count <= 600
        h.run()
        assert h.getModelStatus() == highspy.HighsModelStatus.kOptimal
        proposal = h.getSolution()
        if h.getObjectiveValue() > price + 0.000001:
            W = np.rint(np.maximum(0, proposal.row_dual) * step).astype(np.int64)
            assert W.max() <= step * 3
            e = step - W @ F
            assert W @ b + np.minimum(R * e, r * e).sum() > price * step
            return [[int(k), int(W[k])] for k in np.flatnonzero(W)]
        y = np.array(proposal.col_value)
        error = np.abs(y - np.rint(y))
        assert max(error) > 1e-5
        k = int(np.argmax(error))
        a, g = R[k], r[k]
        v = int(np.floor(y[k]))
        assert a <= v < g
        r[k] = v
        h.changeColBounds(k, a, v)
        left = visit()
        R[k] = v + 1
        r[k] = g
        h.changeColBounds(k, v + 1, g)
        right = visit()
        R[k] = a
        h.changeColBounds(k, a, g)
        return [k, v, left, right]

    tree = visit()
    return {
        "nodes": count,
        "scale": step,
        "tree": tree,
    }


def replay(mode, data):
    F, b, R, r, price = program(mode)
    step = data["scale"]
    assert step == 1 << 24

    def visit(tree):
        if isinstance(tree[0], int):
            k, v, left, right = tree
            a, g = R[k], r[k]
            assert a <= v < g and 0 <= k < len(R)
            r[k] = v
            x = visit(left)
            r[k] = g
            R[k] = v + 1
            y = visit(right)
            R[k] = a
            return 1 + x + y
        W = np.zeros(len(b), np.int64)
        for k, x in tree:
            assert 0 <= k < len(b) and 0 < x <= 3 * step and not W[k]
            W[k] = x
        e = step - W @ F
        assert int(W @ b) + int(np.minimum(R * e, r * e).sum()) > price * step
        return 1

    assert visit(data["tree"]) == data["nodes"]


def result():
    from collections import Counter

    from composition.sixty.instruments_odd import proof
    from composition.sixty.instruments_return import U, mark

    lower, _ = proof()
    assert (7 * 576 - 2592 - 456) // 72 == 13
    base = twoway(probes())["even"]["questions"]
    extra = [(11, 1), (3, -2), (5, -4), (6, 1), (7, -6), (10, 1), (14, 1)]
    a = [received(base, x) for x in CLASSES]
    b = [received(extra, x) for x in CLASSES]
    D = Counter(
        ((a[i] ^ a[j]).bit_count(), (b[i] ^ b[j]).bit_count())
        for i, j in combinations(range(35), 2)
    )
    assert min(u + v for u, v in D) == 3 and min(u for u, v in D) == 2
    ties = [(i, j) for i, j in combinations(range(35), 2) if b[i] == b[j]]
    T = probes()
    low = {v for v, (j, r) in T.items() if j <= 13}
    for p in (3, 5, 7):
        blocked = {v for v, (j, r) in T.items() if j <= 14 and j != 2 * p}
        x, y = (3, 5, 7, 11).index(p) + 1, 3
        rotated = set()
        for v in blocked:
            w = 0
            for i, z in enumerate(CLASSES):
                z = list(z)
                z[x], z[y] = z[y], z[x]
                w |= (v >> CLASSES.index(tuple(z)) & 1) << i
            rotated.add(min(w, w ^ U))
        assert rotated == low
    # Search all calibrations on all dates, including aliases of earlier probes.
    single = {v for v, (j, r) in T.items() if j in (2, 3, 5, 7, 11)}
    for j in range(2, 129):
        labels = [mark(x, j) for x in CLASSES]
        cols = set()
        for x in set(labels):
            v = sum((w == x) << i for i, w in enumerate(labels))
            if v != U:
                cols.add(min(v, v ^ U))
        assert cols <= T.keys()
        if j == 12:
            assert cols == {v for v, (k, r) in T.items() if k == 6}
        if j <= 14 and j not in (6, 10, 12, 14):
            assert cols <= single
        if j in (6, 10, 14):
            assert cols == {v for v, (k, r) in T.items() if j == k}
    return {
        "base": base,
        "extras": extra,
        "ties": ties,
        "distances": [[u, v, n] for (u, v), n in sorted(D.items())],
        "charges": lower["charges"],
    }


def run():
    data = result()
    for mode in ("short", "small", "mixed"):
        data[mode] = solve(mode)
        replay(mode, data[mode])
    return data


if __name__ == "__main__":
    cmd = argparse.ArgumentParser()
    cmd.add_argument("--out", type=Path, required=True)
    cmd.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
