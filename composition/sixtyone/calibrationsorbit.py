"""LXI. A sign and an exchange on five physical positions, then all lists."""

from collections import Counter
from functools import cache
from itertools import combinations, permutations, product

import numpy as np

from ..fiftyfour._compass import BOARDS, permitted, suffix_observe
from .calibrations import save

PAIRS = tuple(combinations(range(5), 2))
WINDOW = ((1 << 16) - 1) << 9
WEST = (1 << 16) - 1


def mask(S):
    return sum(1 << int(i) for i in S)


def labels(v):
    return tuple(i for i in range(v.bit_length()) if v >> i & 1)


def lists():
    # Project the public table at one concealed letter only.
    words = permitted(32, 0)
    out = set()
    for b in BOARDS:
        for i in (1, 2, 3):
            data = {}
            for w in words:
                p = w[:-1]
                obs = suffix_observe(b, p, w[-1:], i)
                data[p, obs] = data.get((p, obs), 0) | (1 << (w[-1] - 1))
            out.update(data.values())
    raw = sorted(out)
    assert len(raw) == 703
    demand = tuple(t for t in raw if not any(t != v and v & t == t for v in raw))
    assert len(demand) == 120
    assert all(WINDOW << i in demand for i in range(8)) and WINDOW >> 2 in demand
    assert all(any(v >> j & v >> (j + 16) & 1 for v in demand) for j in range(9, 16))
    return raw, demand


@cache
def columns(E):
    D = [
        [int(z in e) for z in range(5)] + [int(i == j) for j in range(4)]
        for i, e in enumerate((*E, tuple(range(5))))
    ]
    for i in range(5):
        row = next((k for k in range(i, 5) if D[k][i]), None)
        if row is None:
            return
        D[i], D[row] = D[row], D[i]
        D[i] = [x * D[i][i] % 3 for x in D[i]]
        for j in range(5):
            if j != i:
                D[j] = [(x - D[j][i] * y) % 3 for x, y in zip(D[j], D[i], strict=True)]
    return tuple(zip(*D, strict=True))[5:]


@cache
def orbits():
    c = Counter()
    for E in combinations(PAIRS, 4):
        if columns(E):
            g = min(
                tuple(sorted(tuple(sorted((p[i], p[j]))) for i, j in E))
                for p in permutations(range(5))
            )
            c[g] += 1
    assert len(c) == 3 and sum(c.values()) == 180
    return sorted(c.items())


def bases():
    for g, _ in orbits():
        yield from permutations(g)


def move(A, U):
    c = A
    for i, j in reversed(U):
        c = tuple(
            (-c[j] if k == i else -c[i] if k == j else c[k]) % 3 for k in range(5)
        )
    return c


def isolated(E, h):
    C = columns(E)
    return C + tuple(move(c, E[:h]) for c in C[:h])


def compression(X):
    for j in range(5):
        for s in (1, -1):
            C = tuple((*v, v[j] * s % 3) for v in X)
            if all(0 in v for v in C):
                yield C


def moving(E, h):
    # The current four assignments are the shifted prefix of A appended
    # after its original four assignments, followed by untouched letters.
    D = columns(E)

    def paths(A, R, i):
        if i == h:
            yield A
            return
        for S in (R, R + (E[i],)):
            for B in compression([move(c, S) for c in D]):
                if A[4:] != B[:i] or A[i + 1 : 4] != B[i + 1 :]:
                    continue
                if A[i] != B[i] and any(
                    (x + y) % 3 for x, y in zip(A[i], B[i], strict=True)
                ):
                    yield from paths(A + (B[i],), S, i + 1)

    for A in compression(D):
        yield from paths(A, (), 0)


def projections(v, T):
    w = labels(v)
    return tuple(sorted({mask(i for i, j in enumerate(w) if t >> j & 1) for t in T}))


def signatures(X):
    # Record all legal subsets. Bit v in the signature indicates that
    # each required letter in v can avoid each of the five erasures.
    # Position six, if present, represents a constant on five positions.
    k = len(X[0])
    r = len(X[0][0])
    W = np.array(
        [
            s
            for s in product(range(3), repeat=r)
            if s.count(0) >= r - 3 and next((z for z in s if z), 2) == 1
        ],
        dtype=np.int16,
    )
    C = np.array(X, dtype=np.int16).transpose(0, 2, 1)
    P = (W @ C % 3 != 0).astype(np.int16) @ (1 << np.arange(k, dtype=np.int16))
    U = (W[:, :5] == 0).astype(np.uint8) @ (1 << np.arange(5, dtype=np.uint8))
    M = np.zeros((len(X), 1 << k), np.uint8)
    np.bitwise_or.at(M, (np.arange(len(X))[:, None], P), U)
    bits = np.zeros((len(X), 1 << k), dtype=np.uint8)
    for v in range(1 << k):
        if v.bit_count() > r - 1:
            continue
        ok = np.ones(len(X), bool)
        for i in labels(v):
            idx = [j for j in range(1 << k) if v & j == 1 << i]
            ok &= np.bitwise_or.reduce(M[:, idx], axis=1) == 31
        bits[:, v] = ok
    return [
        int.from_bytes(b, "little")
        for b in np.packbits(bits, axis=1, bitorder="little")
    ]


