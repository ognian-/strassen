"""Chart positions or integer starts, fixed before a centre is known."""

import argparse
import json
from itertools import combinations, product
from math import gcd
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import breadth_first_order, maximum_flow

from ..fiftyseven import supply
from ..fiftyseven._annular import table
from ..fiftyseven.slopebasis import SITES
from ..fortyseven.common import past

DAYS = (7, 8)
BANDS = (11776, 12800)
LOSSES = 4


def model():
    _, W, orbit, _, P = supply.board(7)
    A = W[P[:, 0]]
    pre = past(57, "supply")
    M = np.array([row["lift"] for row in pre["diagrams"]])
    Y = abs(M @ A.T)
    assert Y.sum(1).tolist() == [665, 680]
    t = abs(A[:, -1])
    axes = abs(A).max(axis=1)
    need = {
        "last": t,
        "first": Y[0],
        "second": Y[1],
        "old": abs(A @ supply.r0()),
        "either": np.maximum(t, Y.max(0)),
        "simultaneous": t + Y.sum(0),
        "axes": np.maximum(axes, Y.max(0)),
        "all": abs(A).sum(1) + Y.sum(0),
    }
    return M, P, orbit, need


def slopes(M):
    T = table()[0]
    menu = SITES + [35, 45, 39, 44, 34]

    def profile(S):
        H = np.array([T[j] for j in S])
        Q = H @ M.T
        direct = [
            j
            for j, x, r in zip(S, H, Q, strict=True)
            if abs(x[-1]) == 1 and all(gcd(21, int(y)) == 1 for y in r)
        ]
        return [(abs(H) == 1).sum(axis=0).tolist(), direct]

    summary = {
        tag: profile(S)
        for tag, S in (("full", sorted(T)), ("fixed", menu), ("plus", menu + [69, 79]))
    }
    summary["axis19"] = [[j, T[j][19]] for j in T if abs(T[j][19]) == 1]
    H = np.array([T[j] for j in menu])
    masks = np.array(
        [(1 << a) | (1 << b) for a, b in combinations(range(len(menu)), 2)]
    )
    cost = np.zeros((len(masks), 23), dtype=int)
    witnesses = []
    for n in range(1, 5):
        for ix in combinations(range(len(menu)), n):
            support = sum(1 << j for j in ix)
            live = masks & support == 0
            for z in product((-1, 1), repeat=n - 1):
                signs = (1, *z)
                y = np.array(signs) @ H[list(ix)]
                hit = np.r_[
                    abs(y) == 1,
                    abs(y[-1]) == 1 and all(gcd(21, int(t)) == 1 for t in M @ y),
                ]
                updates = live[:, None] & hit & (cost == 0)
                if updates.any():
                    witnesses.append(
                        [[menu[j], u] for j, u in zip(ix, signs, strict=True)]
                    )
                    cost[updates] = n
        if cost.all():
            break
    summary["used"] = witnesses
    summary["profiles"] = [np.bincount(row, minlength=5).tolist() for row in cost.T]
    summary["max"] = int(cost.max())
    summary["fails"] = np.flatnonzero(~cost.all(axis=0)).tolist()
    summary["example"] = [
        [[menu[j] for j in range(len(menu)) if m >> j & 1], int(t)]
        for m, t in zip(masks, cost[:, 22], strict=True)
        if t == cost[:, 22].max()
    ][:1]
    return summary


def collect(a, P, orbit):
    out = {s: [] for s in DAYS}
    n = P.size
    code = np.full(len(orbit), n, dtype=int)
    code[P.ravel()] = np.arange(n)
    for r, h in supply.rings(a, a + 255, 7):
        # Position 1 to h+1 on the first chart. The final start is the last second-chart record.
        x = (2 * r - 1) ** 2 + 1 + np.arange(8 * r + 1)
        for _ in range((h & -h).bit_length() - 1 + DAYS[0]):
            x = supply.shortcut(x)
        for s in DAYS:
            y = x & 1
            g = (1 << np.arange(14)) @ y[:-1].reshape(14, h)
            last = (1 << np.arange(14)) @ y[h::h]
            w = np.r_[g, last]
            p = code[orbit[w]]
            assert p[-1] == code[orbit[last]]
            out[s].append(
                np.column_stack(
                    (np.full(h, r), np.arange(1, h + 1), w[:-1], w[1:], p[:-1], p[1:])
                )
            )
            x = supply.shortcut(x)
    return {s: np.vstack(rows) for s, rows in out.items()}


def cover(C, d):
    # Each endpoint has demand d. Other endpoints are aggregated in a dummy group.
    n = len(d)
    R = np.zeros((2 * n + 2, 2 * n + 2), dtype=np.int32)
    R[:n, n : 2 * n] = C[:n, :n]
    R[-2, :n] = R[n : 2 * n, -1] = d
    network = csr_matrix(R)
    flow = maximum_flow(network, 2 * n, 2 * n + 1)
    reach = breadth_first_order(network - flow.flow, 2 * n, return_predecessors=False)
    assert 2 * n + 1 not in reach
    assert int(R[reach].sum() - R[np.ix_(reach, reach)].sum()) == flow.flow_value
    F = flow.flow.toarray()[:n, n : 2 * n]
    assert np.all(F <= C[:n, :n]) and F.sum() == flow.flow_value
    return F, sorted(reach.tolist())


