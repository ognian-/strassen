"""A transfer bound for every suffix of a level walk, and positive entrance tests."""

import json
from itertools import product
from math import log2

from ..fiftyfour import levels, spacing, speed
from ..fiftyfour.common import past
from ..fiftythree import minimum, spaced

P = 16
LO = 3
HI = 544


def marks(k):
    if k % P == 0:
        return (0,)
    order = 1 if k % 2 else 1 + (k & -k).bit_length()
    return tuple(range(order + 2))


def intervals(i, b):
    if b:
        return range(6 * i // 4, min(HI, (6 * i + 6) // 4) + 1)
    return range(3 * (i - 100) // 4, 3 * (i - 99) // 4 + 1)


def edges(k, v, i):
    # At multiples of 16, an entire middle visit ends after the first odd test.
    if not k:
        if i < 105:
            yield 1, 0, (0,)
        if i < 363:
            yield 1, -1, marks(-1)
        if i >= 158:
            yield 0, 0, (0,)
            yield 0, -1, marks(-1)
            if i >= 363:
                yield 0, 1, marks(1)
        if 105 <= i < 158:
            yield 2, -1, marks(-1)
        return
    D = len(marks(k)) - 2
    if not v:
        if i < 363:
            yield 1, -1, marks(k - 1)
        else:
            yield 0, 0, marks(k)
            yield 0, 1, marks(k + 1)
    elif i < 105 or (i < 158 and v > D):
        yield 1, 0, (D, D + 1) if v == D else (min(v, D) - 1,)
    elif v == 1:
        yield 0, -1, marks(k - 1)
    else:
        yield 0, 0, (D - 1, D, D + 1) if v > D else (v - 2,)


def potentials():
    names = {
        (k, v, i): j
        for j, (k, v, i) in enumerate(
            (k, v, i) for k in range(P) for v in marks(k) for i in range(LO, HI + 1)
        )
    }
    graph = []
    for key, s in names.items():
        k, _v, i = key
        for b, d, targets in edges(*key):
            price = 25 * d + (2 if b == 1 else 3)
            for u in targets:
                for j in range(LO, 357) if b == 2 else intervals(i, b):
                    graph.append((s, names[(k + d) % P, u, j], price))
    # 10000 * log2(2^m / 3^s) + 600 ordinary steps.
    assert 2**15849 < 3**10000 < 2**15850
    slope = [
        (i, j, -4649 if b else 5951)
        for i in range(LO, HI + 1)
        for b in (0, 1)
        if (b == 0 and i >= 105) or (b == 1 and i < 363)
        for j in intervals(i, b)
    ]
    return potential(len(names), graph), potential(HI + 1, slope)


def potential(n, arcs):
    A = [0] * n
    for _ in range(n):
        change = False
        for i, j, z in arcs:
            if A[i] < A[j] + z:
                A[i] = A[j] + z
                change = True
        if not change:
            break
    assert all(A[i] >= A[j] + z for i, j, z in arcs)
    cuts = [(i, v) for i, v in enumerate(A) if i == 0 or v != A[i - 1]]
    return {"size": [n, len(arcs), max(A)], "changes": cuts}


def tail(K, first=False):
    k, r = K, 5 * 3**K - 1
    w = ""
    if first:
        w = "101"
        for b in (1, 0, 1):
            (k, r), _ = spaced.move(k, r, b)
    while k > 14:
        v = 3**k
        i = 100 * (r + 1 - v) // v
        assert LO <= i <= HI
        select = (
            i < 363
            if r & 1
            else i < 105 or (i < 158 and (r & -r) > ((v - 1) & -(v - 1)))
        )
        letter = "1" if select else "01"
        w += letter
        for b in map(int, letter):
            (k, r), _ = spaced.move(k, r, b)
    assert k == 14
    for j in range(7):
        if 10 * (r + 1) >= 13 * 3**k:
            break
        assert j < 6
        w += "1"
        (k, r), _ = spaced.move(k, r, 1)
    assert 8 <= k <= 14
    w += spacing.continue_tail(k, r)
    q, M = spaced.heights(w)
    assert M < 10 and 5 < q < 6 and "00" not in w
    c = spaced.follow(K, 5 * 3**K - 1, w)
    assert q - 5 == (spaced.heights(c)[0] - 1) / 3**K
    return w


def build(K, a):
    W = tail(K, True)
    t = "110" * K + W
    modulus = 1 << len(t)
    b = (spaced.from_bits(t) + 5) * pow(3, -2 * a, modulus) % modulus or modulus
    x = (b << (3 * a)) - 5
    y = x + 5 - (1 << a)
    bits = "110" * a + t
    m = len(bits)
    X, Y = [spaced.walk(u, m) for u in (x, y)]
    assert x > y > 0 and X[-1] == Y[-1] and X[3 * a][0] + 4 == Y[3 * a][0]
    assert spaced.word(X) == tuple(map(int, bits))
    assert spaced.word(Y)[: 3 * a] == (0,) * a + (1,) * (2 * a)
    excess = spaced.heights(bits)[1] - 10
    assert excess == 2 * (spaced.heights(W)[0] - 5) > 0
    return [K, a, m, m + bits.count("1"), str(x), str(y), str(excess)]


def levelset(w):
    # This version must also handle a prefix 110, for which the twin shortcut is invalid.
    return levels.direct(w)


def run(times, inputs):
    budget, slope = potentials()
    rows = []
    for K in (16, 24, 32, 64, 96, 128, 256, 512, 1024):
        w = tail(K)
        item = speed.certificate(w, K)
        if item["levels"][0] < K:
            item["changed_level"] = spaced.lift(w, K, item["levels"][0])
        rows.append(item)
    reps = []
    for K in (16, 24, 32, 64):
        w = tail(K)
        J = levelset(w)
        for t in (0, 1, K // 2, K, K + 1, max(J), max(J) + 1):
            v = "110" * t + w
            accepted = levelset(v)
            assert accepted == [j - t for j in J if j >= t]
            reps.append([K, t, accepted])
    a = log2(3)
    rho = 4 * a / 107
    x = (1 + rho) / (1 + a)
    saved = minimum.run({}, None)
    assert json.loads(json.dumps(saved)) == past(53, "minimum")
    return {
        "cost": budget,
        "contraction": slope,
        "rates": [rho, x, (rho + x * log2(9 / 8)) / (1 + 5 * x)],
        "positive": [build(k, j) for k, j in product((16, 64, 256), (3, 17, 128))],
        "scales": rows,
        "repetitions": reps,
        "guard94": list(saved),
    }
