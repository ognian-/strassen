"""Integer proof trees for physical records in the reflection-odd coordinates."""

import highspy as hi
import numpy as np
from sympy import Matrix


def inequalities(A):
    """Integer annihilator, with a unit block on the non-pivot rows."""
    n, d = A.shape
    # In diagram order each column's first supported row is a unit.
    # Rotation and reflection only repeat these rows up to a sign.
    chosen = []
    for j in range(d):
        o = next(
            i
            for i, row in enumerate(A)
            if abs(row[j]) == 1 and not np.any(row[j + 1 :])
        )
        chosen.append(o)
    inv = np.array(Matrix(A[chosen]).inv().tolist(), dtype=np.int64)
    assert np.array_equal(inv @ A[chosen], np.eye(d, dtype=int))
    remaining = [i for i in range(n) if i not in chosen]
    C = np.eye(n, dtype=np.int64)[remaining]
    C[:, chosen] = -A[remaining] @ inv
    assert not np.any(C @ A)
    return chosen, inv, C


def prepare(r, D, C):
    n = len(r)
    eye = np.eye(n)
    zero = np.zeros_like(C)
    # Piecewise linear interpolation between consecutive attainable integers.
    system = np.vstack(
        [
            np.column_stack([C, zero]),
            np.column_stack([eye, eye]),
            np.column_stack([-eye, eye]),
            np.column_stack([np.diag(D - 2 * r), D * eye]),
        ]
    )
    lo = np.r_[np.zeros(len(C) + 2 * n), 2 * r * (D - r)]
    up = np.r_[np.zeros(len(C)), np.full(3 * n, hi.kHighsInf)]
    h = hi.Highs()
    h.setOptionValue("output_flag", False)
    h.setOptionValue("threads", 1)
    h.setOptionValue("presolve", "off")
    h.setOptionValue("solver", "simplex")
    h.addVars(n * 2, np.full(2 * n, -hi.kHighsInf), np.full(2 * n, hi.kHighsInf))
    h.changeColsCost(n, np.arange(n, 2 * n, dtype=np.int32), np.ones(n))
    i, j = np.nonzero(system)
    starts = np.r_[0, np.cumsum(np.bincount(i))]
    h.addRows(len(system), lo, up, len(i), starts, j, system[i, j])
    return h


S = 1 << 23


def minimum(a, b, r, D, c):
    """Minimum of S abs(y) + c y on each given residue interval."""
    assert (
        int(max(abs(c))) * max(1, int(max(abs(a))), int(max(abs(b)))) * len(c) < 2**61
    )

    def f(y):
        return S * abs(y) + c * y

    candidates = [a, b, np.clip(r, a, b), np.clip(r - D, a, b)]
    return int(np.minimum.reduce([f(x) for x in candidates]).sum())


def search(A, v, D, cost, supply=None, *, limit=20000):
    """Find every vector at or below cost, or give a complete exclusion."""
    n = len(A)
    if supply is None:
        supply = np.full(n, cost)
    supply = np.minimum(supply, cost)
    r = A @ v % D
    a = -supply + (r + supply) % D
    b = supply - (supply - r) % D
    if np.any(a > b):
        return [], ["short", int(np.flatnonzero(a > b)[0])]
    J, B, C = inequalities(A)
    h = prepare(r, D, C)
    index = np.arange(n, dtype=np.int32)
    found = []
    visits = 0

    def visit(lo, up):
        nonlocal visits
        visits += 1
        if visits > limit:
            raise RuntimeError("tree limit")
        if minimum(lo, up, r, D, np.zeros(n, dtype=np.int64)) > S * cost:
            return []
        h.changeColsBounds(n, index, lo, up)
        h.run()
        status = h.getModelStatus()
        if status == hi.HighsModelStatus.kInfeasible:
            _, ok, ray = h.getDualRay()
            assert ok
            dual = ray[: len(C)]
            y = None
        else:
            assert status == hi.HighsModelStatus.kOptimal
            sol = h.getSolution()
            dual = np.array(sol.row_dual[: len(C)])
            y = np.array(sol.col_value[:n])
        for scale in (
            (1, -1) if y is not None else (cost + 1, -cost - 1, 4 * cost, -4 * cost)
        ):
            weights = np.rint(dual * (S * scale)).astype(np.int64)
            if minimum(lo, up, r, D, weights @ C) > cost * S:
                return " ".join(map(str, weights.tolist()))
        assert y is not None
        q = (y - lo) / D
        residual = abs(q - np.rint(q))
        i = int(np.argmax(residual))
        if residual[i] < 1e-6:
            u = B @ np.rint(y[J]).astype(int)
            assert not np.any((u - v) % D) and np.array_equal(
                A @ u, np.rint(y).astype(int)
            )
            assert abs(A @ u).sum() <= cost
            # At integral optima the rest of the box can still contain ties.
            # Split until the entire pivot vector is forced.
            i = next((k for k in J if lo[k] != up[k]), None)
            if i is None:
                found.append(u.tolist())
                return None
        sep = int(lo[i] + min(int(np.floor(q[i])), (up[i] - lo[i]) // D - 1) * D)
        sep = max(sep, int(lo[i]))
        assert lo[i] <= sep < up[i]
        l, rhs = up.copy(), lo.copy()
        l[i], rhs[i] = sep, sep + D
        return [i, sep, visit(lo, l), visit(rhs, up)]

    root = visit(a, b)
    return found, root


def certify(A, v, D, cost, proof, supply=None):
    """Check all simultaneous interval bounds without a solver or roundoff."""
    n = len(A)
    if supply is None:
        supply = np.full(n, cost)
    supply = np.minimum(supply, cost)
    r = A @ v % D
    a = -supply + (r + supply) % D
    b = supply - (supply - r) % D
    if proof and proof[0] == "short":
        assert a[proof[1]] > b[proof[1]]
        return [], [0, 0, 1]
    J, B, C = inequalities(A)
    assert len(C) > 4 and not np.any(a > b)
    out = []
    counts = [0, 0, 0]

    def check(lo, up, t):
        if t is None:
            assert np.array_equal(lo[J], up[J])
            x = B @ lo[J]
            y = A @ x
            assert np.all(y >= lo) and np.all(y <= up)
            assert not np.any((x - v) % D) and abs(y).sum() <= cost
            out.append(x.tolist())
            return
        if isinstance(t, str):
            t = list(map(int, t.split()))
            assert len(t) == len(C)
        if len(t) == 4:
            counts[0] += 1
            j, z, left, right = t
            assert 0 <= j < n and lo[j] <= z < up[j] and (z - lo[j]) % D == 0
            l, rhs = up.copy(), lo.copy()
            l[j], rhs[j] = z, z + D
            check(lo, l, left)
            check(rhs, up, right)
        else:
            assert len(t) in (0, len(C))
            counts[1 + int(not t)] += 1
            if t:
                assert max(map(abs, t)) * int(abs(C).max()) * len(t) < 2**61
                c = np.array(t, dtype=np.int64) @ C
            else:
                c = np.zeros(n, dtype=np.int64)
            assert minimum(lo, up, r, D, c) > cost * S

    check(a, b, proof)
    return out, counts
