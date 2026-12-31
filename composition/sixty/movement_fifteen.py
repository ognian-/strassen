"""One bit after fourteen nonadaptive settings at two changes and four lies."""

import argparse
import json
from collections import Counter
from itertools import combinations, pairwise, product
from pathlib import Path

import numpy as np

from .movement_clashes import ratios
from .movement_phase import DIRS, RIVALS, area, quartet

W = (0, 1, 4, 2, 11, 7, 13, 6, 9, 3, 8, 0, 1, 4)
WORD = W + (2,)


def cheap(C):
    result = []
    for j in range(len(RIVALS)):
        x = [C[q][j] for q in WORD]
        pairs = [(u, v) for u, v in combinations(range(15), 2) if x[u] == x[v]]
        for (u, v), (t, h) in combinations(pairs, 2):
            if v <= t and v - u - 1 + h - t - 1 <= 8:
                result.append((j, u, v, t, h, v - u - 1 + h - t - 1))
    assert all(v[-2] == 14 and v[-1] >= 7 for v in result)
    return result


def allrows(C, Q, stats, word=WORD, switches=2):
    n = len(word)
    # All joint truths. Each change in the ratio consumes one
    # switch of a single history. Split all remaining positions as 4 and 4.
    for j, (a, b) in enumerate(RIVALS):
        X = [C[x][j] for x in word]
        for z in combinations(range(n), n - 8):
            E = [(u, v) for u, v in pairwise(z) if X[u] != X[v]]
            if len(E) > 2 * switches:
                continue
            assert len(E) == 2 * switches
            assert n != 15 or z[-1] == 14
            stats["joint", j] += 1
            rest = [u for u in range(n) if u not in z]
            for side in combinations(range(2 * switches), switches):
                for times in product(*(range(u + 1, v + 1) for u, v in E)):
                    stats["paths", j] += 1
                    g = pow(Q[word[z[0]]][a], -1, 13)
                    h = pow(Q[word[z[0]]][b], -1, 13)
                    L, R = [], []
                    for t, p in enumerate(word):
                        if t in times:
                            k = times.index(t)
                            q = word[E[k][1]]
                            if k in side:
                                g = h * Q[q][b] * pow(Q[q][a], -1, 13) % 13
                            else:
                                h = g * Q[q][a] * pow(Q[q][b], -1, 13) % 13
                        L.append(g * Q[p][a] % 13)
                        R.append(h * Q[p][b] % 13)
                    assert all(L[u] == R[u] for u in z)
                    for U in combinations(rest, 4):
                        Y = L.copy()
                        for t in U:
                            Y[t] = R[t]
                        inv = pow(Y[0], -1, 13)
                        stats["histories", j] += 1
                        yield tuple(v * inv % 13 for v in Y[:14])


def prefix_states(a, Q, switches=2, word=W):
    # Independent receiver game on all these prefixes at once.
    Y = np.asarray(a, dtype=np.uint8).T
    M = (1 << len(a)) - 1
    T = [
        [
            int.from_bytes(np.packbits(v == x, bitorder="little").tobytes(), "little")
            for x in range(13)
        ]
        for v in Y
    ]

    def gains(i):
        D = [[[M] * 12 for _ in range(5)] for _ in range(switches + 1)]
        for t, p in enumerate(word):
            E = [T[t][Q[p][i] * g % 13] for g in range(1, 13)]
            for s in reversed(range(switches + 1)):
                for e in reversed(range(5)):
                    reset = 0
                    free = 0
                    for z in D[s - 1][e] if s else []:
                        reset |= z
                    for z in D[s - 1][e - 1] if s and e else []:
                        free |= z
                    for k in range(12):
                        truth = (D[s][e][k] | reset) & E[k]
                        D[s][e][k] = truth | (D[s][e - 1][k] | free if e else 0)
        return D

    return [gains(i) for i in range(4)]


def terminal(a, Q):
    def outputs(D):
        # One spare switch or lie allows any last reading.
        V = 0
        for x in D[2][3] + D[1][4]:
            V |= x
        return [g | V for g in D[2][4]]

    H = [outputs(D) for D in prefix_states(a, Q)]
    results = []
    for p in range(14):
        A = 0
        for y in range(1, 13):
            R = [H[i][y * pow(Q[p][i], -1, 13) % 13 - 1] for i in range(4)]
            for i, j in RIVALS:
                A |= R[i] & R[j]
        results.append([p, A.bit_count(), a[(A & -A).bit_length() - 1] if A else None])
    return results


def run():
    C = ratios()
    M = quartet()
    Q = [[area(m, v, 13) for m in M] for v in DIRS]
    intervals = cheap(C)
    stats = Counter()
    q = sorted(set(allrows(C, Q, stats)))
    results = terminal(q, Q)
    assert len(q) == results[2][1] == 8816
    assert [p for p, x, _ in results if not x] == [9, 10]
    return {
        "word": WORD,
        "intervals": intervals,
        "tallies": [[k, j, v] for (k, j), v in sorted(stats.items())],
        "normalized": len(q),
        "last": results,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.parse_args().out.write_text(json.dumps(run(), indent=2) + "\n")