def east(v):
    return v | ((v & WEST) << 16)


def feasible(T, h, sigs):
    out = []
    cap = 0
    for x in combinations(range(9, 25), 4):
        v = mask(x)
        if (v & WEST).bit_count() != h:
            continue
        if any((t & east(v)).bit_count() > 4 for t in T):
            continue
        cap += 1
        z = mask(projections(east(v), T))
        if any(s & z == z for s in sigs):
            out.append(v)
    return cap, out


def join(T, B):
    pairs = {
        x | y
        for x, y in combinations(B, 2)
        if not x & y and ((x | y) & WEST).bit_count() >= 3
    }
    links = {
        WINDOW ^ p
        for p in pairs
        if all((t & east(WINDOW ^ p)).bit_count() <= 8 for t in T)
    }
    mixed = []
    for a in sorted(links):
        for keep in combinations(labels(a & ~WEST), 4):
            q = a ^ mask(keep)
            v = east(q)
            if any((t & v).bit_count() > 5 for t in T):
                continue
            u = v
            for t in T:
                if (t & v).bit_count() == 5:
                    u &= t
            if u.bit_count() >= 4:
                mixed.append([q, a])
    return [[len(pairs), len(links), len(mixed), len({q for q, a in mixed})], mixed]


def west(T, g):
    # The departing letter is 23 or 24, always the last in this ordering.
    # Include the old letter itself and its reflection, as alternatives.
    G = labels(g)
    h = (g & WEST).bit_count()
    X = []
    for E in bases():
        A = isolated(E, h)
        X.extend([A + (A[3],), A + (move(A[3], E[3:]),)])
    S = signatures(X)
    attempts = []
    for j in (7, 8):
        v = east(g)
        H = labels(v) + (j,)
        R = sorted({mask(i for i, u in enumerate(H) if t >> u & 1) for t in T})
        z = mask(R)
        attempts.append([j, sum(s & z == z for s in S)])
    return [G, attempts]


def run():
    raw, T = lists()
    data = []
    for h in range(1, 5):
        sigs = signatures([isolated(E, h) for E in bases()])
        c, B = feasible(T, h, sigs)
        d, H = feasible([t for t in T if t.bit_count() >= 9], h, sigs)
        data.append([h, c, B, d, len(H)])
    assert not data[2][2] and not data[3][2]
    A, D = data[0][2], data[1][2]
    stage, mixed = join(T, A + D)
    Q = sorted({q for q, a in mixed})
    assert all((q & WEST).bit_count() == 3 for q in Q)
    moves = [a for E in bases() for a in moving(E, 3)]
    sz = signatures(moves)
    witness = []
    for q in Q:
        z = mask(projections(east(q), T))
        witness.append([q, sum(s & z == z for s in sz)])
    assert len(witness) == 12 and not any(k for _, k in witness)
    pure = [
        (x, y, z, WINDOW ^ x ^ y ^ z)
        for x, y, z in combinations(D, 3)
        if not ((x & y) | (y & z) | (x & z)) and WINDOW ^ x ^ y ^ z in A
    ]
    assert len(pure) == 3
    separate = set()
    joint = []
    for groups in pure:
        affected = [v for v in groups if v >> (23)]
        if len(affected) == 2:
            separate.update(affected)
        else:
            assert len(affected) == 1
            L = east(affected[0]) | (3 << 7)
            joint.append(
                [
                    labels(L),
                    sorted({labels(t & L) for t in T if (t & L).bit_count() >= 5}),
                ]
            )
    tests = [west(T, v) for v in sorted(separate)]
    assert all(not sum(r for _, r in checks) for G, checks in tests)
    assert len(joint) == 1 and len(joint[0][1]) == 2
    return {
        "raw": raw,
        "lists": T,
        "orbits": orbits(),
        "banks": data,
        "stage": stage,
        "mixed": sorted(mixed),
        "moving": [len(moves), witness],
        "pure": [[labels(v) for v in row] for row in pure],
        "west": tests,
        "joint": joint,
    }


if __name__ == "__main__":
    save(run())
