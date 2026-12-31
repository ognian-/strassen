"""Independent stochastic redraws on the four marked braids and measured silent clocks."""

import argparse
import json
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

from ..fiftynine.jacobi import area, matrix
from ..fortyseven.common import past


def laws(p):
    return [1 - 3 * p / 4, Q(1, 2), 1 - p / 4 - p * p / 2, 1 - p / 2]


def clock():
    out = []
    for panel in past(60, "calibrationsclock")["panels"]:
        C = panel["duration"]
        rows = []
        for i, (_, a, b, _) in enumerate(C):
            lo, hi = (Q(0), Q(0)) if i < 2 else (1 - Q(b, C[0][1]), 1 - Q(a, C[0][2]))
            assert 0 <= lo <= hi <= 1
            r = (lo > Q(2, 3), lo > Q(1, 2))
            assert r == (hi > Q(2, 3), hi > Q(1, 2)) and hi not in (Q(2, 3), Q(1, 2))
            rows.append(
                [
                    str(lo),
                    str(hi),
                    r,
                    list(map(str, laws(lo))),
                    list(map(str, laws(hi))),
                ]
            )
        out.append([panel["cap"], rows])
    return out


def run():
    roots = [matrix(w) for w, *_ in past(59, "colourcheck")["quartet"]["readings"]]

    def ex(z):
        return [area(M, z, 13) for M in roots]

    def probes(z, w):
        t = (z[0] * w[1] - z[1] * w[0]) * 7
        return [(q + t) % 13 for q in ex(((z[0] + w[0]) % 13, (z[1] + w[1]) % 13))]

    x = ex((1, 0))
    y = ex((1, 2))
    shifted = probes((0, 8), (1, 7))
    reversed_pair = probes((1, 7), (0, 8))
    assert x == [7] * 4 and y == [4, 10, 6, 5]
    assert shifted == [0, 6, 2, 1] and reversed_pair == [8, 1, 10, 9]
    F = [(1, j) for j in range(13)] + [(0, 1)]
    E = {tuple(z): ex(z) for z in F}
    profiles = Counter()
    for a, b in product(F, repeat=2):
        for c in range(13):
            v = [(u + c) * pow(w, -1, 13) % 13 for u, w in zip(E[b], E[a], strict=True)]
            profiles[(v.count(0), len(set(v) - {0}))] += 1
    assert (1, 3) in profiles and (0, 4) in profiles
    # Maximum count among the 4 active letters out of each 12-letter string.
    hist = []
    for k in range(5):
        h = Counter(
            max(word.count(i) for i in range(4))
            for word in product(range(12), repeat=k)
        )
        hist.append(sorted(h.items()))
    return {
        "readings": [x, y, shifted, reversed_pair],
        "profiles": [(*k, v) for k, v in sorted(profiles.items())],
        "counts": hist,
        "clock": clock(),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
