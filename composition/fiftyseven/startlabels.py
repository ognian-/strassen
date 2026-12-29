"""Share selected starts before buying a new lag, at the index-eight and 21 failures."""

from collections import defaultdict
from itertools import combinations
from math import gcd

import numpy as np
from sympy import ZZ, Matrix
from sympy.matrices.normalforms import smith_normal_decomp

from ..fiftysix._oriented import hnf, record, rotate
from ..fiftysix.lagjoint import group, pair
from ..fortyseven.common import get, past
from .contact import board

REQUIRES = ("contact",)


def marking(n, needs, t):
    """Minimum fixed binary start tags, correct after t-1 reported losses."""
    if any(x.bit_count() < t for x in needs):
        return None
    tests = sorted(needs, key=lambda x: (x.bit_count(), x))
    hardest = []
    for a in tests:
        if all(a & b != b for b in hardest):
            hardest.append(a)
    for k in range(n + 1):
        solutions = []
        for F in combinations(range(n), k):
            choice = sum(1 << j for j in F)
            if all((choice & z).bit_count() >= t for z in hardest):
                solutions.append(choice)
        if solutions:
            return [k, len(solutions), solutions[0], hardest]
    raise AssertionError("uncovered obligation")


def rights(masks, old, new, remember, n):
    """Old joint histogram, aligned new bit stream, paid binary old labels."""
    L = {int(a): i for i, a in enumerate(masks)}
    buckets = defaultdict(dict)
    for mask in L:
        slots = [L[rotate(mask, n, j)] for j in range(n)]
        store = sum(int(remember[i]) << j for j, i in enumerate(slots))
        arrival = sum(int(new[i]) << j for j, i in enumerate(slots))
        history = tuple(sorted(int(old[i]) for i in slots))
        target = (store & arrival).bit_count()
        buckets[history, arrival][store] = (target, mask)
    problems = {}
    for pool in buckets.values():
        for (u, (a, x)), (v, (b, y)) in combinations(pool.items(), 2):
            if a != b:
                problems.setdefault(u ^ v, [x, y, a, b])
    one, two = (marking(n, problems, k) for k in (1, 2))
    return {
        "groups": len(buckets),
        "conflicts": len(problems),
        "first": one,
        "loss": two,
        "examples": [[z, *problems[z]] for z in one[-1]],
    }


def new_word(A, L, u, old, k, t, cap, v, D):
    # All earlier bits of old measurements can be obtained by truncation.
    a, b = np.minimum(L[:, [j - 1 for j in old]], k).T
    c = np.minimum(L[:, u - 1], cap)
    keep = a * 32 + b if t == 0 else (a if t == 1 else b)
    labels, rows = group(A, keep * 32 + c)
    vals = (rows @ v) % D
    controls = []
    for z, q in zip(labels, vals, strict=True):
        if gcd(int(q), D) == 1:
            controls.append([int(z // 32), int(z % 32), int(q)])
    return controls, keep, c


def prices(m, old, cap, D):
    masks, A, L = board(m)
    _, rows = pair(A, L, *old, cap)
    H = hnf(rows)
    K = hnf(A[masks < 1 << (cap - 3)])
    r = H.rows
    assert record(rows) == [r, [D]] and K.rows == r
    J = list(H.rref()[1])
    U = H[:, J].inv() * D
    B = K[:, J] * U
    assert all(t.is_Integer for t in B)
    # A cyclic composite quotient need not have an individual inverse
    # column of full order. Combine characters before lifting to the board.
    z = Matrix.zeros(r, 1)
    for i in range(r):
        best = min(range(D), key=lambda q: gcd(D, *map(int, z + q * B[:, i])))
        z += best * B[:, i]
        if gcd(D, *map(int, z)) == 1:
            break
    assert gcd(D, *map(int, z)) == 1
    diag, left, right = smith_normal_decomp(K, domain=ZZ)
    assert all(abs(diag[j, j]) == 1 for j in range(r))
    w = right * diag.T * left * z
    assert K * w == z
    v = np.array(w, dtype=np.int64).ravel()
    v = (v + D // 2) % D - D // 2
    assert not np.any(rows @ v % D) and any(
        int(q) % D for q in np.asarray(K, dtype=np.int64) @ v
    )
    found = []
    for t in (0, 1, 2):
        offers = []
        for u in range(1, cap - 3):
            if u in old:
                continue
            for n in range(u + 4, cap + 1):
                ok, *_ = new_word(A, L, u, old, cap, t, n, v, D)
                if ok:
                    offers.append([n, u, ok])
                    break
        if not offers:
            found.append(None)
            continue
        n, u, ok = min(offers)
        label, arrival, q = ok[0]
        _, a, b = new_word(A, L, u, old, cap, t, n, v, D)
        active = a == label
        response = active & (b == arrival)
        z = A[response].sum(axis=0)
        assert int(z @ v) % D == q and hnf(np.vstack([rows, z])) == K
        X, Y = np.minimum(L[:, [j - 1 for j in old]], cap).T
        status = rights(masks, X * 32 + Y, b == arrival, active, 2 * m)
        found.append(
            {
                "options": sorted(offers),
                "bin": [n, u, label, arrival],
                "row": z.tolist(),
                "proof": status,
            }
        )
    return {"functional": v.tolist(), "choices": found}


def first_price(m, levels):
    _, A, L = board(m)
    d = A.shape[1]
    result = []
    k = levels["first"] + 3
    for i, j, r, D in levels["pairs"][str(k - 3)]["entries"]:
        if r != d or D:
            continue
        # At least one coordinate must attain the first complete window.
        prices = []
        for x, y in ((i, j), (j, i)):
            for a in range(y + 4, k + 1):
                _, Y = group(
                    A, np.minimum(L[:, x - 1], k) * 32 + np.minimum(L[:, y - 1], a)
                )
                if record(Y) == [d, []]:
                    prices.append([k + a, x, y, a])
                    break
        result.append(min(prices))
    return sorted(result)


def run(times, inputs):
    levels = get("contact", inputs)["16"]
    p = prices(7, (2, 8), 15, 21)
    # Truncate lag two in the earlier bin separately.
    previous = past(56, "radiallag")["14"]["mixed"]["2/8"]
    assert previous["index"] == 21
    m, A, L = board(7)
    a, b = np.minimum(L[:, [1, 7]], 15).T
    z = rights(m, a * 32 + b, L[:, 0] == 4, L[:, 1] == 10, 14)
    assert (
        gcd(21, int(A[(L[:, 1] == 10) & (L[:, 0] == 4)].sum(axis=0) @ p["functional"]))
        == 1
    )
    return {
        "fifteen": p,
        "prior": z,
        "earlier": prices(8, (1, 2), 15, 8),
        "unequal": first_price(8, levels),
    }
