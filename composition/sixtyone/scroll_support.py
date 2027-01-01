"""The actual boundary tests and invariant restriction counts before any interpolation."""

import argparse
import json
from itertools import combinations
from math import comb
from pathlib import Path

from .scroll_surface import setup


def parts(n, k):
    if k == 1:
        yield (n,)
        return
    for i in range(n + 1):
        for t in parts(n - i, k - 1):
            yield i, *t


def dim(d):
    return (3 * d + 2) * (d + 1) // 2


def checks():
    # Directrix and the two hyperplane fibers of w=0. The coefficient of C
    # in any fiber determinant is nonzero whenever the directrix minor is.
    M = setup()["M"]
    hit = []
    clear = []
    for i, j in combinations(range(5), 2):
        v = M[i][1] * M[j][2] - M[i][2] * M[j][1]
        hit.append([i, j, bool(v)])
    for i in range(5):
        supp = {i, (i + 2) % 5}
        clear.append(next([j, k] for j, k, v in hit if v and not ({j, k} & supp)))
    return {"directrix": hit, "vertices": clear}


def histogram(d):
    costs = [tuple(2 * a[i] + a[i - 1] for i in range(5)) for a in parts(d, 5)]
    assert len(set(costs)) == comb(d + 4, 4)
    return [
        [k, sum(min(ch) >= k for ch in costs), dim(3 * d - 5 * k)]
        for k in range(3 * d // 5 + 1)
    ]


def asymmetric(d):
    t = 3 * d
    costs = [tuple(2 * a[i] + a[i - 1] for i in range(5)) for a in parts(d, 5)]
    by = [
        [
            sum(1 << j for j, x in enumerate(costs) if x[i] >= k)
            for k in range(2 * d + 1)
        ]
        for i in range(5)
    ]
    win = [[0, None] for _ in range(t + 1)]

    def walk(k, s, q, m):
        if k == 5:
            n = m.bit_count()
            if n > win[s][0]:
                win[s] = n, q
            return
        for r in range(min(t - s, 2 * d) + 1):
            z = m & by[k][r]
            if not z:
                break
            walk(k + 1, s + r, (*q, r), z)

    walk(0, 0, (), (1 << len(costs)) - 1)
    return [[t - s, v, dim(t - s), q] for s, (v, q) in enumerate(win)]


def run():
    x = asymmetric(11)
    assert histogram(12)[2] == [2, 1110, 1080]
    return {
        "boundary": checks(),
        "counts": [histogram(d) for d in range(1, 14)],
        "asym": x,
        "win": [r for r in x if r[1] > r[2]],
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", required=True, type=Path)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
