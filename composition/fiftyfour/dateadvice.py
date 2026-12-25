"""Exact timing, transcripts and prices on the prescribed service family."""

from collections import Counter
from heapq import heapify, heappop, heappush
from random import Random
from string import ascii_lowercase

from ..fiftythree.permits import charge
from ..twentyeight.execution import get, population, x
from .common import old
from .latepilot import levels

D = range(6, 19)


def packets():
    row = old("batches")["rows"][9]
    pilot = old("dates")
    rng = Random(row["seed"])
    keys = set()
    g, roots, _ = x.graph()

    def physical(kind):
        a = population(rng, kind, row["width"])
        assert a not in keys
        keys.add(a)
        C = []
        for order in x.FROZEN, row["order"]:
            answer, z = x.replay(g, roots, dict(zip(ascii_lowercase, a)), order)
            assert answer == (not any(x.constraints(a)))
            C.append(z)
        return tuple(C)

    def take(*kinds):
        counts = Counter(physical(k) for k in kinds)
        return [sum(r[i] * n for r, n in counts.items()) for i in [0, 1]], counts

    sample = Random(row["seed"])
    train = [population(sample, "late", row["width"]) for _ in range(16)]
    assert list(x.train(g, roots, train, get("calibration", x.ARCHIVE))) == row["order"]
    take(*(["late"] * 16))
    assert 16 * (2 * len(g.nodes) + len(roots)) == row["training"]
    family = []
    for i in range(24):
        mixed = 6 <= i <= 22
        P, _ = take("late", *(["box" if mixed else "late"] * 3))
        A, T = take(*(["late"] * 64))
        assert T == {(55, 26): 64}
        if mixed:
            B, T = take(*(["box"] * 64))
            assert T == {(8, 26): 64}
        else:
            B = A
        family.append([P, A, B])
    assert len(keys) == pilot["distinct"] == 2736 and family == pilot["packets"]
    packets = []
    for d in D:
        B = [
            [*u, *(b if d < 18 and d <= i else a), False]
            for i, (u, a, b) in enumerate(family)
        ]
        R = dict(row, batches=B)
        V = levels(R)
        assert all(charge(R, t) == tuple(v[:2]) for t, v in zip(D, V))
        W = [v[0] - V[d - 6][0] for v in V]
        assert W == pilot["regret"][d - 6] and sorted(W)[1] >= 18704
        assert [v[3] for v in V] == [*range(6, 18), 17]
        packets.append(
            [d, [a[2] // 64 for a in B], [a[3] // 64 for a in B], V[d - 6][0], W]
        )
    return row["seed"], family, packets


def huffman(weights):
    # Return lengths as well as a witness bit string for each index.
    heap = [(n, [i]) for i, n in enumerate(weights)]
    heapify(heap)
    bits = [""] * len(weights)
    price = 0
    while len(heap) > 1:
        u, X = heappop(heap)
        v, Y = heappop(heap)
        for i in X:
            bits[i] = "0" + bits[i]
        for i in Y:
            bits[i] = "1" + bits[i]
        price += u + v
        heappush(heap, (u + v, X + Y))
    assert len(set(bits)) == len(bits)
    assert all(not a.startswith(b) for a in bits for b in bits if b != a)
    assert sum(n * len(v) for n, v in zip(weights, bits)) == price
    return price, bits


def slots(A, B, w):
    # Fixed date known to sender and receiver. w paired letters.
    assert 0 <= w <= min(len(A), len(B))
    pairs = [list(t) for t in zip(A[:w], B[:w])]
    groups = pairs + [[a] for a in A[w:] + B[w:]]
    p, bits = huffman([len(g) for g in groups])
    assert sorted(v for group in groups for v in group) == list(D)
    return [len(groups), groups, bits, p, p + 2 * w, p + 13, 55 * w, 3520 * w]


def run(times, inputs):
    seed, P, R = packets()
    tests = []
    for i in range(24):
        A = [d for d, xs, _, _, _ in R if xs[i] == 8]
        B = [d for d, xs, _, _, _ in R if xs[i] == 55]
        assert A == ([] if i < 6 or i >= 23 else list(range(6, min(18, i + 1))))
        assert {Y[i] for d, _, Y, _, _ in R} == {26}
        Q = max(len(A), len(B))
        cost = 13 + sum(huffman([1] * len(s))[0] for s in [A, B])
        causal = 13 - int(6 <= i <= 17)
        tests.append([i, A, B, Q, causal, cost, slots(A, B, 13 - Q)])
    optimal = min(t[3] for t in tests)
    assert optimal == 7 and [t[0] for t in tests if t[3] == 7] == [11, 12]
    # One preinstalled question per letter, available on first differing decision.
    ordered = []
    for d in range(6, 18, 2):
        ordered.append([d, [d, d + 1]])
        for t in [d, d + 1]:
            assert d + int(R[t - 6][1][d] == 55) == t
    frontier = [slots(tests[11][1], tests[11][2], 13 - q) for q in range(7, 14)]
    return {
        "seed": seed,
        "inputs": 2736,
        "service": P,
        "instances": R,
        "dates": tests,
        "advice": frontier,
        "conditional": ordered + [[None, [18]]],
        "plain": huffman([1] * 13),
        "switched_kraft": sum(1 if i == 15 else 2 for i in D),
    }
