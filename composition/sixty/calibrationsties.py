"""Exact second price after the 52 physical file-pair assignments."""

import argparse
import json
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from types import FunctionType

import numpy as np

from test_composition59_sharedlengths import minimum, packwords

from ..fortyseven.common import past


def windows(costs):
    answer = []
    for i, (z, w) in enumerate(costs):
        L = [(Q(), Q(), 0)]
        U = []
        for j, (v, h) in enumerate(costs):
            if j != i:
                (L if j > i else U).append((Q(z - v, j - i), Q(w - h, j - i), j + 1))
        lo = Q()
        hi = None
        empty = False
        for a, b, _ in L:
            for c, d, _ in U:
                if d > b:
                    lo = max(lo, (a - c) / (d - b))
                elif b > d:
                    x = (c - a) / (b - d)
                    hi = x if hi is None else min(hi, x)
                elif a >= c:
                    empty = True
        if empty or (hi is not None and lo >= hi):
            answer.append(None)
        else:
            answer.append([str(lo), str(hi) if hi is not None else None])
    return answer


def files():
    data = past(60, "calibrationsmenus")
    pairs = list(combinations(past(59, "sharedlengths")["widths"], 2))
    raw = past(54, "pascaldata")
    found = []

    def record(X, a, b, B, rank):
        blob, reads, misses = packwords(X, a, b, B, rank)
        found.append([sha256(blob).hexdigest(), B])
        return blob, reads, misses

    fit = FunctionType(minimum.__code__, dict(minimum.__globals__, packwords=record))
    for j, i, z, S, (h, (b, t)), moves in data["witness"]:
        X = (
            np.frombuffer(bytes.fromhex(raw[j][3]), dtype="<i2")
            .astype(np.int64)
            .reshape(-1, 2)
        )
        price, W, minimal = fit(X, *pairs[i], S)
        s = b[1] + t[1]
        local = min([s] + [g[0][1] + g[1][1] for _, _, (_, g) in moves])
        assert z == price and minimal <= local
        assert len(found) == 1
        yield [j, i, z, s, local, int(minimal), list(W.items()), *found.pop()]


def run():
    rows = list(files())
    data = past(60, "calibrationsmenus")
    menus = []
    for t in (3, 4, 5):
        prices = {(row[0], row[1]): row[t] for row in rows}
        costs = []
        for z, plans, _, _ in data["plans"]:
            w = min(sum(prices[j, i] for j, i in enumerate(p)) for p in plans)
            costs.append([z, w])
        menus.append([costs, windows(costs)])
    assert menus[2][0][0] == [634404, 787608]
    return {"files": rows, "menus": menus}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
