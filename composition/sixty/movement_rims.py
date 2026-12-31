"""Minimum change in the paid adjacency set for the fourteen-gap local example."""

import json
from argparse import ArgumentParser
from itertools import accumulate, combinations, pairwise
from pathlib import Path

from ..fiftysix.tailguard import palettes

A = (9, 29, 17, 27, 22, 31, 16, 32, 19, 33, 24, 26, 28, 11)
B = (9, 33, 19, 32, 16, 31, 26, 28, 22, 27, 17, 24, 29, 11)


def costs(w):
    return {a + b for a, b in pairwise(w)}


def checked(w, D):
    sites = list(accumulate(w, initial=0))
    values = {q - p for p, q in combinations(sites, 2)}
    if (
        len(values) != 105
        or {h for h in values if h <= 33} != set(w)
        or values & D != costs(w)
    ):
        return None
    return (285 in values, 286 in values)


def examine(C, D):
    depth = [0] * 13
    total = evades = legal = 0

    def grow(w, room, left):
        nonlocal total, evades, legal
        depth[len(w) - 1] += 1
        if not room:
            assert len(left) == 1
            if w[-1] + A[-1] not in left:
                return
            path = w + (A[-1],)
            total += 1
            if {w[0] + w[1], w[-1] + A[-1]} != {38, 39}:
                evades += 1
                if checked(path, D) is not None:
                    legal += 1
            return
        if not any(t + A[-1] in left for t in room):
            return
        for g in room:
            p = w[-1] + g
            if p in left:
                grow(w + (g,), room - {g}, left - {p})

    grow((A[0],), set(A[1:-1]), C)
    return [depth, total, evades, legal]


def run():
    _, s = next(palettes(3))
    D = set(s)
    assert sorted(A) == sorted(B) and (A[0], A[-1]) == (B[0], B[-1])
    assert checked(A, D) == (True, True) and checked(B, D) == (False, False)
    C = costs(A)
    assert len(C & costs(B)) == 10
    records = []
    for k in (0, 2):
        for loss in combinations(sorted(C), k):
            for gain in combinations(sorted(D - C), k):
                if sum(loss) != sum(gain):
                    continue
                fees = (C - set(loss)) | set(gain)
                receipt = examine(fees, D)
                assert not receipt[-1]
                records.append([loss, gain, *receipt])
    return {"first": A, "second": B, "tests": records}


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    args = p.parse_args()
    args.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
