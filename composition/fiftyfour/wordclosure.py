"""Verify upper and lower bounds from the saved words, without extending the search."""

from collections import Counter

import numpy as np

from ..fortyseven.common import get
from .writeplans import KINDS, load


def covers(menu, candidates, P):
    """For every candidate, find one retained word whose total bill is never larger."""
    if not candidates:
        return 0
    R = np.array([p.fee for p in menu])
    Q = np.array(candidates)
    A = 0
    for i, j in zip(P.pos, P.pos[1:]):
        A = A + (R[:, None, i:j] - Q[None, :, i:j]).max(axis=2)
    assert np.all(A.min(axis=0) <= 0)
    return len(Q)


def audit(c, key, H):
    _, goal, first = KINDS[key]
    P, L = load(c, key, H)
    obligations = 0
    sizes = Counter()
    for x, row in enumerate(L):
        for p in row:
            sizes[len(p.steps)] += 1
            q = x
            for a in p.steps:
                q = int(P.link[q, a])
            assert goal != "physical" or q == 0
            assert goal == "free" or p.goal == 0
        if goal != "physical" or x == 0:
            stop = [
                np.concatenate(
                    [D[x, :, t] for (D, R), t in zip(P.data, z, strict=True)]
                )
                for z in (P.Z if goal == "free" else P.Z[:1])
            ]
            obligations += covers(row, stop, P)
        for a, y in enumerate(P.link[x]):
            U = np.array([q.fee for q in L[y]])
            pieces = []
            for l, (D, R) in enumerate(P.data):
                q = U[:, P.pos[l] : P.pos[l + 1]]
                if l == P.allowed and P.act[x, a, 0] >= 0:
                    q = q[:, P.act[x, a]]
                v = q + R[x, a]
                if not first:
                    v = (D[x][None, :, :] + v[:, :, None]).min(axis=1)
                pieces.append(v)
            obligations += covers(row, list(np.concatenate(pieces, axis=1)), P)
    return [obligations, sorted(sizes.items())]


def run(times, inputs):
    S = get("writeplans", inputs)
    return {
        C: {k: audit(tuple(map(int, C)), k, L) for k in KINDS} for C, L in S.items()
    }
