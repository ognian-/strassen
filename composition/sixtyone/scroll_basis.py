"""Recover exact diagonal coordinates for the determinant experiment."""

import argparse
import json
from itertools import product
from math import gcd
from pathlib import Path

from .scroll_field import ETA, ONE, ZERO, K, T

LABEL = (0, 1, -1, 2, -2)
U = tuple(pow(3, j, 11) for j in range(5))
G = 1 + 2 * sum(T**j for j in U)
assert G * G == -11


def action(k):
    return [
        [(T ** (x * y % 11) - T ** (-x * y % 11)) * T ** (k * y * y % 11) for y in U]
        for x in U
    ]


def apply(M, v):
    return [sum(x * y for x, y in zip(row, v, strict=True)) for row in M]


def basis(k):
    R = action(k)
    P = [[ONE, ZERO, ZERO, ZERO, ZERO]]
    for _ in range(6):
        P.append(apply(R, P[-1]))
    if P[-1] != [G**6, 0, 0, 0, 0]:
        return None
    cols = []
    for j in LABEL:
        col = [
            sum(P[n][i] * (G ** (5 - n)) * ETA ** ((-j * n) % 6) for n in range(6))
            for i in range(5)
        ]
        if not any(col):
            return None
        h = gcd(*(a for x in col for a in x.n))
        assert all(x.d == 1 for x in col)
        v = [x / h for x in col]
        assert apply(R, v) == [G * ETA ** (j % 6) * x for x in v]
        cols.append(v)
    return [list(z) for z in zip(*cols, strict=True)]


def transform(M):
    out = {}
    for i, j, k in product(range(5), repeat=3):
        q = "".join("xaAbB"[n] for n in sorted((i, j, k)))
        out[q] = out.get(q, 0) + sum(
            row[i] * row[j] * M[(s + 1) % 5][k] for s, row in enumerate(M)
        )
    return {q: h for q, h in out.items() if h}


def run():
    successes = []
    for k in range(11):
        M = basis(k)
        if M is not None:
            successes.append(k)
    k = successes[0]
    M = basis(k)
    D = transform(M)
    assert set(D) == {"xxx", "xaA", "xbB", "AAb", "aaB", "bbb", "BBB"}
    return {"k": k, "valid": successes, "M": M, "terms": D}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", required=True, type=Path)
    cli.parse_args().out.write_text(
        json.dumps(run(), default=K.packet, separators=(",", ":")) + "\n"
    )
