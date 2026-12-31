"""Necessary guards on the offending lengths at 572, all path counts."""

import json
from argparse import ArgumentParser
from collections import defaultdict
from functools import cache
from itertools import accumulate, combinations_with_replacement, product
from pathlib import Path

import numpy as np

from ..fiftyseven.rightsets import read
from ..fiftysix.tailguard import palettes
from .movement_windows import family


@cache
def subsets(values):
    masks = [1] + [0] * len(values)
    for i, v in enumerate(values):
        for k in range(i + 1, 0, -1):
            masks[k] |= masks[k - 1] << v
    return masks


def whole(k, E, I, D):
    if k not in (12, 13, 14):
        return False
    iv, dv = subsets(I), subsets(D)
    for i, u in enumerate(E):
        for v in E[i + 1 :]:
            left, right = (285, 285 - u - v) if k % 2 == 0 else (285 - u, 285 - v)
            if (
                (iv[k - 2] >> (285 - u - v))
                & (dv[k // 2] >> left)
                & (dv[(k - 1) // 2] >> right)
                & (dv[k - 1] >> (left + right))
                & 1
            ):
                return True
    return False


def model(d, s):
    return (*[tuple(i for i, v in enumerate(d, 1) if v == k) for k in (1, 2)], s)


@cache
def prices(r):
    # Each weight gives one observable linear in the exclusive prefix sum.
    W = []
    for p, o, q, u in product(
        (-1, 0, 1), (-1, 0, 1), (-1, 0, 1), (-1, 0, 1) if r else (0,)
    ):
        t = p - o + q - u
        if t > 0 or (t == 0 and (p, o, q, u) > (0, 0, 0, 0)):
            W.append((p, o, q, u))
    W.append((1, 2, 1, 0))
    return np.array(W, dtype=np.int32)


def project(b, rows, dims, ends, separate, stage, tails):
    # X is the unknown sum of P and S the sum of all long paths.
    n = sum(dims)
    r = len(dims) == 4
    W = prices(r)
    p, o, q, u = W.T
    rate = 2 * (p - o + q - u)
    gain = np.repeat(W[:, : len(dims)], dims, axis=1)
    payments = np.where(gain[:, :-1] * gain[:, 1:] > 0, gain[:, :-1], 0)
    payments = np.sign(payments) * np.minimum(abs(payments), abs(gain[:, 1:]))
    if separate:
        payments[:, sum(dims[:3]) - 1] = 0
    left = np.where(np.arange(n - 1) % 2 == 0, 2 * payments, 0)
    E, I, D, V = rows
    keys = (E, I, D)
    total = E.sum(axis=1) + I.sum(axis=1)
    base = 2 * (285 * o[:, None] + q[:, None] + u[:, None] * (total - 286))
    lo = np.ones(len(E), dtype=np.int32)
    hi = np.full(len(E), 284, dtype=np.int32)
    columns = np.array([i in ends for i in range(n)])
    for step, coef in enumerate(
        (np.zeros_like(payments), payments, left, 2 * payments - left)
    ):
        vert = 2 * gain
        vert[:, :-1] -= coef
        vert[:, 1:] -= coef
        edges = np.delete(coef, sum(dims[:3]) - 1, axis=1) if separate else coef
        terms = [vert[:, columns], vert[:, ~columns], edges]
        lows = -base
        highs = -base
        for g, y in zip(terms, keys, strict=True):
            z = np.sort(np.pad(g, ((0, 0), (0, y.shape[1] - g.shape[1]))))
            lows = lows + z @ y[:, ::-1].T
            highs = highs + z @ y.T
        valid = rate > 0
        den = rate[valid, None]
        lo = np.maximum(lo, -np.min((-lows[valid]) // den, axis=0))
        hi = np.minimum(hi, np.min(highs[valid] // den, axis=0))
        hi[np.any((lows[~valid] > 0) | (highs[~valid] < 0), axis=0)] = 0
        if step != 2:
            stage[min(step, 2)] |= lo <= hi
    # All contiguous runs formed from whole pieces must lie on distinct layers.
    size = int(np.max(hi - lo)) + 1
    if size <= 0:
        return
    x = lo[:, None] + np.arange(size)
    ok = x <= hi[:, None]
    pieces = [x, 285 - x, x + 1]
    if r:
        pieces.append(total[:, None] - 286 - x)
    values = []
    charged = ok.copy()
    for j in range(len(dims)):
        cost = 0
        for k in range(j, len(dims)):
            if separate and k == 3 and j < 3:
                break
            cost = cost + pieces[k]
            length = sum(dims[j : k + 1])
            no = sum(dims[:j])
            if length == 1:
                labels = E if no in ends else I
                ok &= (cost[:, :, None] == labels[:, None, :]).any(axis=2)
            else:
                ok &= cost > 33
                if length <= 4:
                    match = (cost[:, :, None] == D[:, None, :]).any(axis=2)
                    ok &= match if length == 2 else ~match
            if length >= 3:
                e = int(no in ends) + int(no + length - 1 in ends)
                bill = (
                    V[:, length - 2]
                    + E[:, :e].sum(axis=1)
                    + I[:, : 2 - e].sum(axis=1)
                    + D[:, :2].sum(axis=1)
                )
                charged &= 3 * cost >= bill[:, None]
            for z in values:
                ok &= z != cost
            values.append(cost)
    stage[3] |= ok.any(axis=1)
    charged &= ok
    stage[4] |= charged.any(axis=1)
    h = sum(dims[:3])
    for s in tails:
        e, d = 2 * b - 2 + int(s > 0), 2 * b - 2 + 2 * int(s >= 2)
        r = 22 + b - h - (2 * b - 2) - min(s, 2)
        # One residual singleton contributes three copies of its end label.
        # For a suffix of two gaps its only payment counts twice.
        v = E[:, :e].sum(axis=1) + 2 * E[:, 0] * (s == 1) + I[:, 0] * (s >= 2)
        charges = D[:, :d].sum(axis=1) - (D[:, d - 1] - D[:, 0]) * (s == 2)
        limit = 3 * (total - 286) - V[:, r] - v - charges
        stage[5 + s] |= (charged & (3 * x <= limit[:, None])).any(axis=1)


@cache
def free(D):
    return tuple(accumulate((i for i in range(34, 77) if i not in D), initial=0))


def pack(a):
    rows = [(*q, free(q[-1])) for q in a]
    return tuple(np.asarray(z, dtype=np.int32) for z in zip(*rows, strict=True))


def inspect(b):
    regions = defaultdict(set)
    family(b, regions)
    panels = [model(d, s) for d, s in palettes(b)]
    H = len(panels)
    N = 22 + b
    shapes = [
        t for t in combinations_with_replacement(range(3, N + 1), b) if sum(t) == N
    ]
    sizes = defaultdict(set)
    records = []
    for (a, t, o), indices in sorted(regions.items()):
        h = a + t - o
        dims = [a - o, o, t - o]
        offer = sorted(indices)
        rows = pack([panels[i] for i in offer])
        masks = []
        for terminal in (True, False):
            stage = np.zeros((9, len(offer)), dtype=np.bool_)
            lengths = [n for n in range(12, N + 1) if (n == h if terminal else n > h)]
            lengths = {k for shape in shapes for k in shape if k in lengths}
            if lengths:
                tails = {min(n - h, 3) for n in lengths}
                if b == 1:
                    project(
                        b,
                        rows,
                        dims + ([N - h] if h < N else []),
                        [0, N - 1],
                        False,
                        stage,
                        tails,
                    )
                elif b == 2 and terminal:
                    project(
                        b,
                        rows,
                        [*dims, N - h],
                        [0, h - 1, h, N - 1],
                        True,
                        stage,
                        tails,
                    )
                else:
                    project(
                        b,
                        rows,
                        dims,
                        [0, h - 1] if terminal else [0],
                        False,
                        stage,
                        tails,
                    )
                for n in lengths:
                    status = stage[5 + min(n - h, 3)]
                    sizes[n] |= {i for i, v in zip(offer, status, strict=True) if v}
            steps = np.vstack(
                [np.full(len(offer), bool(lengths)), stage[:5], stage[5:].any(axis=0)]
            )
            assert np.all(steps[1:] <= steps[:-1])
            masks.append(steps)
        records.append(
            [a, t, o, len(offer), *(masks[0] | masks[1]).sum(axis=1).tolist()]
        )
    shape_report = []
    for shape in shapes:
        span = {
            i
            for i, c in enumerate(panels)
            if any(k > 12 and whole(k, *c) for k in shape)
        }
        cut = set().union(*(sizes[k] for k in shape))
        live = set(range(H))
        if b == 3:
            live.discard(8)
            if shape[:2] == (3, 3):
                live.clear()
            if shape[:2] == (3, 4):
                live -= {6, 7}
        shape_report.append(
            [
                list(shape),
                len(span),
                len(cut),
                H - len(span | cut),
                len(live),
                len(live - (span | cut)),
            ]
        )
    return {"paths": b, "windows": records, "shapes": shape_report}


def run():
    assert read("movement_twelve", 60)["starts"][-1] == 0
    data = []
    for b, old in enumerate(read("movement_windows", 60), 1):
        a = inspect(b)
        assert [x[:4] for x in a["windows"]] == old["joint"]
        data.append(a)
    return data


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    arg = p.parse_args()
    arg.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
