"""When 285 occupies a twelve-gap path, charge the triples on its complement."""

import json
from argparse import ArgumentParser
from collections import Counter
from functools import cache
from itertools import accumulate, combinations, permutations
from pathlib import Path

from ..fiftysix.tailguard import palettes
from .movement_support import model


def lengths(path):
    return [b - a for a, b in combinations(accumulate(path, initial=0), 2)]


@cache
def triples(D, S):
    # At most five spare units. The tenth cheapest unused triple costs 65.
    vals = [x for x in range(34, 71) if x not in D]
    out = []

    def pick(t, Z, B):
        if not t:
            if not B:
                out.append(Z)
            return
        for i in range(len(vals) - t + 1):
            if Z and vals[i] <= Z[-1]:
                continue
            if sum(vals[i : i + t]) > B:
                break
            pick(t - 1, Z + (vals[i],), B - vals[i])

    pick(10, (), S)
    return out


def tilings(T, span, u, v, a, b):
    # Consecutive groups of three starting at 1,4,7,10 cover all twelve.
    for X in combinations(T, 4):
        if sum(X) != span:
            continue
        R = tuple(z for z in T if z not in X)
        for Y in combinations(R, 3):
            if sum(Y) != span - u - b:
                continue
            Z = tuple(h for h in R if h not in Y)
            assert sum(Z) == span - a - v
            yield X, Y, Z


def compatible(I, D, u, v, a, b, T, span, ticks):
    head, tail = a - u, b - v

    def dfs(A, used, groups):
        k = len(A) - 2
        if k == 10:
            assert sum(A) == span and A[-2:] == (tail, v) and used[-1] == b
            ticks["throughThree"] += 1
            L = lengths(A)
            if len(set(L)) == len(L) and set(L).intersection(D) == set(used):
                yield A
            return
        idx = k % 3
        for t in groups[idx]:
            w = t - A[-1] - A[-2]
            j = t - A[-2]
            if w in A or j in used or j not in D:
                continue
            if k < 8 and (w == tail or w not in I):
                continue
            if k == 8 and w != tail:
                continue
            if k == 9 and w != v:
                continue
            C = groups.copy()
            C[idx] = tuple(h for h in C[idx] if h != t)
            yield from dfs(A + (w,), used + (j,), C)

    for result in tilings(T, span, u, v, a, b):
        ticks["partitions"] += 1
        yield from dfs((u, head), (a,), list(result))


def starts(E, I, D, A):
    u, v = sorted(set(E) - set(A))
    room = set(I) - set(A)
    assert len(room) == 10
    used = set(range(1, 34)) | set(lengths(A)) | set(D)
    left = set(D) - set(lengths(A))
    assert len(left) == 11
    count = [0] * 6

    def grow(X, free, paid, costs):
        count[len(X) - 1] += 1
        if len(X) == 6:
            return
        for d in costs:
            w = d - X[-1]
            if w not in free:
                continue
            spent = {sum(X[i:]) + w for i in range(len(X) - 1)}
            if not paid & spent:
                grow(X + (w,), free - {w}, paid | spent, costs - {d})

    grow((u,), room, used, left)
    return [u, v, count]


def run():
    case3 = Counter()
    for d, s in palettes(3):
        E, I, D = model(d, s)
        complement = sum(E) + sum(I) - 285
        lo = sum(x for x in range(34, 65) if x not in D)
        hi = 3 * complement - sum(E[:4]) - sum(D[:4])
        assert lo >= 538 and hi <= 536
        case3[lo, hi] += 1

    slack = Counter()
    ticks = Counter()
    passed = set()
    trials = []
    for j, (d, s) in enumerate(palettes(2)):
        E, I, D = model(d, s)
        span = sum(E) + sum(I) - 285
        prices = tuple(x for x in range(34, 66) if x not in D)
        assert len(prices) == 10 and prices[-1] == 65
        for u, v in combinations(E, 2):
            diff = 3 * span - u - v - 69 - sum(prices)
            assert diff <= 5
            if diff < 0:
                continue
            passed.add(j)
            slack[diff] += 1
            for a, b in permutations(D, 2):
                if a + b > diff + 69:
                    continue
                if a - u == b - v or a - u not in I or b - v not in I:
                    continue
                ticks["fixedEnds"] += 1
                for T in triples(D, 3 * span - u - v - a - b):
                    ticks["tenSets"] += 1
                    for A in compatible(I, D, u, v, a, b, T, span, ticks):
                        U = starts(E, I, D, A)
                        assert not U[2][-1]
                        trials.append([j, A, *U])
    assert len({(j, A) for j, A, *_ in trials}) == len(trials)
    return {
        "three": [[a, b, n] for (a, b), n in sorted(case3.items())],
        "passed": sorted(passed),
        "spare": [slack[i] for i in range(6)],
        "visits": dict(ticks),
        "complements": trials,
        "starts": [sum(t) for t in zip(*(q[-1] for q in trials), strict=True)],
    }


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    arg = p.parse_args()
    arg.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
