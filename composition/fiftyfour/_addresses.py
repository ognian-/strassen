"""Middle subsets in the integral basis of signed noncrossing products."""

import json
from functools import cache
from itertools import combinations, permutations
from math import comb, prod
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix

from .. import planar_pilot as planar
from ..liv_pilot import bridge, cycles


@cache
def panel(p):
    def chords(tree):
        v = planar.matching(planar.dyck(tree))
        return [(i, j) for i, j in enumerate(v) if i < j]

    matchings = [chords(t) for t in planar.trees(p)]
    H = np.zeros((1 << (2 * p), len(matchings)), dtype=np.int64)
    for j, m in enumerate(matchings):
        for x, v in cycles.products(m).items():
            H[x, j] = v
    masks = np.flatnonzero(H.any(axis=1))
    assert len(masks) == comb(2 * p, p)
    assert np.array_equal(H[masks[::-1]], (-1) ** p * H[masks])
    return matchings, H, masks


def cuts(p):
    """Integer pivots at every exact distance from a fixed half."""
    matchings, H, masks = panel(p)
    d = len(matchings)
    full = (1 << (2 * p)) - 1
    half = (1 << p) - 1
    columns = [[] for _ in range(p // 2 + 1)]
    for i, m in enumerate(matchings):
        a, b = 0, 0
        for u, v in m:
            if v < p:
                a |= 1 << v
            if u >= p:
                b |= 1 << (2 * p - 1 - u)
        assert a.bit_count() == b.bit_count()
        columns[a.bit_count()].append((a, b, i))
    answer = []
    bound = (d + p - 1) // p
    cum = 0
    for j, g in enumerate(columns):
        h = comb(p, j) - (comb(p, j - 1) if j else 0)
        assert len(g) == h * h
        s = sorted(g)
        addrs = []
        for a, b, i in s:
            mask = half ^ a
            for k in range(p):
                if b >> k & 1:
                    mask |= 1 << (2 * p - 1 - k)
            addrs.append(mask)
        assert len(set(addrs)) == h * h
        idx = [i for a, b, i in s]
        V = H[np.ix_(addrs, idx)]
        assert not np.tril(V, -1).any() and np.abs(np.diag(V)).min() == 1
        for x in map(int, masks):
            if min((x & half).bit_count(), ((x ^ full) & half).bit_count()) < j:
                assert not H[x, idx].any()
        cum += h * h
        slots = max(0, p - 1 - 2 * j)
        charge = 0 if cum == d else (d - cum + slots - 1) // slots
        bound = max(bound, charge)
        answer.append([j, h, cum, slots, charge])
    assert cum == d
    return answer, bound


def permute(order, batch):
    Q = list(order)
    for x in batch:
        j = int(x, 16)
        assert 0 <= j < len(Q) - 1
        Q[j], Q[j + 1] = Q[j + 1], Q[j]
    return Q


def observe(order):
    p = len(order) // 2
    return [sum(1 << j for j in order[i + 1 : i + p + 1]) for i in range(p)]


def route(p, code, extra=False):
    """Positive p-windows starting at 1,...,p. Keep changed roots."""
    order = list(range(2 * p))
    orders = [order]
    V = observe(order)
    addresses = V.copy()
    for b in code.split(".") if code else []:
        assert b
        order = permute(order, b)
        nxt = observe(order)
        diff = [j for j in range(p) if nxt[j] != V[j]]
        assert diff == sorted(int(z, 16) % p for z in b)
        addresses.extend(nxt[j] for j in diff)
        orders.append(order)
        V = nxt
    assert len(addresses) == panel(p)[1].shape[1] + int(extra)
    return orders, addresses


@cache
def offsets(p):
    exact = bridge.physical(p)
    X = np.zeros(1 << (2 * p), np.int64)
    for m, v in exact.items():
        X[m] = v
    return X


def physical(p, orders):
    """Direct aggregate of the positive starts for every rotated order."""
    _, H, masks = panel(p)
    X = offsets(p)
    full = (1 << (2 * p)) - 1
    U = csr_matrix(H[masks].T)
    Q = (masks[:, None] >> np.arange(2 * p)) & 1
    count = 0
    # A product column has exactly 2^p terms of absolute value one.
    assert (1 << p) * int(np.abs(X).max()) < 2**62
    for j in range(0, len(orders), 12):
        batch = []
        goals = []
        for a in orders[j : j + 12]:
            for i in range(2 * p):
                reading = a[i:] + a[:i]
                batch.append([1 << reading.index(x) for x in range(2 * p)])
                goals.append(sum(1 << k for k in reading[p:]))
                count += 1
        addresses = np.asarray(batch, dtype=np.int64) @ Q.T
        assert addresses.max() < full and addresses.min() > 0
        assert np.array_equal((U @ X[addresses].T).T, 4 ** (p - 1) * H[goals])
    return count


def determinant_mod(A, p):
    """Only field arithmetic. Used to recover the sign of a unit."""
    X = A.copy() % p
    d = 1
    for j in range(len(X)):
        s = np.flatnonzero(X[j:, j])
        if not len(s):
            return 0
        i = int(s[0]) + j
        if i != j:
            X[[i, j]] = X[[j, i]]
            d = -d
        u = int(X[j, j])
        d = d * u % p
        z = X[j + 1 :, j : j + 1] * pow(u, -1, p)
        X[j + 1 :, j:] = (X[j + 1 :, j:] - z * X[j, j:]) % p
    return d


def inverse(p, address, scale=1):
    _, H, _masks = panel(p)
    M = H[address]
    n = len(address)
    assert M.shape == (n, n)
    # A floating solve proposes a matrix. Both integer products certify it.
    X = np.linalg.inv(M) * scale
    assert np.isfinite(X).all() and np.abs(X).max() < 2**45
    A = np.rint(X).astype(np.int64)
    assert int(np.abs(A).max()) * n < 2**62
    eye = scale * np.eye(n, dtype=np.int64)
    assert np.array_equal(csr_matrix(M) @ A, eye)
    assert np.array_equal(csr_matrix(M.T) @ A.T, eye)
    assert np.gcd.reduce(np.abs(A).ravel(), initial=scale) == 1
    R = csr_matrix(H) @ A
    assert np.array_equal(R[address], eye)
    return R, A


def menu(p, kind):
    data = json.loads(Path(__file__).with_name("_orders.json").read_text())
    if kind == "odd":
        return data[kind]
    if p <= 4:
        return {
            "open": {2: "", 3: "34", 4: "54.3465.2134"},
            "frozen": {2: "", 3: "34", 4: "5.102.456.456"},
            "extra": {3: "4.3", 4: "56.2.1023.243"},
        }[kind][p]
    if p == 5 and kind == "open":
        x = bridge.ROUTES[5]
        return ".".join(x[j : j + 5] for j in range(0, len(x), 5))
    return data[kind][str(p)]


def bound(p, R):
    masks = panel(p)[2]
    h = np.abs(R).sum(axis=1)
    a = int(h.argmax())
    assert a in masks
    pos = R.max(axis=1) > 0
    neg = R.min(axis=1) < 0
    return {
        "factor": int(h[a]),
        "address": a,
        "coefficient": int(np.abs(R).max()),
        "mixed": int(np.count_nonzero(pos & neg)),
    }


def small_minors():
    _, H, m = panel(3)
    J = H[m[: len(m) // 2]].tolist()
    terms = [
        (t, (-1) ** sum(i > j for i, j in combinations(t, 2)))
        for t in permutations(range(5))
    ]
    d = [
        abs(sum(s * prod(q[i][j] for i, j in enumerate(t)) for t, s in terms))
        for q in combinations(J, 5)
    ]
    assert set(d) == {0, 1}
    return [d.count(0), d.count(1)]
