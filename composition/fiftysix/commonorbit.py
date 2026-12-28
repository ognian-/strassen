"""One physical address bijection per phase for all eight exchange histories."""

from collections import Counter, defaultdict
from functools import reduce
from itertools import combinations
from random import Random

from ..fortyseven.common import past


def transfers():
    programs = {}
    for s in ("01133454430", "01022313324"):
        programs[s] = {
            j: "".join(str((j >> int(v)) & 1) for v in s)
            for j in range(64)
            if j.bit_count() == 3
        }
    tape = [t for r in past(54, "balanced")["tape"] for t in r]
    assert len(tape) == 56
    labels = {}
    for i in range(1, 9):
        x, y = divmod(i, 3)
        w = ""
        for t in tape:
            if abs(t) == 1:
                d = y
                x = (x - t * y) % 3
            else:
                d = x
                y = (y - t // 2 * x) % 3
            if d:
                w += str(d - 1)
        assert len(w) == 42 and 3 * x + y == i
        labels[i] = w
    assert all(
        int(labels[i], 2) + int(labels[j], 2) == (1 << 42) - 1
        for i, j in ((1, 2), (3, 6), (4, 8), (5, 7))
    )
    programs["labels"] = labels
    return programs


LABELS = (1, 3, 4, 5)


def support(word):
    # length is a power of two. Input signs are +/-1.
    z = list(word)
    n = len(z)
    step = 1
    while step < n:
        for i in range(0, n, step * 2):
            for j in range(i, i + step):
                z[j], z[j + step] = z[j] + z[j + step], z[j] - z[j + step]
        step *= 2
    return n - z.count(0)


def directed(order):
    N = len(order)
    k = N.bit_length() - 1
    assert sorted(order) == list(range(N)) and 2**k == N
    return [
        sum(
            (order[j] ^ order[j ^ (1 << i)]).bit_count()
            for j in range(N)
            for i in range(k)
        ),
        sum((order[j] ^ order[(j + 1) % N]).bit_count() for j in range(N)),
    ]


def signvec(words, j, m):
    return [1 - 2 * int(b) for b in (words * 8)[j : j + m]]


def pairings(V, s):
    D = reduce(int.__xor__, V)
    assert D
    counts = Counter(V)

    def rec(Q, placed):
        if not Q:
            if all(not v % 2 for v in counts.values()):
                yield placed + [
                    (i, i, 0) for i in range(8) for _ in range(counts[i] // 2)
                ]
            return
        i = Q[0]
        g = (1 << i) if i < 4 else D
        g = min(g, 15 - g)
        for t in range(8):
            u = t ^ g
            if t < u and counts[t] and counts[u]:
                counts[t] -= 1
                counts[u] -= 1
                yield from rec(Q[1:], placed + [(t, u, i + 1)])
                counts[t] += 1
                counts[u] += 1

    labels = [4] + ([s] * 3 if s >= 0 else []) + [i for i in range(4) if i != s]
    yield from rec(labels, [])


def assign(V, columns):
    # Each input column stores four signs in bit order [5,4,3,1].
    rows = defaultdict(list)
    for i, x in enumerate(V):
        rows[x].append(i)
    order = [-1] * len(V)
    for i, x in enumerate(columns):
        order[rows[x].pop()] = i
    return order


def square(V, target):
    n = len(V) // 2
    D = reduce(int.__xor__, V)
    assert D
    h = min(range(4), key=target.__getitem__)
    s = h if target[h] <= n + 1 else -1
    rng = Random(56542)
    trials = 0
    for blocks in pairings(V, s):
        for _ in range(70):
            trials += 1
            L = blocks[:]
            rng.shuffle(L)
            if s >= 0:
                L = sorted(L, key=lambda row: row[2] not in (5, s + 1))
            signs = []
            for a, b, i in L:
                z = rng.choice((a, b))
                if (z >> h) & 1:
                    z ^= 15
                signs.append(z)
            out = []
            costs = []
            for j in range(4):
                exceptional = [i in (5, j + 1) for a, b, i in L]
                w = [
                    (1 - 2 * (z >> j & 1)) * (1 - e)
                    for z, e in zip(signs, exceptional, strict=True)
                ]
                costs.append(support(w) + n // (4 if j == s else 2))
            if all(a < b for a, b in zip(costs, target, strict=True)):
                for z, (_, _, i) in zip(signs, L, strict=True):
                    for u in range(4):
                        w = z
                        for j in range(4):
                            mask = 2 + ((D >> j) & 1) if i in (5, j + 1) else 1
                            w ^= ((u & mask).bit_count() % 2) << j
                        out.append(w)
                return trials, out, costs
    raise ValueError("No matching certificate")


def phase(words, m, j):
    L = [signvec(words[i], j, m) for i in reversed(LABELS)]
    target = [support(w) for w in L]
    cols = [sum((x < 0) << q for q, x in enumerate(w)) for w in zip(*L, strict=True)]
    V = [min(x, x ^ 15) for x in cols]
    D = reduce(int.__xor__, V)
    if D:
        t, layout, costs = square(V, target)
        order = assign(cols + [x ^ 15 for x in cols], layout)
        a = "square"
    else:
        p = (L[0].count(-1) % 2) == 1
        moves = (
            [(x,) for x in range(m)]
            if p
            else [
                (x, x ^ (1 << b))
                for b in range(m.bit_length() - 1)
                for x in range(m)
                if not x & (1 << b)
            ]
        )
        frontier = []
        for move in moves:
            sup = [
                support([(-v if u in move else v) for u, v in enumerate(w)]) for w in L
            ]
            if all(a < b for a, b in zip(sup, target, strict=True)):
                order = [u ^ m if u % m in move else u for u in range(2 * m)]
                F, S = directed(order)
                frontier.append((F, S, max(sup), sum(sup), order, sup))
        if frontier:
            _, _, _, _, order, costs = min(frontier)
            a, t = "axial", len(frontier)
        else:
            rng = Random(56239)
            h = min(range(4), key=target.__getitem__)
            a = "paired"
            t = 0
            while t < 2185:
                t += 1
                rng.shuffle(V)
                normal = [x ^ (15 if x >> h & 1 else 0) for x in V]
                costs = [
                    support(1 - 2 * (x >> i & 1) for x in normal) for i in range(4)
                ]
                if all(a < b for a, b in zip(costs, target, strict=True)):
                    order = assign(
                        cols + [x ^ 15 for x in cols], normal + [x ^ 15 for x in normal]
                    )
                    break
            else:
                raise ValueError("Phase 24 paired certificate was lost")
    F, S = directed(order)
    check = {}
    for i, w in words.items():
        low = signvec(w, j, m)
        new = [0] * (2 * m)
        for y, b in zip(order, low + [-q for q in low], strict=True):
            new[y] = b
        xor = reduce(int.__xor__, [i for i, x in enumerate(new) if x < 0])
        assert xor == 0
        check[i] = support(new)
        assert check[i] < support(low)
    assert [check[i] for i in reversed(LABELS)] == costs
    return [j, D, a, t, F, S, target[::-1], costs[::-1], order]


def obstruction(words, m):
    z = [
        int((w * 8)[j : j + m][::-1], 2)
        for w in words.values()
        for j in range(len(w) if m == 64 else len(w) - m + 1)
    ]
    basis = {}

    def residual(t):
        while t and t.bit_length() in basis:
            t ^= basis[t.bit_length()]
        return t

    for v in z:
        u = residual(z[0] ^ v)
        if u:
            basis[u.bit_length()] = u
    pairs = sum(
        residual((1 << j) | (1 << k)) == 0 for j, k in combinations(range(m), 2)
    )
    units = [j for j in range(m) if residual(1 << j) == 0]
    return [len(basis), pairs, units]


def run(times, inputs):
    z = transfers()
    records = []
    for name, p in z.items():
        for m in (64, 1 << (len(next(iter(p.values()))).bit_length() - 1)):
            records.append([name, m, obstruction(p, m)])
    words = z["labels"]
    return {
        "combined": records,
        "cycled": [phase(words, 64, j) for j in range(42)],
        "raw": [phase(words, 32, j) for j in range(11)],
    }
