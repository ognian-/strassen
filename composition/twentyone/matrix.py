"""Forced branches and conditional projection trials use separate counters."""

import json
from itertools import combinations
from pathlib import Path

from ..campaign20 import ARCHIVE
from ..thirteen.matrix import survey


def dimension(vectors):
    b = {}
    for w in vectors:
        while w:
            i = w.bit_length()
            if i not in b:
                b[i] = w
                break
            w ^= b[i]
    return len(b)


def dense():
    out = set()
    for points in combinations(range(1, 16), 12):
        lines = [
            (1 << i) | (1 << j) | (1 << k) for i, j, k in combinations(points, 3) if i ^ j == k
        ]
        out.add((len(lines), dimension(lines)))
    assert all(r == 8 for n, r in out)
    return sorted(out)


def run(times, inputs):
    old = json.loads((ARCHIVE / "matrix.json").read_text())
    pop = json.loads((ARCHIVE / "population.json").read_text())
    masks = {}
    for k, data in old.items():
        small = {v for tag, b in pop[k].items() if tag[-1] == "8" for v in b["sample"]}
        masks[k] = [m for m, r, *_ in data if m in small and not r]
    jobs = [(k, v[i : i + 8]) for k, v in masks.items() for i in range(0, len(v), 8)]
    result = survey("matrix", jobs, times, 6, Path(__file__).parent)
    out = {}
    for k, lines in result.items():
        out[k] = [list(map(int, line.split())) for line in lines]
        if [row[0] for row in out[k]] != masks[k]:
            raise ArithmeticError("coverage")
    return dict(lines=dense(), windows=out)
