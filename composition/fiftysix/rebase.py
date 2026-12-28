"""Changing the starting date of a paid closed journey."""

from collections import Counter
from itertools import pairwise
from math import gcd

from sympy import Matrix
from sympy.matrices.normalforms import hermite_normal_form

from . import itinerary as it

TRIPS = [
    [6, 7, 8, 0, 1, 10, 9, 2, 8, 1, 0, 1, 8, 7, 8, 1, 2, 1, 9, 2, 0, 1, 2, 1],
    [8, 9, 12, 10, 11, 2, 3, 10, 4, 3, 2, 3, 10, 9, 10, 3, 4, 11, 3, 2, 4, 3, 4, 3],
    [
        8,
        9,
        11,
        10,
        2,
        3,
        2,
        1,
        4,
        2,
        3,
        11,
        10,
        9,
        10,
        11,
        2,
        3,
        1,
        2,
        12,
        4,
        11,
        3,
        10,
        4,
        2,
        10,
        3,
        1,
        2,
        11,
        3,
        2,
    ],
    [
        1,
        4,
        3,
        2,
        10,
        9,
        10,
        11,
        8,
        10,
        9,
        1,
        2,
        10,
        3,
        2,
        1,
        11,
        9,
        10,
        0,
        1,
        8,
        2,
        9,
        10,
        2,
        8,
        9,
        11,
        10,
        1,
        9,
        10,
    ],
    [
        1,
        2,
        4,
        3,
        11,
        12,
        11,
        10,
        11,
        13,
        12,
        11,
        4,
        2,
        3,
        4,
        2,
        11,
        5,
        4,
        12,
        11,
        12,
        3,
        11,
        13,
        10,
        11,
        3,
        12,
        13,
        10,
        11,
    ],
    [
        1,
        2,
        4,
        3,
        11,
        12,
        11,
        10,
        11,
        13,
        12,
        11,
        9,
        10,
        11,
        12,
        10,
        11,
        4,
        3,
        2,
        10,
        11,
        12,
        3,
        11,
        10,
        12,
        11,
        4,
        9,
        10,
        11,
    ],
]


def finish(m, word):
    p = list(range(2 * m))
    for j in word:
        p[j], p[j + 1] = p[j + 1], p[j]
    w = word.copy()
    while p != sorted(p):
        j = next(i for i in range(len(p) - 1) if p[i] > p[i + 1])
        w.append(j)
        p[j], p[j + 1] = p[j + 1], p[j]
    return w


def invariants(G):
    rats = {}
    binary = {}
    for v in G:
        b = sum((a % 2) << i for i, a in enumerate(v))
        while b:
            k = b.bit_length()
            if k not in binary:
                binary[k] = b
                break
            b ^= binary[k]
        while any(v):
            k = next(i for i, a in enumerate(v) if a)
            if k not in rats:
                rats[k] = v
                break
            u = rats[k]
            v = [u[k] * a - v[k] * b for a, b in zip(v, u, strict=True)]
            if any(v):
                g = gcd(*v)
                v = [a // g for a in v]
    index = None
    if len(rats) == len(G[0]):
        index = abs(int(hermite_normal_form(Matrix(G).T).det()))
        assert bool(index % 2) == (len(binary) == len(rats))
    return len(rats), len(binary), index


def evaluate(m, w, rows):
    play = list(it.walk(m, rows, w))
    assert play[-1][0] == 0
    return (max(h for h, *_ in play), *invariants([v for _, v, _, _ in play]))


def edits(m, w):
    for i, (a, b) in enumerate(pairwise(w)):
        if abs(a - b) > 1:
            yield (
                ("opposed" if abs(a - b) == m else "independent"),
                i,
                w[:i] + [b, a] + w[i + 2 :],
            )
        elif abs(a - b) == 1 and i + 2 < len(w) and w[i + 2] == a:
            yield "braid", i, w[:i] + [b, a, b] + w[i + 3 :]


def census(m, w, rows):
    original = evaluate(m, w, rows)
    assert original[-1] in (1, 3)
    dates = []
    for j in range(len(w)):
        u = w[j:] + w[:j]
        a = evaluate(m, u, rows)
        assert a == evaluate(m, u[::-1], rows)
        dates.append(a)
    alternatives = []
    for kind, j, u in edits(m, w):
        a = evaluate(m, u, rows)
        if kind == "independent":
            assert a[1:] == original[1:]
        else:
            assert max(a[1] - original[1], original[1] - a[1]) <= (
                1 if kind == "opposed" else 3
            )
        alternatives.append([kind, j, *a])
    spatial = []
    for cut in sorted(set(range(2 * m)) - set(w)):
        u = [(i - cut - 1) % (2 * m) for i in w]
        assert original == evaluate(m, u, rows)
        spatial.append(cut)
    return {"m": m, "word": w, "seams": spatial, "dates": dates, "edits": alternatives}


def run(times, inputs):
    result = []
    transitions = Counter()
    for i, word in enumerate(TRIPS):
        m = 7 if i < 2 else 8
        data = census(m, finish(m, word), it.setup(m)[3])
        for kind, _, _, rank, binary, index in data["edits"]:
            transitions[
                kind,
                rank - data["dates"][0][1],
                binary - data["dates"][0][2],
                index or 0,
            ] += 1
        result.append(data)
    return {
        "boards": result,
        "changes": [[*a, b] for a, b in sorted(transitions.items())],
    }
