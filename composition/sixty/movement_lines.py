"""Third omissions. One support counterexample and a bounded weighted-line check."""

import argparse
import json
from collections import Counter
from functools import cache
from itertools import combinations
from pathlib import Path


def missing(edges):
    slots = [3] * 5 + [0] * 4
    for i, (a, b) in enumerate(edges):
        for j in (a, b, 5 + i):
            slots[j] |= 1 << (i + 2)

    @cache
    def allowed(jobs, free):
        if not jobs:
            return True
        k = slots[jobs[0]] & free
        while k:
            if allowed(jobs[1:], free ^ (k & -k)):
                return True
            k &= k - 1
        return False

    forbidden = []
    for e in combinations(range(9), 3):
        if not allowed(tuple(j for j in range(9) if j not in e), 63):
            forbidden.append(e)
    degree = Counter(j for e in forbidden for j in e)
    assert sorted(degree.values()) == [1] * 6 + [2] * 3
    assert forbidden == sorted((a, b, 5 + i) for i, (a, b) in enumerate(edges))
    return {"supports": slots, "forbidden": forbidden}


@cache
def parts(n, k=1):
    return (
        ((),)
        if not n
        else tuple((x, *v) for x in range(k, n + 1) for v in parts(n - x, x))
    )


def models(n):
    for p in parts(n):
        if len(p) >= 3:
            yield (p, (), (), 0)
    for m in range(3, n):
        for p in parts(m):
            if len(p) < 3:
                continue
            for q in parts(n - m):
                yield q, p, (), 0
    for h in range(n - 3):
        for a in range(2, n - h - 1):
            for b in range(2, n - h - a + 1):
                for p in parts(a):
                    if len(p) + bool(h) < 3:
                        continue
                    for r in parts(b):
                        if len(r) + bool(h) < 3 or p > r:
                            continue
                        for q in parts(n - h - a - b):
                            yield q, p, r, h


def profile(q, p, r, h):
    a, b, c = len(q), len(p), len(r)
    w = q + p + r + ((h,) if h else ())
    d = [0] * len(w)
    # Points outside all lines, only on the first, only on the second,
    # then the shared point if present. Choose three different points.
    for i, j, k in combinations(range(len(w)), 3):
        if a <= i and (i >= a + b or j < a + b and (k < a + b or k >= a + b + c)):
            continue
        d[i] += w[j] * w[k]
        d[j] += w[i] * w[k]
        d[k] += w[i] * w[j]
    return tuple(sorted(l for l, v in zip(d, w, strict=True) for _ in range(v)))


def contracts(q, p, r, h):
    # Every contraction must have at most two nonsingleton
    # nonloop classes. On a line the *other* points coalesce.
    a, b, c = [sum(x > 1 for x in z) for z in (q, p, r)]
    total = a + b + c + (h > 1)
    if q and total - int(a == len(q)) > 2:
        return False
    if p and a + c > 1 or r and a + b > 1:
        return False
    return not (h and a)


def run():
    conflicts = []
    sizes = []
    for n in range(3, 18):
        restricted = {}
        allmodels = {}
        for M in models(n):
            wide = not contracts(*M)
            if wide and n > 12:
                continue
            score = profile(*M)
            if not wide:
                assert restricted.setdefault(score, M) == M
            if n <= 12 and allmodels.setdefault(score, M) != M:
                conflicts.append([n, allmodels[score], M, score])
        sizes.append([n, len(restricted)])
    assert len(conflicts) == 1
    return {
        "sizes": sizes,
        "expanded_collisions": conflicts,
        "path": missing([(0, 1), (1, 2), (2, 3), (3, 4)]),
        "triangle": missing([(0, 1), (1, 2), (0, 2), (3, 4)]),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    Path(p.parse_args().out).write_text(
        json.dumps(run(), sort_keys=True, indent=2) + "\n"
    )