def chart(M, d, C, bank):
    # M has two rows of indices per slot. Aggregate capacities also count dummy endpoints.
    n = len(d)
    F, proof = cover(C, d)
    q = int(F.sum())
    record = {"use": 2 * int(d.sum()) - q, "shared": q, "cut": proof}
    if not bank:
        return record, None
    index = M[:, 0] * (n + 1) + M[:, 1]
    order = np.argsort(index, kind="stable")
    initial = np.r_[0, np.cumsum(C.ravel())[:-1]]
    starts = initial[(n + 1) * np.arange(n)[:, None] + np.arange(n)]
    common = (
        np.concatenate(
            [order[x : x + f] for x, f in zip(starts[F > 0], F[F > 0], strict=True)]
        )
        if q
        else np.array([], dtype=int)
    )
    use = np.zeros((len(index), 2), dtype=int)
    use[common] = 1
    for j in range(2):
        pending = d - np.bincount(M[common, j], minlength=n)
        assert np.all(pending >= 0)
        pool = np.flatnonzero(use[:, j] == 0)
        key = M[pool, j]
        w = pool[np.argsort(key, kind="stable")]
        k = np.r_[0, np.cumsum(np.bincount(key, minlength=n + 1))]
        extra = np.concatenate(
            [w[l : l + z] for l, z in zip(k[:n], pending, strict=True)]
        )
        use[extra, j] = 1
        assert np.array_equal(np.bincount(M[use[:, j] > 0, j], minlength=n), d)
    why = use @ np.array([1, 2])
    assert np.count_nonzero(why) == record["use"] and np.count_nonzero(why == 3) == q
    return record, why


def replay(rows, a, s, needed, counts, why):
    chosen = np.flatnonzero(why)
    labels = rows[chosen, :4]
    labels = np.column_stack((labels, why[chosen]))
    for j in range(2):
        select = labels[labels[:, 4] >> j & 1 == 1]
        records = select[:, [0, 1, 2 + j]].tolist()
        supply.check_labels(a, j + 1, s, records, needed)
        # Withdraw all four spares, in turn, from each of the 226 signed orbits.
        live = np.flatnonzero((why >> j) & 1)
        p = rows[live, 4 + j]
        m = np.bincount(p, minlength=len(counts))
        for i, k in enumerate(counts):
            if k:
                assert m[i] - LOSSES == k
    return labels.tolist()


def calendar(a, P, orbit, need):
    book = {}
    n = P.size
    for s, rows in collect(a, P, orbit).items():
        M = rows[:, 4:]
        C = np.bincount(M[:, 0] * (n + 1) + M[:, 1], minlength=(n + 1) ** 2).reshape(
            n + 1, n + 1
        )
        stocks = np.vstack((C.sum(1)[:n], C.sum(0)[:n]))
        partial = np.bincount(M[rows[:, 1] != 1, 0], minlength=n + 1)[:n]
        assert np.array_equal(
            partial,
            np.bincount(M[rows[:, 1] != 4 * rows[:, 0] // 7, 1], minlength=n + 1)[:n],
        )
        pos = {}
        ok = {}
        for name, y in need.items():
            raw = np.repeat(y, 2)
            d = raw + LOSSES * (raw > 0)
            margin = stocks - d
            point = {
                "margin": margin.min(axis=1).tolist(),
                "row": (margin.argmin(axis=1) // 2).tolist(),
                "clean": (stocks - raw).min(axis=1).tolist(),
            }
            if margin.min() >= 0:
                ok[name] = int(d.sum())
                point["integer"] = int(2 * d.sum() - np.minimum(d, partial).sum())
                point["chart"], _ = chart(M, d, C, False)
            pos[name] = point
        row = {"conditions": pos, "stocks": stocks.tolist()}
        if ok:
            name = max(ok, key=ok.get)
            raw = need[name]
            insured = raw + LOSSES * (raw > 0)
            entry, why = chart(M, np.repeat(insured, 2), C, True)
            assert entry == pos[name]["chart"]
            row["issue"] = name
            row["labels"] = replay(rows, a, s, insured, np.repeat(raw, 2), why)
        book[s] = row
    return book


def run():
    M, P, orbit, need = model()
    return {
        "slopes": slopes(M),
        "earlier": past(57, "supply")["before_seven"],
        "prices": {
            k: [int(d.sum()), int((d + LOSSES * (d > 0)).sum())]
            for k, d in need.items()
        },
        "bands": {a: calendar(a, P, orbit, need) for a in BANDS},
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, separators=(",", ":")) + "\n")
