"""One physical exchange in the six-backup matching problem."""

import json
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np

from ..fiftyfour import _addresses as ad
from ..fiftyfour.backup import prove


def minima(relations):
    text = "\n".join(
        [str(len(relations))] + [" ".join(map(str, row.flat)) for row in relations]
    )
    with TemporaryDirectory() as d:
        exe = Path(d) / "cap"
        check_call(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                "-Wall",
                "-Wextra",
                Path(__file__).with_name("_servicecap.cpp"),
                "-o",
                exe,
            ]
        )
        value = check_output([exe], input=text, text=True)
    data = np.fromstring(value, dtype=np.int64, sep=" ")
    data, catalog = np.split(data, [len(relations) * 435 * 7])
    data = data.reshape(len(relations), 435, 7)
    for G, result in zip(relations, data, strict=True):
        verify = result[:, 1:] @ G
        assert np.all(np.diag(verify) == 1)
        assert np.array_equal(np.max(abs(verify), axis=1), result[:, 0])
    return data, catalog.reshape(-1, 6)


def pivot(G, i, j):
    n = G.shape[1] - len(G)
    assert abs(G[i, j]) == 1 and j < n
    gs = G.copy()
    gs[i] *= -G[i, j]
    for k in range(len(G)):
        if k != i:
            gs[k] += G[k, j] * gs[i]
    gs[:, [j, n + i]] = gs[:, [n + i, j]]
    assert np.array_equal(gs[:, n:], -np.eye(len(G), dtype=int))
    return gs


def service(G, caps):
    n = G.shape[1] - len(G)
    flags = abs(G[:, :n]) == 1
    count = int((~np.any(flags, axis=0)).sum())
    costs = caps[:n].copy()
    loss = ~np.any(flags, axis=0)
    costs[~loss] = np.min(np.where(flags, abs(G).max(axis=1)[:, None], 10**8), axis=0)[
        ~loss
    ]
    return [count, int(costs.max()), int(caps[:n].max())]


def evaluate(G, result):
    cap = result[:, 0]
    Q = service(G, cap)
    candidates = []
    for i, j in np.argwhere(abs(G[:, :429]) == 1).tolist():
        c = cap.copy()
        c[[j, 429 + i]] = c[[429 + i, j]]
        v = service(pivot(G, i, j), c)
        candidates.append([*v, i, j])
    return Q, candidates


def example():
    data = json.loads(
        (
            Path(__file__).resolve().parents[2]
            / "artifacts"
            / "campaign55"
            / "sixanswers.json"
        ).read_text()
    )
    O, W = ad.route(7, ad.menu(7, "open"))
    R, A = ad.inverse(7, W)
    relations = []
    for fee, plan, counts in data["nondominated"]:
        assert prove(7, R, O[-1], plan) == fee
        masks = [m for group in plan[2] for m in group]
        relations.append(np.column_stack([R[masks], -np.eye(6, dtype=int)]))
    return data["nondominated"], relations, A


def private(G, catalog):
    from itertools import combinations

    stencils = abs(catalog @ G)
    assert not np.any(stencils[:, 267]) and np.all(stencils.max(axis=1) <= 12)
    out = []
    for count in range(1, len(G)):
        hits = []
        for ids in combinations(range(len(catalog)), count):
            U = stencils[list(ids)]
            if np.all(np.any((U == 1) & (U.sum(axis=0) == 1), axis=1)):
                hits.append(int(np.count_nonzero(np.any(U == 1, axis=0))) - count)
        out.append([count, len(hits), max(hits, default=None)])
    return {"multipliers": catalog.tolist(), "upper": out}


def cheapest_two(G, cap):
    from itertools import combinations

    hard = int(np.argmax(cap))
    found = []
    for i, k in combinations(range(6), 2):
        ok = abs(G[i, :429] * G[k, hard] - G[k, :429] * G[i, hard]) == 1
        for j in np.flatnonzero(ok).tolist():
            old = [hard, j]
            keep = [i, k]
            new = [429 + i, 429 + k]
            mat = G[keep][:, old]
            a, b, c, d = map(int, mat.flat)
            inv = (a * d - b * c) * np.array([[d, -b], [-c, a]])
            H = G.copy()
            H[keep] = -inv @ G[keep]
            for s in set(range(6)) - set(keep):
                H[s] += H[s, old] @ H[keep]
            h = cap.copy()
            H[:, old + new] = H[:, new + old]
            h[old + new] = h[new + old]
            assert np.array_equal(H[:, 429:], -np.eye(6, dtype=int))
            found.append([*service(H, h), i, k, j])
    return {
        "permitted": len(found),
        "fewest": min(found),
        "least_cap": min(found, key=lambda z: (z[1], z[0])),
        "relaxed": min(found, key=lambda z: (z[2], z[0])),
    }


def downstream(G, A, res, swap):
    """Cap of recomposed reconstruction, using one reproducible scalar minimizer."""
    ids = np.arange(435)
    Y = np.column_stack([A, np.zeros((429, 6), int)])
    H = G.copy()
    if swap:
        i, j = swap
        H = pivot(G, i, j)
        ids[[j, 429 + i]] = ids[[429 + i, j]]
        Y -= Y[:, j, None] * (G[i] * G[i, j])
        Y = Y[:, ids]
    assert not np.any(Y[:, 429:])
    rules = res[ids[:429], 1:] @ G[:, ids]
    for j in range(429):
        offered = np.flatnonzero(abs(H[:, j]) == 1)
        if len(offered):
            i = min(offered, key=lambda i: abs(H[i]).max())
            rules[j] = H[i] * H[i, j]
    assert np.all(np.diag(rules) == 1)
    assert np.array_equal(rules[:, :429], -rules[:, 429:] @ H[:, :429])
    actual = np.vstack((np.eye(429, dtype=int), G[:, :429]))[ids]
    assert np.array_equal(Y @ actual, A)
    merged = []
    for j in range(429):
        v = Y - Y[:, j, None] * rules[j]
        assert not np.any(v[:, j])
        merged.append(int(abs(v).max()))
    return {
        "pivot": swap,
        "inverse": int(abs(Y).max()),
        "one": int(abs(rules).max()),
        "all": max(merged),
        "example": merged.index(max(merged)),
    }


def run(times, inputs):
    t = perf_counter()
    d, G, A = example()
    assert d[-1][1][0] == 12
    res, catalog = minima(G)
    times["frames"] = perf_counter() - t
    t = perf_counter()
    out = []
    for row, g, result in zip(d, G, res, strict=True):
        q, changes = evaluate(g, result)
        assert q == [row[0], row[2]["least"], len(row[2]["all"])]
        out.append(
            [
                row[1][0],
                q,
                len(changes),
                min(changes),
                min(changes, key=lambda z: (z[1], z[0])),
            ]
        )
    times["pivots"] = perf_counter() - t
    t = perf_counter()
    g = G[-1]
    result = res[-1]
    m = result[:, 0]
    assert np.flatnonzero(m >= 13).tolist() == [267]
    singles = [
        downstream(g, A, result, s) for s in [[], out[-1][3][-2:], out[-1][4][-2:]]
    ]
    uncapped = private(g, catalog)
    two = cheapest_two(g, m)
    times["price"] = perf_counter() - t
    return {
        "one_pivot": out,
        "twelve": {
            "hard": 267,
            "column": g[:, 267].tolist(),
            "minimum": result[267].tolist(),
            "forced_spare": uncapped,
            "two_changes_removing_hard": two,
            "policy": singles,
        },
    }
