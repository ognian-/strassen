"""One extra row is necessary exactly on one residue class of endpoint pairs."""

import json
from collections import Counter
from itertools import product
from math import comb, gcd
from time import perf_counter

from ..twentyfive import witness as old
from .common import get


def criterion(a, b, k, h):
    return int(k == 1 and h >= 2 and not a % 2 and (a - b) % 4 == 0)


def test(a, b, j, k, A, B):
    values = old.tower(a, b, j, k)
    q = 6**k
    result = []
    for repeated in (False, True):
        digits = [z for z in values if not repeated or z[0] == z[1]]
        classes = {z: 0 for z in digits}
        targets = {z: 0 for z in digits}
        support = 0
        data = []
        for i in range(j):
            next_classes = {}
            next_targets = {}
            pooled = {}
            augmented = {}
            fibres = Counter()
            for u, v in digits:
                name = (u, v)
                x = classes[name] = next_classes.setdefault(
                    (classes[name], (A[i] * u + B[i] * v) % q), len(next_classes)
                )
                h = targets[name] = next_targets.setdefault(
                    (targets[name], values[name][i]), len(next_targets)
                )
                pair = (x, A[0] * u % q)
                assert augmented.setdefault(pair, h) == h
                fibres[x, h] += 1
                if pooled.setdefault(x, h) != h:
                    support |= 1 << i
            assert bool(support >> i & 1) == criterion(a, b, k, i + 1)
            if support:
                assert classes[0, 0] == classes[3, 3] and targets[0, 0] != targets[3, 3]
            data.append((len(next_classes), len(next_targets), len(fibres)))
        if support:
            assert all((u - v) % 2 == 0 for u, v in digits if classes[u, v] == classes[0, 0])
        result.append([support, data[-1]])
    return tuple(tuple([v[0], *v[1]]) for v in result)


def run(times, inputs):
    begin = perf_counter()
    data = get("witness")
    assert json.loads(json.dumps(old.run({}, inputs))) == data
    times["controls"] = perf_counter() - begin
    runs = []
    for j in (3, 9, 27, 81):
        begin = perf_counter()
        hist = Counter()
        examples = []
        inputs0 = [(a, b) for a, b in product(range(12), repeat=2)]
        inputs0.extend(
            [
                (12 * u + a, 12 * v + b)
                for u, v, a, b in (
                    (-100, 67, 0, 0),
                    (333, -999, 2, 6),
                    (2026, 1, 1, 2),
                    (-9, 2048, 5, 7),
                    (12345, -72, 0, 11),
                    (-11, 11, 8, 4),
                )
            ]
        )
        for a, b in inputs0:
            L, R = old.prior.tangent(a, b, j)
            d = gcd(*L, *R)
            A, B = ([t // d for t in V] for V in (L, R))
            # Mandatory primitive rows in each local obstruction from XXV.
            if not (a % 2 or b % 2):
                assert A[0] % 2 and B[0] % 2
            if (a + b) % 3 == 0:
                i = 0 if a % 3 == 0 else -1
                assert A[i] % 3 == B[i] % 3 != 0
            if (
                old.old.theorem(a, b, j, 2)[1]
                == 3 * j - 1 - old.old.val(comb(j + (j - 1) // 2 - 1, (j - 1) // 2), 2)
                and (j - 1) % 4 == 0
                and a % 2
                and b % 2
            ):
                assert A[-1] % 2 == B[-1] % 2 == 1
            for k in (1, 2, 3, 5):
                x, y = test(a, b, j, k, A, B)
                hist[k, x, y] += 1
                if (a, b) in ((0, 0), (2, 6), (1, 2), (4, 2), (7, 7), (148140, -853)):
                    examples.append([a, b, k, x, y, [A[0], B[0], A[-1], B[-1]]])
        runs.append(dict(j=j, pairs=len(inputs0), hist=sorted(hist.items()), examples=examples))
        times[str(j)] = perf_counter() - begin
    return dict(controls=data["common"], runs=runs)
