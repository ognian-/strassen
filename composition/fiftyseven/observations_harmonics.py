"""Hidden-phase bijections and directed costs after the three-point star."""

from functools import reduce
from itertools import combinations
from operator import xor

import numpy as np

from ..fiftysix.axischarge import changed, characters, lift
from ..fiftysix.commonorbit import directed, signvec, support, transfers
from ..fortyseven.common import past


def common():
    # A marked 32-cell block for residues 4,9,10. Two quadratic orientations.
    Q = set(range(32))
    F = {x for x in Q if (x % 4 == 3) ^ (x >= 16)}
    G = {x for x in Q if ((x >> 2) % 4 == 3) ^ (x >= 16)}
    A = F ^ G
    B = {0, 1, 2, 4, 5, 15, 16, 17, 20, 24}
    assert not B & A
    lab = [4 if x in A else 9 if x in B else 10 for x in range(32)] + [
        (0, 1, 2, 3, 8, 7, 6, 5)[x % 8] for x in range(96)
    ]
    neg = [int(x in F) for x in range(32)] + [x >> 4 & 1 for x in range(96)]
    order = [-1] * 128
    for j in range(128):
        i = next(
            i
            for i in range(128)
            if order[i] == -1 and i % 64 % 11 == lab[j] and i // 64 == neg[j]
        )
        order[i] = j
    assert all(
        not reduce(xor, (order[i] for i in range(128) if i % 64 % 11 == r))
        for r in range(11)
    )
    archive = {}
    cases = transfers()
    for name, K in list(cases.items())[:2]:
        rows = []
        for i, w in K.items():
            for j in range(11):
                h = signvec(w, j, 64)
                a, b = support(h), changed(h, order)
                assert a > b
                rows.append([i, j, a, b])
        archive[name] = rows
    K = cases["labels"]
    W = characters(128)
    old = [(j, i, signvec(w, j, 64)) for j in range(42) for i, w in K.items()]
    T = np.array([h + [-x for x in h] for j, i, h in old], dtype=np.int16)
    initial = np.count_nonzero(T @ W, axis=1)
    records = []
    for j, *_, order0 in past(56, "commonorbit")["cycled"]:
        final = np.count_nonzero(T @ W[order0], axis=1)
        approved = np.flatnonzero(
            np.all((final < initial).reshape(42, 8), axis=1)
        ).tolist()
        assert j in approved
        records.append([j, directed(order0), approved])
    return {
        "digits": archive,
        "address": order,
        "charges": directed(order),
        "exchange": records,
    }


def second():
    # Every projected four-singleton survivor, allowing even non-axial planes.
    W = characters(64)
    planes = np.array(
        [
            [x, y, z, x ^ y ^ z]
            for x, y, z in combinations(range(64), 3)
            if x ^ y ^ z > z
        ]
    )
    triples = [[] for _ in range(2)]
    for p in combinations(range(64), 3):
        e = sum((x ^ y).bit_count() == 1 for x, y in combinations(p, 2))
        if e < 2:
            triples[e].append(p)
    T = [np.array(p) for p in triples]
    out = []
    families = transfers()
    for name, m, rows in past(56, "axischarge"):
        if m != 64:
            continue
        K = families[name]
        for i, j, odd, _, _, one, two, *_ in rows:
            if not odd or two:
                continue
            h = signvec(K[i], j, 64)
            A = W * np.array(h, dtype=np.int16)[:, None]
            z = A.sum(0, dtype=np.int16)
            bound = (
                int(
                    np.count_nonzero(z - A[planes].sum(1, dtype=np.int16), axis=1).min()
                )
                + 16
            )
            assert bound >= one[1]
            prices = []
            for e in (1, 0):
                a = np.count_nonzero(z - 2 * A[T[e]].sum(1, dtype=np.int16), axis=1)
                P = T[e][a.argmin()].tolist()
                cost = directed(lift(64, set(P)))
                assert cost[0] == 968 - 8 * e
                assert changed(h, lift(64, set(P))) == a.min()
                prices.append([int(a.min()), P, cost])
                if a.min() < one[1]:
                    break
            out.append([name, i, j, one[1], bound, prices])
    return out


def products():
    # Extremal unequal prices under a common non-adaptive binary book.
    balls = [[i for i in range(16) if (i ^ v).bit_count() <= 1] for v in range(16)]
    # Uniform mass d on each word plus the original radius-one book.
    code = [0, 4, 3, 11, 7, 12]
    out = []
    for d in (1, 2, 3, 6):
        w = [d + int(i in code) for i in range(16)]
        val = [sum(w[i] for i in ball) for ball in balls]
        assert max(val) == 5 * d + 3
        out.append([w, val])
    return out
