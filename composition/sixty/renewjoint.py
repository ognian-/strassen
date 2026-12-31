"""Evaluate the very same moving pilots in the real and two residue galleries."""

import argparse
import json
from itertools import combinations, product
from pathlib import Path

from .renewgalleries import (
    demand,
    gallery,
    mul,
    norm,
    positive,
    probe,
    product_matrix,
    reduce,
    roots,
    sub,
)
from .renewmotion import BANK


def assay(m, t):
    H = gallery(m)
    worlds = list(product(range(2 * m), (-1, 1)))
    outputs = [
        [demand(m, product_matrix(m, H[j], h), s * t) for j, s in worlds] for h in H
    ]
    pairs = [
        (i, j)
        for i, j in combinations(range(len(worlds)), 2)
        if outputs[0][i] != outputs[0][j]
    ]
    fixed = [(j, 1) for j in range(5)]
    adaptive = [(0, 0), (-1, 0)]
    moves = list(product((-2, -1, 0), (1, 2)))
    readings = {
        (j, p): [probe(D, *BANK[p]) for D in outputs[j]]
        for j, p in set(fixed + adaptive + moves)
    }

    result = []
    for prime in (0, 59, 61):
        root = min(roots(m, prime)) if prime else None
        cells = {}
        for call, values in readings.items():
            width = 400 * norm(BANK[call[1]][0]) * norm(BANK[call[1]][1])
            distinguishes = set()
            for a, b in pairs:
                d = sub(values[a], values[b])
                if (
                    reduce(d, root, prime)
                    if prime
                    else positive(m, sub(mul(m, d, d), (width, 0)))
                ):
                    distinguishes.add((a, b))
            cells[call] = distinguishes
        left = set(pairs)
        counts = [len(left)]
        for call in fixed:
            left -= cells[call]
            counts.append(len(left))
        # Quotient by repeated physical matrices before looking for overlapping
        # reply intervals. Equality up to centre persists after every motion.
        representatives = []
        for j, r in enumerate(outputs[0]):
            i = outputs[0].index(r)
            if i == j:
                representatives.append(j)
            else:
                assert all(C[j] == C[i] for C in outputs)
        survivors = []
        for i, j in combinations(representatives, 2):
            if all((i, j) not in cells[c] for c in adaptive):
                survivors.append([i, j, [c for c in moves if (i, j) in cells[c]]])
        edges = {(i, j) for i, j, _ in survivors}
        triangles = [
            p
            for p in combinations(representatives, 3)
            if all(e in edges for e in combinations(p, 2))
        ]
        short = set(pairs)
        for loc, p in product((0, -1, -2), (1, 2)):
            short -= cells[loc, p]
        result.append(
            [prime, counts, survivors, triangles, sorted(left), sorted(short)]
        )
    return {"m": m, "t": t, "results": result}


def run():
    return [assay(m, t) for m, t in product((5, 6), (11, 31))]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    file = parser.parse_args().out
    file.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
