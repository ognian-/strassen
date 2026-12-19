"""Fifteen-slot census followed by sampling in sorted rank triples."""

import json
from math import comb
from pathlib import Path

from ..thirteen.matrix import survey, variants

HERE = Path(__file__).parent


def population(times, inputs):
    panel = survey("population", [(k, ()) for k, h in variants()], times, 6, HERE)
    out = {}
    for k, lines in panel.items():
        bins = {}
        for line in lines:
            tag, n, r, *sample = line.split()
            n, r = int(n), int(r)
            if len(set(sample)) != (n - r if tag[-1] == "8" else min(128, n - r)):
                raise ArithmeticError("sampling")
            bins[tag] = dict(count=n, rejected=r, sample=list(map(int, sample)))
        if sum(b["count"] for b in bins.values()) != comb(23, 15):
            raise ArithmeticError("population")
        out[k] = bins
    return out


def run(times, inputs):
    panel = json.loads((inputs / "population.json").read_text())
    jobs = []
    for k, data in panel.items():
        masks = [m for b in data.values() for m in b["sample"]]
        jobs.extend((k, masks[j : j + 16]) for j in range(0, len(masks), 16))
    samples = survey("matrix", jobs, times, 8, HERE)
    out = {}
    for k, lines in samples.items():
        rows = [list(map(int, line.split())) for line in lines]
        if [x[0] for x in rows] != [m for b in panel[k].values() for m in b["sample"]]:
            raise ArithmeticError("coverage")
        out[k] = rows
    return out
