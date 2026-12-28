"""Sharp next obstruction to ordinary pricing when seven bit positions do not fit."""

from collections import Counter
from itertools import combinations, combinations_with_replacement, product
from math import prod
from random import Random

import numpy as np

from ..fiftyfive.forced import SHAPES, params
from ..fiftyfour.wirealphabets import forms
from ..fiftyfour.wirecarry import corrected, letters
from ..fiftyfour.wirefive import bank
from ..fiftyfour.wireminimal import rank
from ..fiftyfour.wireprices import certificate
from ..fiftyfour.wireseven import groups

SHAPE = (2, 2, 2, 3, 3, 3)


def check_gap():
    # The upper envelopes of clique counts for each number of vertices plus edges.
    top = Counter()
    for a in range(5):
        pairs = list(combinations(range(a), 2))
        words = [D for i in range(a + 1) for D in combinations(range(a), i)]
        for bits in range(1 << len(pairs)):
            E = {q for i, q in enumerate(pairs) if bits >> i & 1}
            if any(
                (u, v) not in E for i, j in E for u, v in pairs if u <= i and v <= j
            ):
                continue
            c = [
                sum(
                    all(p in E for p in combinations(D, 2))
                    for D in words
                    if not D or D[-1] < j
                )
                for j in range(a + 1)
            ]
            for b, d in product(range(4), range(6)):
                for R in combinations_with_replacement(range(a + 1), b):
                    base = 1 + a + len(E) + b + sum(R) + d
                    first = c[a] + sum(c[x] for x in R)
                    for S in combinations_with_replacement(range(a + 1), d):
                        r = base + sum(S)
                        n = first + sum(c[x] for x in S)
                        top[r] = max(top[r], n)
                        for t in sorted(
                            (c[min(x, y)] for x in R for y in S), reverse=True
                        ):
                            n += t
                            r += 1
                            top[r] = max(top[r], n)
    assert sorted(top) == list(range(1, 67)) and top[66] == 384
    m = min(6 * r - top[r] for r in range(7, 54))
    assert m >= 17
    return {"envelope": [top[r] for r in range(1, 67)], "gap": m}


def check_shapes():
    small = []
    for n in (5, 6):
        for shape in combinations_with_replacement(range(2, 14), n):
            v = sum(shape) - n
            if v > 16 or not any(
                len(shape) >= len(q)
                and all(j >= k for j, k in zip(reversed(shape), reversed(q)))
                for q in SHAPES
            ):
                continue
            r, a, m = params([u - 1 for u in shape])
            if m >= 18 and v <= r - m <= 16:
                small.append([shape, r, a, m])
    assert [q for q in small if q[1] - q[3] < 16] == [[(2, 2, 2, 2, 4, 6), 66, 5, 54]]
    return small


def kernel(M):
    A = M.copy()
    H = np.eye(A.shape[1], dtype=int)
    for i in range(A.shape[0]):
        nz = np.flatnonzero(A[i])
        if not len(nz):
            continue
        j = nz[0]
        t = A[i] * pow(int(A[i, j]), -1, 7) % 7
        H = (H - np.outer(H[:, j], t)) % 7
        A = (A - np.outer(A[:, j], t)) % 7
    V = H[:, H.any(0)]
    assert not (M @ V % 7).any()
    return V


def shift(X, a, b):
    return sum(np.array(t)[row] for row, t in zip(X.T, a, strict=True)) - b


def cases():
    X, A = bank(SHAPE)
    lengths = []
    hits = []
    count = 0
    for a in forms(SHAPE):
        z = shift(X, a, 0)
        for b in range(7):
            count += 1
            keep = z % 7 == b
            w = (z[keep] - b) // 7
            M = A[:, keep]
            K = kernel(M)
            if not (w @ K % 7).any():
                continue
            k = K.shape[1]
            assert k <= 2 and rank(M) + k == len(w)
            R = np.array(list(product(range(7), repeat=k))) @ K.T % 7
            R = R[(R @ w) % 7 == 1]
            n = np.count_nonzero(R, 1)
            assert min(n) >= 18
            lengths.append([a, b, len(w), k, sorted(n.tolist())])
            for t in R[n == 18]:
                cols = np.flatnonzero(keep)[t != 0]
                U = A[:10, cols]
                assert rank(U) == 9 and rank(A[:, cols]) == 17
                assert all(
                    rank(U[:, row != j]) == 8 for row in X[cols].T for j in set(row)
                )
                hits.append(
                    {
                        "coeff": a,
                        "offset": b,
                        "words": cols.tolist(),
                        "weights": t[t != 0].tolist(),
                    }
                )
    assert len(hits) == 3
    return {"tests": count, "profiles": lengths, "hits": hits}


def witness(hit):
    Y = bank(SHAPE)[0][hit["words"]]
    X, A = bank((*SHAPE[:-1], 4))
    a = (*hit["coeff"][:-1], (*hit["coeff"][-1], 0))
    g = shift(X, a, hit["offset"])
    S = [np.ravel_multi_index(tuple(w), (*SHAPE[:-1], 4)).item() for w in Y]
    assert len(S) == 18 and rank(A[:, S]) == 17 and not (g[S] % 7).any()
    assert (
        not (A[:, S] @ hit["weights"] % 7).any() and g[S] // 7 @ hit["weights"] % 7 == 1
    )
    for i in np.flatnonzero(g % 7 == 0).tolist():
        T = S + [i]
        if i not in S and rank(np.vstack([A[:, T], g[T] // 7])) == len(T):
            S = T
        if len(S) == 33:
            break
    assert len(S) == 33 and rank(A[:, S]) == 32 and (7 * g[S] == 49 * (g[S] // 7)).all()
    return {
        "coeff": a,
        "offset": hit["offset"],
        "last": S,
        "lift": corrected(np.vstack([A[:, S], g[S] // 7]), 6),
    }


def batches(t, last, rng):
    X, A = bank(t)
    rem = sorted(set(range(len(X))) - set(last))
    for j in range(1, 2001):
        rng.shuffle(rem)
        B = [rem[i : i + len(A)] for i in range(0, len(rem), len(A))]
        if all(rank(A[:, q]) == len(q) for q in B):
            break
    else:
        raise ArithmeticError(t)
    assert sorted([i for q in B for i in q] + last) == list(range(prod(t)))
    return {
        "shape": t,
        "batches": B,
        "checks": [corrected(A[:, q], 6) for q in B],
        "trials": j,
    }


def run(times, inputs):
    result = cases()
    physical = witness(result["hits"][0])
    P, Q, R = (2, 2, 2), (3, 3), (4, 2)
    rng = Random(705618)
    main = batches((*SHAPE[:-1], 4), physical["last"], rng)
    other = batches((*SHAPE[:-1], 2), [], rng)
    price = certificate([groups(t) for t in (P, P, P, Q, Q, R)], 2)
    assert price["first"]["loads"] == [51] * 5 + [33]
    return {
        "classification": result,
        "deficits": check_shapes(),
        "exception": check_gap(),
        "physical": physical,
        "ordinary": [main, other],
        "levels": letters((P, Q, R)),
        "price": price,
    }
