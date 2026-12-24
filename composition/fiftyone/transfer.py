"""Cycle obstructions with stabilizers, kernel probes and retained sets."""

from collections import Counter
from itertools import combinations, product
from math import gcd

import sympy as sp


def cycles():
    # Use the smallest proper period as reference against two largest periods.
    rows = []
    for q in (4, 6, 8, 12, 16, 24, 36):
        div = [d for d in range(2, q) if q % d == 0]
        if not div:
            continue
        periods = [div[0], div[-1], div[-1]]
        counts = Counter()
        first = None
        for a, b, c in product(*map(range, periods)):
            A, B, C = [
                {x for x in range(q) if x % d == v} for d, v in zip(periods, (a, b, c))
            ]
            fixed = bool(A & B and A & C)
            valid = bool(A & B & C)
            assert valid == all(
                (x - y) % gcd(m, n) == 0
                for (x, m), (y, n) in combinations(zip((a, b, c), periods), 2)
            )
            counts[fixed, valid] += 1
            if fixed and not valid and not first:
                first = [a, b, c]
        rows.append([q, periods, sorted(counts.items()), first])
    return rows


def kernel():
    # Six Gram readings for the three equal loops. Which determine the
    # whole first-order normal block modulo all tangent perturbations?
    q = sp.Matrix([[1, 0], [0, 1], [-1, -1]])
    E = list(combinations(range(3), 2)) + [(i, i) for i in range(3)]

    def val(i, j):
        J = sp.zeros(3)
        J[i, j] = J[j, i] = 1
        H = q.T * J * q
        return [H[0, 0], H[0, 1], H[1, 1]]

    R = sp.Matrix([val(i, j) for i, j in E]).T
    G = sp.eye(6).tolist() + R.tolist()

    def probe(z):
        i, j = z
        v = q.row(i) - q.row(j)
        return list((v.T * v).reshape(1, 4))[:2] + [(v.T * v)[1, 1]]

    C = sp.Matrix([probe(z) for z in E[:3]])
    assert C.det() != 0
    H = sp.Matrix(G)
    minimal = []
    for n in range(7):
        for P in combinations(range(9), n):
            if any(set(z) <= set(P) for z in minimal):
                continue
            if sp.Matrix([G[i] for i in P] + R.tolist()).rank() == H[list(P), :].rank():
                minimal.append(P)
    return {
        "order": E,
        "corner": R.tolist(),
        "menus": minimal,
        "polarization": int(C.det()),
    }


def stock():
    # A client is allowed any filler except its own address. Sites common
    # to all selected clients must still form an actual installation.
    rows = []
    for k in (1, 2, 4, 8):
        for n in range(k + 1, k + 7):
            block = tuple(range(n - k + 1))
            for j in block:
                assert len(set(range(n)) - (set(block) - {j})) == k
            assert len(set(range(n)) - set(block)) == k - 1
            rows.append([k, n, len(block)])
    return rows


def run(times, inputs):
    z = kernel()
    z["corner"] = [list(map(int, r)) for r in z["corner"]]
    return {"cycles": cycles(), "kernel": z, "stock": stock()}
