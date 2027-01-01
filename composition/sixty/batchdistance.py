"""LX. Ternary exclusion in four CZ copies, plus exact sharpness controls."""

from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from .walkcells import save


def search():
    here = Path(__file__)
    parent = here.parents[1] / "fiftyseven" / "_singular.cpp"
    with TemporaryDirectory() as d:
        path = Path(d) / "search.cpp"
        path.write_text(
            parent.read_text().split("struct Stats {")[0]
            + here.with_suffix(".cpp").read_text()
        )
        exe = path.with_suffix("")
        check_output(["g++", "-std=c++20", "-O2", str(path), "-o", str(exe)])
        result = check_output([str(exe)], text=True)
    records, orbits, rejected = [], [], []
    for row in result.splitlines():
        name, *values = row.split()
        x = list(map(int, values))
        if name == "counts":
            assert len(x) == 25 and not any(x[-4:])
            records.append(
                {"starts": x[0], "tests": [x[i : i + 3] for i in range(1, 22, 3)]}
            )
        elif name == "orbits":
            orbits.append(x)
        else:
            assert name == "row" and len(x) == 17 and x[0] < 14
            rejected.append(
                {
                    "bound": x[0],
                    "witness": x[1:3],
                    "signed_masks": [x[i : i + 2] for i in range(3, 17, 2)],
                }
            )
    assert len(records) == 3 and len(rejected) == records[0]["tests"][-1][1]
    return {
        "by_scalar_marks": records,
        "anchor_orbits": orbits,
        "only_distance": rejected,
    }


def rectangle(P, Q):
    def coeff(e):
        _x, _y, a, b = e
        return (a + b) * (a - b)

    def pairing(e, f):
        x, y, a, b = e
        i, j, c, d = f

        def h(x, y):
            return (-1) ** ((x & y).bit_count())

        assert (
            a * c * h(x, i) + a * d * h(x, j) + b * c * h(y, i) + b * d * h(y, j) == 1
        )
        z = b * d * h(x, i) - a * d * h(y, i) - b * c * h(x, j) + a * c * h(y, j)
        return str(z), str(z / (coeff(e) * coeff(f))), int(h(x ^ y, i ^ j) < 0)

    A = [[pairing(e, f) for f in Q] for e in P]

    def data(P):
        return [[x, y, str(a), str(b)] for x, y, a, b in P]

    return {"P": data(P), "Q": data(Q), "cells": A}


def boards():
    # The first board disallows the rank-one closure at rank two.
    # The second has a full sign pivot, with one invertible corner remaining.
    return [
        rectangle(
            [(0, 1, Q(-1), Q(2)), (2, 6, Q(-2), Q(3)), (7, 14, Q(-2), Q(-1))],
            [
                (0, 8, Q(-1), Q(2)),
                (2, 6, Q(2, 3), Q(1, 3)),
                (11, 12, Q(-3, 8), Q(-1, 8)),
            ],
        ),
        rectangle(
            [(0, 1, Q(3, 2), Q(-1, 2)), (2, 3, Q(2), Q(-1)), (4, 12, Q(-10), Q(12))],
            [
                (0, 4, Q(3, 4), Q(1, 4)),
                (1, 3, Q(5, 12), Q(1, 12)),
                (5, 15, Q(5, 12), Q(1, 12)),
            ],
        ),
    ]


def cubic():
    def weight(i, others):
        a, b, c = others
        return Q(-a * b * c - a - b - c, (i - a) * (i - b) * (i - c))

    points = range(1, 8)
    A = []
    for j in range(1, 5):
        S = set(range(j, j + 4))
        A.append([weight(i, S - {i}) if i in S else Q(0) for i in points])
    assert all(
        [sum(t * i**k for i, t in zip(points, row)) for k in range(4)] == [1, 0, 1, 0]
        for row in A
    )
    heights = [a * b * c + a + b + c for a, b, c in combinations(points, 3)]

    def matrices(u):
        out = []
        for t in points:
            f = Q(1 + u * t, 1 - u * u)
            row = [f * (1 - u * t), f * (t - u)]
            out.append(row + [t * x for x in row])
        for r in A:
            assert [sum(t * x for t, x in zip(r, c)) for c in zip(*out)] == [1, 0, 0, 1]
        return [[str(x) for x in r] for r in out]

    return {
        "stencils": [[str(t) for t in row] for row in A],
        "min_triple": min(heights),
        "samples": [[u, matrices(u)] for u in (0, 2)],
    }


def run():
    return {"ternary": search(), "partial": boards(), "seven": cubic()}


if __name__ == "__main__":
    save(run())
