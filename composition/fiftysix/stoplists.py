"""Minimum number of installed names from all tied label choices."""

from itertools import product

import numpy as np

from ..fiftyfive.tiechoice import prices, readings
from ..fortyseven.common import get, past

REQUIRES = ("stopnames",)


def patterns():
    # Leaf ordering is yes-yes, yes-no, no-yes, no-no.
    for p in product(range(4), repeat=4):
        if p[0] or any(p[i] > 1 + max(p[:i]) for i in range(1, 4)):
            continue
        yield [
            sum(1 << j for j, z in enumerate(p) if z == k) for k in range(max(p) + 1)
        ]


def price(H, labels, base=0, question=None, second=None):
    # H[first, response, second, child, action] is a complete leaf bill.
    # An installed label may be used for either of two actions (repair or not).
    best = [None] * 4
    charged = question is not None
    tested = [0] * 4
    for root, X in enumerate(H):
        C = [
            X[0, :, 0, :][:, None, :],
            X[0, :, 1, :][:, None, :],
            X[1, :, 0, :][None, :, :],
            X[1, :, 1, :][None, :, :],
        ]
        cells = {}
        for mask in range(1, 16):
            val = sum(t for j, t in enumerate(C) if mask >> j & 1)
            cells[mask] = val.min(2), val.argmin(2)
        for blocks in patterns():
            m = len(blocks) - 1
            A = sum(cells[s][0] for s in blocks)
            if charged:
                A = (
                    A
                    + question[root]
                    + second[root, 0][:, None]
                    + second[root, 1][None, :]
                )
            v = int(A.min())
            tested[m] += int(np.count_nonzero(A == v))
            j, k = map(int, np.unravel_index(A.argmin(), A.shape))
            actions = [None] * 4
            for mask in blocks:
                M = cells[mask][1]
                a = int(M[min(j, len(M) - 1), min(k, M.shape[1] - 1)])
                for l in range(4):
                    if mask >> l & 1:
                        actions[l] = int(labels[a])
            proposal = [v + base, root, j, k, actions, blocks]
            for t in range(m, 4):
                if best[t] is None or proposal < best[t]:
                    best[t] = proposal
    return best


def leaves(D, total):
    # D[decision,first,second] totals over intersecting yes sets.
    d = np.diagonal(D, axis1=1, axis2=2)
    for i in range(D.shape[1]):
        xx = D[:, i]
        yield np.array(
            [
                [xx, d[:, i, None] - xx],
                [d - xx, total[:, None] - d - d[:, i, None] + xx],
            ]
        ).transpose(0, 3, 1, 2)


def solve(A, V, tags):
    # A globally dominated cost vector cannot improve any block sum.
    orders = np.argsort(V.sum(1), kind="stable")
    ids = []
    for i in orders:
        if not ids or not np.any(np.all(V[ids] <= V[i], axis=1)):
            ids.append(int(i))
    Z = V[ids, :]
    frequencies = np.asarray(
        [A[:, tags == k] @ A[:, tags == k].T for k in range(V.shape[1])]
    )
    D = (Z @ frequencies.reshape(len(frequencies), -1)).reshape(-1, len(A), len(A))
    optimal = price(leaves(D, Z @ np.bincount(tags, minlength=V.shape[1])), ids)
    for value, root, y, n, list_ids, _ in optimal:
        address = 2 * (1 - A[root]) + 1 - np.where(A[root], A[y], A[n])
        actions = np.asarray(list_ids)[address]
        assert int(V[actions, tags].sum()) == value
    return len(ids), optimal


def run(times, inputs):
    z = get("stopnames", inputs)
    prev = past(55, "tiechambers")
    chosen = [r for r in prev["records"] if r[3] < r[4]]
    V, tags, proof = prices(chosen)
    assert proof == past(55, "tiechoice")["proof"]
    present = {r[0]: r for r in z["records"]}
    keep = [j for j, r in enumerate(chosen) if r[0] in present]
    assert len(keep) == len(present) and all(
        chosen[j][:6] == present[chosen[j][0]] for j in keep
    )
    reports = []
    for index in (list(range(len(chosen))), keep):
        reads, A = readings([chosen[j][0] for j in index])
        width, choices = solve(A, V[:, 11:], tags[index])
        witnesses = sorted({x for t in choices for x in t[4]})
        examples = [[x, V[x, 1:11].tolist()] for x in witnesses]
        reports.append(
            {
                "tuples": len(index),
                "tests": reads,
                "undominated": width,
                "choices": choices,
                "names": examples,
            }
        )
    assert reports[0]["choices"][-1][0] == 28
    return {"studies": reports}
