"""Independent GL(4,2) enumeration with one prescribed deletion at 00."""

from collections import Counter, defaultdict
from itertools import combinations_with_replacement, product

import numpy as np

from ..fiftythree._pairing import assembled, graph, pack, pieces
from ..fiftythree.rigidboxes import evaluation
from ._editframes import (
    ANCHORS,
    binary,
    binary_rank,
    direct,
    exact,
    factors,
    flat,
    groupmat,
    summarize,
    vector,
)
from ._veronese import serialize
from .fourteen import commutant


def gl4():
    """Enumerate ordered binary bases and group by a column and the dual row."""
    out = defaultdict(list)
    for x in product(range(1, 16), repeat=4):
        y = [0] * 16
        for i in range(1, 16):
            l = i & -i
            y[i] = y[i - l] ^ x[l.bit_length() - 1]
        if 0 in y[1:]:
            continue
        X = np.array([vector(w, 4) for w in x]).T
        Y = np.array([vector(y.index(1 << j), 4) for j in range(4)]).T
        assert np.array_equal(X @ Y % 2, np.eye(4, dtype=int))
        out[x[0], pack(Y[0])].append((X, Y))
    assert len(out) == 120 and {len(v) for v in out.values()} == {168}
    return out


def accepted():
    """Try every full-label multiset and every block basis by a rank drop."""
    gl = gl4()
    for pair in combinations_with_replacement(ANCHORS, 2):
        G = groupmat(direct(pair))
        if 1 not in G:
            continue
        n = binary_rank(G[1])
        for (u, v), bases in gl.items():
            # Transport the prescribed correction to the original two pairs.
            if binary_rank(G[1] ^ np.outer(vector(v, 8), vector(u, 8))) != n - 1:
                continue
            for X, Y in bases:
                A = np.kron(np.eye(2, dtype=int), X.T)
                B = np.kron(np.eye(2, dtype=int), Y.T)
                H = {s: A @ M @ B % 2 for s, M in G.items()}
                H[1][0, 0] ^= 1
                yield pair, X, Y, H


def individual(P):
    parts = defaultdict(list)
    for s, b, w in P:
        parts[pack(s)].append((pack(b), pack(w)))
    for T in product(*(pieces(g) for g in parts.values())):
        yield tuple(
            sorted((s, b, w) for s, G in zip(parts, T, strict=True) for b, w in G)
        )


def shape(pair, X, Y):
    assert pair[0] == 14
    if pair[1] == 14:
        return (14, "none")
    p, q = X[2:, 0].any(), Y[0, 2:].any()
    assert not (p and q)
    return pair[1], ("p" if p else ("q" if q else "none"))


def audit(P):
    A = groupmat(P)
    S = flat(A)
    assert np.array_equal(evaluation(P) % 2, exact(4, [0]))
    H = groupmat(P, 1, True)
    R = factors(H)
    assert all(binary_rank(H[s]) == binary_rank(A[s]) for s in H)
    dim = commutant(P, "binary")[1]
    assert dim == commutant(R, "binary")[1]
    sets = set()
    counts = Counter()
    for F in individual(P):
        assert F not in sets
        sets.add(F)
        assert tuple((i + 1, b) for i, b in enumerate(assembled(F, 4)) if b) == S
        counts[graph(F, 4)[0]] += 1
    assert set(counts) <= {1, 2}
    return {
        "dimension": dim,
        "products": serialize(P),
        "connected": counts[1],
        "split": counts[2],
        "total": len(sets),
    }


def run(times, inputs):
    hist = Counter()
    directcount = Counter()
    byprojection = {}
    seen = set()
    reps = {}
    for pair, X, Y, H in accepted():
        key = flat(H)
        k = shape(pair, X, Y)
        directcount[k] += 1
        if key in seen:
            continue
        seen.add(key)
        P = factors(H)
        binary(P, [0])
        b = flat(groupmat(P, 1, True))
        assert b not in byprojection
        byprojection[b] = key
        hist[k] += 1
        if k not in reps:
            reps[k] = audit(P)
    rows = []
    for k, n in sorted(hist.items()):
        s, mode = k
        r = reps[k]
        assert n == 168 and r["dimension"] == 1 + (mode == "none")
        rows.append(
            {"spare": s, "link": mode, "bases": directcount[k], "groups": n, **r}
        )
    summary = [
        len(hist),
        len(seen),
        sum(i["groups"] for i in rows if i["link"] == "none"),
        sum(i["groups"] * i["total"] for i in rows),
    ]
    assert summary == summarize([1, 0, 0, 0], 1) == [8, 1344, 1008, 160272]
    return {
        "bases": 20160,
        "pairs": 21,
        "accepted": directcount.total(),
        "projections": len(byprojection),
        "counts": summary,
        "connected": sum(i["groups"] * i["connected"] for i in rows),
        "orbits": rows,
    }
