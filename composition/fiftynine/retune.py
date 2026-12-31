"""Price all calendar decisions when one or two failure messages are allowed."""

import numpy as np

from ._conceal import price
from ._units import pack, population
from .shortmark import candidates, histories
from .together import masks


def set_up():
    points = population()
    codes = pack()
    X = np.array([[codes[v] for v in x] for x in points], np.int64)
    L, R = histories(points)
    return X, L, R


def compare(P, Q, L, R):
    H = (P[L] != Q[R]) @ (1 << np.arange(30))
    keep = H < 0
    for m in masks():
        keep |= H & m == m
    if keep.all():
        return None
    r = int(np.argmin(keep))
    missing = []
    for m in masks():
        b = m & ~int(H[r])
        missing.append((b & -b).bit_length() - 1)
    return r, sorted(set(missing))


def cut(rule, X, L, R):
    i, j, r, D = rule
    left = X[L[r, D]]
    right = X[R[r, D]]
    if i:
        left[:, i - 1] = 0
    if j:
        right[:, j - 1] = 0
    return left - right


def evaluate(X, L, R, w, k, goal=compare):
    b = [0, *[j + 1 for j, u in enumerate(w) if u]]
    P = X @ w
    Y = [P] + [P - X[:, j] * w[j] for j in range(8)]
    blocked = []
    proof = []
    for i, j in [*((j, j) for j in b), *((i, j) for i in b for j in b if i != j)]:
        out = goal(Y[i], Y[j], L, R)
        if out is None:
            continue
        r, D = out
        proof.append([i, j, r, D])
        blocked.append([i, j, r])
        partition = price(blocked)
        if partition is None or len(partition) > k:
            if i == j:
                proof = proof[-1:]
            return None, proof
    # Intact law stands in for every zero-weight deletion.
    bins = price(blocked)
    selected = [[u for u in group if u in b] for group in bins]
    ans = next(c for c in selected if 0 in c)
    ans.extend(j for j in range(9) if j not in b)
    return [sorted(c) for c in selected if c], proof


def solve(X, L, R, low, k, start, goal=compare):
    learned = []
    rules = []
    records = []
    for s in range(start, 23):
        V = np.array(list(candidates(s, low)), dtype=np.int64)
        n = len(V)
        j = 0
        while len(V):
            if j < len(rules):
                V = V[(V @ rules[j].T != 0).any(axis=1)]
                j += 1
                continue
            bins, proof = evaluate(X, L, R, V[0], k, goal)
            if bins:
                return {
                    "low": low,
                    "names": k,
                    "previous": records,
                    "cost": s,
                    "weight": V[0].tolist(),
                    "partition": bins,
                    "proof": learned,
                }
            D = np.vstack([cut(q, X, L, R) for q in proof])
            D = D[np.any(D != 0, axis=1)]
            assert len(D) and not (D @ V[0]).any()
            rules.append(D)
            learned.append(proof)
        records.append([s, n, len(rules)])
    raise ValueError("unclosed at 22")


def run(times=None, inputs=None):
    board = set_up()
    return [
        solve(*board, low, k, 11 if not low else 16) for low in range(2) for k in (1, 2)
    ]
