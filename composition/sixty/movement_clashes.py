"""Fixed gain schedules. Two lost intervals, and arbitrary load without switches."""

import argparse
import json
from collections import Counter
from itertools import combinations, pairwise
from pathlib import Path

from .movement_phase import DIRS, PRIORITY, RIVALS, area, quartet


def ratios():
    M = quartet()
    Q = [[area(m, v, 13) for m in M] for v in DIRS]
    return [[x[i] * pow(x[j], -1, 13) % 13 for i, j in RIVALS] for x in Q]


def schedules(C, n, t, collect=None):
    # Position zero is the empty prefix. Each pair maintains its own history.
    previous = [[0] * 13 for _ in RIVALS]
    counts = [len({row[j] for row in C}) for j in range(len(RIVALS))]
    visits = [0] * (n + 1)
    word = []
    minimum = [[n + t] * 6 for _ in visits]

    def check(i):
        visits[i - 1] += 1
        if i > n:
            if collect is None:
                return True
            collect.append(tuple(word))
            return False
        for q in PRIORITY:
            saved = []
            for j, c in enumerate(C[q]):
                u = previous[j][c]
                if u:
                    gap = i - u - 1
                    if gap + minimum[u][j] <= t:
                        break
                    # If the suffix starting at i has enough letters then a
                    # second clash is unavoidable, possibly sharing i.
                    if n - i >= counts[j] and gap + counts[j] - 1 <= t:
                        break
                    minimum[i][j] = min(minimum[i - 1][j], gap)
                else:
                    minimum[i][j] = minimum[i - 1][j]
                saved.append(u)
            else:
                for j, c in enumerate(C[q]):
                    previous[j][c] = i
                word.append(q)
                if check(i + 1):
                    return True
                word.pop()
                for j, c in enumerate(C[q]):
                    previous[j][c] = saved[j]
        return False

    win = check(1)
    assert win == bool(word)
    return {"n": n, "deletions": t, "word": word, "visits": visits}


def load(k):
    return 7 * k - 2 * (k % 2)


def best(t):
    k = (t + 6) // 6
    if load(k) < k + t + 1:
        k += 1
    assert load(k) >= k + t + 1 and load(k - 1) < k + t
    return k + t + 1


def run():
    C = ratios()
    a, b, d = [schedules(C, n, t) for n, t in ((13, 8), (15, 8), (14, 9))]
    assert a["word"] and not b["word"] and not d["word"]
    hist = []
    for j in range(6):
        x = [C[q][j] for q in a["word"]]
        h = Counter(
            sum(x[u] != x[v] for u, v in pairwise(P))
            for P in combinations(range(13), 5)
        )
        assert min(h) >= 3
        hist.append(sorted(h.items()))
    classes = [
        sorted(
            [i for i in range(14) if C[i][j] == v] for v in sorted({r[j] for r in C})
        )
        for j in range(6)
    ]
    assert max(len(y) for G in classes for y in G) <= 2
    assert len(classes[0]) == 7
    full = []
    for k in (5, 6):
        full.extend(
            [
                P
                for P in combinations(range(14), k)
                if all(len({C[q][j] for q in P}) == k for j in range(6))
            ]
        )
    assert full == [tuple(PRIORITY[:5])]
    for k in range(1, 101):
        m = [k // 2 + (k % 2 if j in full[0] else 0) for j in range(14)]
        assert sum(m) == load(k)
        assert max(sum(m[j] for j in P) for G in classes for P in G) == k
    return {
        "classes": classes,
        "full": full,
        "trials": [a, b, d],
        "hist": hist,
        "constant_through_99": [best(t) for t in range(100)],
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.parse_args().out.write_text(json.dumps(run(), indent=2) + "\n")
