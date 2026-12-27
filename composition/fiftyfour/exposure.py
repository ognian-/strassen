"""Ternary signs on all 160,272 one-deletion lists on four blocks."""

from collections import Counter
from itertools import combinations

import numpy as np

from ..fiftythree._pairing import integral_basis
from ..fiftythree.rigidboxes import evaluation
from ..fortyseven.common import get
from ._editframes import binary_rank, exact, flat, groupmat, vector
from ._heights import eliminate, equations, projected
from ._paired import factors
from ._veronese import serialize
from .fourteen import commutant
from .intact import individual


def solve(P, T):
    n, cells, variables, rows = equations(P)
    D, c = eliminate(n, rows)
    if c is not None:
        z = 0
        for i in c:
            z ^= rows[i]
        assert z == 1 << n
        return (
            "parity",
            None,
            {"conflict": [list(a) for i, a in enumerate(cells) if i in c]},
        )
    v, k, j = projected(n, D, cells)
    stats = {"free": n - len(D), "effective": k, "index": j}
    if v is None:
        return "exact", None, stats
    Q = []
    for term, S in zip(P, variables, strict=True):
        row = []
        for a, b in zip(term, S, strict=True):
            L = np.zeros_like(a)
            for i, z in b:
                L[i] = (-1) ** ((z & v).bit_count() % 2)
            row.append(L)
        Q.append(tuple(row))
    assert factors(P) == factors(Q)
    assert np.array_equal(evaluation(Q), T)
    return "one", Q, stats


def intact_bases():
    # Up to permutations of the intact physical coordinates.
    for a in combinations(range(1, 8), 3):
        q = np.array([vector(i, 3) for i in a]).T
        if binary_rank(q) != 3:
            continue
        X = np.eye(4, dtype=int)
        Y = X.copy()
        X[1:, 1:], Y[1:, 1:] = integral_basis(q)
        A = np.kron(np.eye(2, dtype=int), X.T) % 2
        B = np.kron(np.eye(2, dtype=int), Y) % 2
        yield A, B


def allframes(rows):
    for row in rows:
        L = [tuple(map(np.array, q)) for q in row["products"]]
        for A, B in intact_bases():
            yield row, [(s, B @ b % 2, A @ w % 2) for s, b, w in L]


def run(times, inputs):
    # First test the list obtained by reduction of the coupled integer orbit.
    ref = get("fourteen", inputs)["edited"]
    U = [tuple(np.array(z) % 2 for z in q) for q in ref["factors"]]
    T = exact(4, [1])
    status, Z, eff = solve(U, T)
    assert status == "one" and commutant(Z, "binary")[1] == 1
    sample = {
        "status": status,
        "stats": eff,
        "products": serialize(Z),
        "rational": commutant(Z, "rational"),
    }
    T = exact(4, [0])
    rows = get("intact", inputs)["orbits"]
    hist = {(r["spare"], r["link"]): Counter() for r in rows}
    keys = set()
    negative = {}
    degrees = Counter()
    for r, P in allframes(rows):
        h = r["spare"], r["link"]
        b = flat(groupmat(P))
        assert b not in keys
        keys.add(b)
        for F in individual(P):
            C = [(vector(s, 4), vector(n, 8), vector(w, 8)) for s, n, w in F]
            status, V, d = solve(C, T)
            hist[h][status] += 6
            if V is not None:
                degrees[d["free"], d["effective"]] += 6
            else:
                code = h[1] + "/" + status
                if code not in negative:
                    negative[code] = {"binary": F, **d}
    assert len(keys) == 224
    assert all(
        hist[r["spare"], r["link"]].total() == r["groups"] * r["total"] for r in rows
    )
    return {
        "first": sample,
        "representatives": len(keys),
        "by_orbit": [[s, mode, dict(c)] for (s, mode), c in hist.items()],
        "success_dims": [[*k, v] for k, v in sorted(degrees.items())],
        "failures": negative,
    }
