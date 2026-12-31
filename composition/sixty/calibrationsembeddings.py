"""Classify eventual physical spans by the two real golden evaluations per leg."""

import argparse
import json
from collections import Counter
from functools import cache
from itertools import combinations
from pathlib import Path

from ..fiftynine.gocstepphi import operator

PAIRS = list(combinations(range(16), 2))


def mul(x, y):
    a, b = x
    c, d = y
    return (a * c + b * d, a * d + b * c + b * d)


def values(w):
    rows = [(v, 0) for v in w]
    A = []
    for i in range(16):
        v = rows
        for j in range(4):
            t = (1, -1) if i >> j & 1 else (0, 1)
            u = []
            for a, b in zip(v[::2], v[1::2], strict=True):
                c, d = mul(b, t)
                u.append((a[0] + c, a[1] + d))
            v = u
        A.append(v[0])
    return tuple(A)


@cache
def collisions(D, R):
    return sum(
        1 << j for j, (a, b) in enumerate(PAIRS) if mul(D[a], R[b]) == mul(D[b], R[a])
    )


@cache
def types(D, M):
    A = [k for k in range(16)]
    mode = 0
    for j, (a, b) in enumerate(PAIRS):
        if M >> j & 1:
            A[b] = A[a]
            if D[a] != D[b]:
                mode = max(mode, 1 if D[a] == (-D[b][0], -D[b][1]) else 2)
    return (len(set(A)), mode), tuple(A)


def run():
    data = operator()
    F = {w: values(w) for w in set(data.values())}
    rules = [
        ((1 << i) | (1 << j), (1 << k) | (1 << l), F[w])
        for (i, j, k, l), w in data.items()
    ]
    hist = Counter()
    examples = {}
    highlighted = []
    for x in range(1, 128):
        i = (x & -x).bit_length() - 1
        W = [(b, U) for a, b, U in rules if a & x == a]
        for y in range(1, 128):
            k = (y & -y).bit_length() - 1
            D = F[data[i, i, k, k]]
            assert (0, 0) not in D
            M = (1 << 120) - 1
            for b, U in W:
                if b & y == b:
                    M &= collisions(D, U)
            (r, mode), cl = types(D, M)
            cap = 2 ** (2 + bool(x & 96) + bool(y & 96)) - 1
            key = (cap, r, mode)
            hist[key] += 1
            examples.setdefault(key, (x, y, cl, D))
            if (x, y) in ((3, 64), (32, 96), (96, 96)):
                highlighted.append((x, y, r, mode, cl, D))
    return {
        "masks": [(*c, w, examples[c]) for c, w in sorted(hist.items())],
        "highlights": highlighted,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
