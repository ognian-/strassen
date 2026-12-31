"""Literal directed counts and a full mixed turn law with a pierced outer lane."""

import argparse
import json
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, pairwise, product
from math import comb, prod
from pathlib import Path

D = ((1, 0), (0, 1), (-1, -1))


def chain(x, word):
    V = [x]
    for j in word:
        a, b = V[-1]
        h, k = D[j % 3]
        V.append((a + h, b + k))
    return V


def lanes(q):
    # q segments on E, one each on N and D. All sides span 4q.
    assert q > 0 and q % 2
    ans = []
    point = (0, 0)
    seen = set()
    for i, n in enumerate((q, 1, 1)):
        b = 4 * q // n
        for j in range(n):
            direct = chain(point, [i] * b)
            sign = 1 if j % 2 == 0 else -1
            arc = chain(point, [i - sign, *([i] * (b + 1)), i + sign])
            assert direct[-1] == arc[-1]
            occupied = direct[:-1] + arc[1:-1]
            assert len(occupied) == len(set(occupied)) and not seen.intersection(
                occupied
            )
            seen.update(occupied)
            point = arc[-1]
            ans.append((direct, arc))
    loop = chain((1, -1), [2, 0, 1])
    assert not seen.intersection(loop[1:-1])
    assert point == (0, 0) and loop[-1] == loop[0] and loop[0] in ans[0][1]
    return ans, loop


def draw(V, S, loop, reps):
    m = len(S[0]) // 2
    gap = iter(reps)
    path = [(0, 0)]
    for j in range(2 * m):
        for h, legs in enumerate(V):
            p = legs[1 - S[h][j]]
            assert p[0] == path[-1]
            for x in p[1:]:
                path.append(x)
                if x == loop[0]:
                    path += loop[1:] * next(gap)
    assert path[0] == path[-1] and next(gap, None) is None
    return path


def turns(V, path, loop):
    arrive = {leg[0][-2]: i for i, leg in enumerate(V)}
    T = Counter()
    cyclic = path[-2:-1] + path + path[1:2]
    Z = 0
    for j in range(1, len(path)):
        if cyclic[j - 1] in arrive:
            i = arrive[cyclic[j - 1]]
            if cyclic[j] == V[i][0][-1] and cyclic[j + 1] == V[(i + 1) % len(V)][1][1]:
                T[i] += 1
                if i == len(V) - 1:
                    k = V[0][1].index(loop[0])
                    Z += int(cyclic[j + k + 1] != loop[1])
    return tuple(T[i] for i in range(len(V))), Z


def ledger(V, loop, m, g):
    expected = Counter()
    for legs in V:
        for p in legs:
            for e in pairwise(p):
                expected[e] += m
    if g:
        for e in pairwise(loop):
            expected[e] += g
    return expected


def balanced(m):
    return [
        tuple(int(i in A) for i in range(2 * m)) for A in combinations(range(2 * m), m)
    ]


def probability(m, x):
    return (
        prod(comb(m, y) ** 2 for y in x)
        * (m ** len(x) - prod(m - 2 * y for y in x))
        // m ** len(x)
    )


def validate(q, m, g):
    V, loop = lanes(q)
    C = balanced(m)
    expected = ledger(V, loop, m, g)
    R = Counter()
    K = Counter()
    trace = []
    gaps = [z for z in product(range(g + 1), repeat=m) if sum(z) == g]
    for S in product(C, repeat=q + 2):
        X = tuple(
            sum(a > b for a, b in zip(u, v, strict=True))
            for u, v in pairwise((*S, S[0][1:] + S[0][:1]))
        )
        for z in gaps:
            p = draw(V, S, loop, z)
            assert Counter(pairwise(p)) == expected
            obs, y = turns(V, p, loop)
            assert obs == X
            R[obs] += 1
            K[obs] += y
            if len(trace) < 2 and X[-1] and z == gaps[0]:
                trace.append({"walk": p, "gap": z, "turns": obs, "clear": y})
    alpha = Q(m - 1, m - 1 + g) if g else Q(1)
    for x in product(range(m + 1), repeat=q + 2):
        assert R[x] == len(gaps) * probability(m, x)
        assert Q(K[x]) == alpha * R[x] * x[-1]
    cumulant = (-1) ** (q + 3) * Q(m * m, 2 * (2 * m - 1)) ** (q + 2) / m ** (q + 2)
    assert sum(R[x] * prod(Q(t) - Q(m, 2) for t in x) for x in R) == cumulant * sum(
        R.values()
    )
    return {
        "segments": q + 2,
        "m": m,
        "attachment": g,
        "words": sum(R.values()),
        "directions": len(expected),
        "length": sum(expected.values()),
        "mass": len(R),
        "turn": str(cumulant),
        "exposed": str(alpha * cumulant),
        "trace": trace,
    }


def converse():
    m = 2
    C = balanced(m)
    K = Counter()
    for u, v, w in product(C, repeat=3):
        q = (u[0], u[2], u[3], u[1])
        x = tuple(
            sum(a > b for a, b in zip(i, j, strict=True))
            for i, j in pairwise((u, v, w, q))
        )
        K[x] += 1
    moments = []
    for d in (1, 2):
        a, b = (Q(1), Q(1, 3)) if d == 2 else (Q(1), Q(0))
        moments.append(
            str(
                sum(n * prod((t - a) ** d - b for t in x) for x, n in K.items())
                / len(C) ** 3
            )
        )
    return {
        "linear_then_square": moments,
        "table": [[list(x), n] for x, n in sorted(K.items())],
    }


def run():
    return {
        "actual": [
            validate(*w)
            for w in [(1, 1, 1), (3, 1, 0), (5, 1, 0), (1, 2, 2), (3, 2, 0)]
        ],
        "seam": converse(),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
