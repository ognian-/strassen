"""Two forced carry prescriptions on the 512-word product."""

import functools
import operator
from collections import Counter

import numpy as np

from ..fiftyfour.wirecarry import corrected, letters
from ..fiftyfour.wirefive import bank
from ..fiftyfour.wireminimal import rank
from ..fiftyfour.wireprices import certificate
from ..fiftyfour.wireseven import groups
from ..fiftysix.eighteenpins import SHAPE, shift
from ..fortyseven.common import past


def partition(A, items):
    """Shortest augmenting paths through the current independent lists."""
    r = len(A)
    full, left = divmod(len(items), r)
    caps = [r] * full + ([left] if left else [])
    bins = [{} for _ in caps]
    panels = [A.copy() for _ in caps]
    trace = Counter()
    example = []
    for z in items:
        path = {z: None}
        visit = [z]
        end = None
        for u in visit:
            for j, (B, C, n) in enumerate(zip(bins, panels, caps, strict=True)):
                if u in B.values():
                    continue
                P = np.flatnonzero(C[:, u]).tolist()
                if any(k not in B for k in P):
                    if len(B) < n:
                        end = (j, u)
                        break
                    options = B.values()
                else:
                    options = [B[k] for k in P]
                for v in options:
                    if v not in path:
                        path[v] = (j, u)
                        visit.append(v)
            if end:
                break
        assert end
        chain = []
        while end:
            j, u = end
            chain.append([j, u])
            end = path[u]
        trace[len(chain)] += 1
        if len(chain) > len(example):
            example = chain
        for (j, u), (h, v) in zip(chain[1:], chain):
            J = bins[j]
            del J[next(k for k, w in J.items() if w == v)]
        for j, u in chain:
            B, C = bins[j], panels[j]
            p = next(k for k in np.flatnonzero(C[:, u]).tolist() if k not in B)
            C[p] = C[p] * pow(int(C[p, u]), -1, 7) % 7
            t = C[:, u].copy()
            t[p] = 0
            C[:] = (C - t[:, None] * C[p]) % 7
            B[p] = u
            assert len(B) <= caps[j]
    L = [sorted(b.values()) for b in bins]
    assert list(map(len, L)) == caps
    assert sorted(functools.reduce(operator.iadd, L, [])) == sorted(items)
    assert all(rank(A[:, q]) == len(q) for q in L)
    return {
        "lists": L,
        "steps": sorted(trace.items()),
        "example": example,
        "inverses": [corrected(A[:, q], 6) for q in L],
    }


def extend(hit, X, A):
    Y = bank(SHAPE)[0][hit["words"]]
    coeff = [t + ([0] if i >= 3 else []) for i, t in enumerate(hit["coeff"])]
    g = shift(X, coeff, hit["offset"])
    S = [np.ravel_multi_index(tuple(w), (2, 2, 2, 4, 4, 4)).item() for w in Y]
    assert rank(A[:, S]) == 17 and not (g[S] % 7).any()
    assert not (A[:, S] @ hit["weights"] % 7).any()
    assert (g[S] // 7) @ hit["weights"] % 7 == 1
    r = len(X) % len(A)
    for i in np.flatnonzero(g % 7 == 0).tolist():
        T = S + [i]
        if i not in S and rank(np.vstack([A[:, T], g[T] // 7])) == len(T):
            S = T
        if len(S) == r:
            break
    assert r == len(S) == 22 and rank(A[:, S]) == 21
    assert np.array_equal(49 * (g[S] // 7), 7 * g[S])
    top = {
        "labels": S,
        "coeff": coeff,
        "offset": hit["offset"],
        "inverse": corrected(np.vstack([A[:, S], g[S] // 7]), 6),
    }
    top["rest"] = partition(A, sorted(set(range(len(X))) - set(S)))
    return top


def run(times, inputs):
    result = []
    hits = past(56, "eighteenpins")["classification"]["hits"]
    for k in range(4):
        shape = [2] * 3 + [4] * (3 - k) + [2] * k
        X, A = bank(shape)
        if k:
            checks = [partition(A, list(range(len(X))))]
        else:
            checks = [extend(h, X, A) for h in hits[:2]]
        result.append(
            {"shape": shape, "words": len(X), "rank": len(A), "batches": checks}
        )
    P = (2, 2, 2)
    R = (4, 2)
    price = certificate([groups(t) for t in (P, P, P, R, R, R)], 2)
    assert price["first"]["loads"] == [70] * 7 + [22]
    return {"groups": result, "price": price, "levels": letters((P, R))}
