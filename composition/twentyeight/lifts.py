"""Supported prices for a global mask dictionary, including boundary ties."""

import json
from fractions import Fraction as F
from itertools import combinations
from math import gcd

from ..twentyseven.lifts import run as legacy
from .common import ARCHIVE, XXVI, get


def vertices(scores):
    corners = set()
    for a, h, b in scores:
        lines = [(1, 0, 0), (0, 1, 0)] + [(a - i, h - j, c - b) for i, j, c in scores]
        for (u, v, z), (p, q, w) in combinations(lines, 2):
            det = u * q - p * v
            if not det:
                continue
            x, y = F(z * q - w * v, det), F(u * w - p * z, det)
            if x >= 0 and y >= 0 and all(s * x + t * y <= c for s, t, c in lines[2:]):
                corners.add((x, y))

    def minimum(x, y):
        v = [a * x + h * y + b for a, h, b in scores]
        return [
            str(x),
            str(y),
            str(min(v)),
            [i for i, t in enumerate(v) if t == min(v)],
        ]

    return [minimum(*p) for p in sorted(corners)]


def run(times, inputs):
    assert json.loads(json.dumps(legacy({}, ARCHIVE))) == get("lifts")
    panel = get("paired", inputs)
    rows = panel["cuts"]
    scores = []
    witnesses = []
    prior = get("paired")
    assert len(rows) == len(prior) == 48
    for a, h, b, path in panel["frontier"]:
        all_masks = []
        n = w = 0
        for row, i in zip(rows, path, strict=True):
            masks, price, edits, det = row["prices"][i]
            assert len(det) == 8 and all(gcd(6, d) == 1 for d in det)
            n += len(edits)
            w += sum(m.bit_count() for j, y, m, e in edits)
            all_masks += masks
        assert (a, h, b) == (len(set(all_masks)), len(all_masks), n + w)
        scores.append((a, h, b))
        witnesses.append([sorted(set(all_masks)), n, w])
    assert witnesses[-1][1:] == [62, 147]
    for s, c, ties in get("lifts")["prices"]:
        fee = F(s)
        assert (
            F(c)
            == min(b + fee * h for a, h, b in scores)
            == min(209 + 24 * fee, 227 + 6 * fee, 239)
        )
        for row, old, ids in zip(rows, prior, ties, strict=True):
            v = [b + fee * n for n, b, *_ in old["prices"]]
            assert [i for i, x in enumerate(v) if x == min(v)] == ids
            assert min(b + fee * len(m) for m, b, *_ in row["prices"]) == min(v)
    # The dual lower certificates for the earlier strict-address obstructions.
    cuts = get("paired", XXVI)
    assert sum(r["blocked"] for r in cuts) == 12
    before = [
        sum(
            min(
                w
                for cap, w, *_ in r["frontier"]
                if not fixed or cap == r["frontier"][0][0]
            )
            for r in cuts
        )
        for fixed in (True, False)
    ]
    assert before == [188, 154]
    return dict(
        control=before, scores=scores, witnesses=witnesses, vertices=vertices(scores)
    )
