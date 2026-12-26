"""Evaluate integral tariffs in batches with a shared finite game."""

import itertools
from contextlib import contextmanager
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftythree._serial import graph
from ._tariff import downstream


@contextmanager
def evaluator():
    with TemporaryDirectory() as d:
        path = Path(d) / "eval"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                Path(__file__).with_name("markeval.cpp"),
                "-o",
                path,
            ]
        )
        yield path


def raw(path, i, tariffs):
    G, R = graph(i, True)
    fields = [len(G), R[-1]]
    for f, k, A in G:
        fields.extend([f, k, len(A)])
        for a, L in A:
            fields.extend([a, len(L)])
            for j, r in L:
                fields.extend((j, r))
    lines = [" ".join(map(str, fields))]
    for row in tariffs:
        lines.append(" ".join(map(str, row)))
    v = check_output([path], input="\n".join(lines), text=True)
    assert len(v.split()) == len(tariffs)
    return list(map(int, v.split()))


def scan(path, i, tariffs):
    work = []
    pos = []
    for p, u, v, d, U in tariffs:
        Q = downstream((p, u, v), d, U)
        K = [p, u, v, d, U, Q[0][0][0], Q[1][0][0]]
        pos.append(len(work))
        for x, y in [tuple(map(min, zip(*Q[2]))), *Q[2]]:
            work.append(K + [x, y])
    W = raw(path, i, work)
    pos.append(len(W))
    return [(W[a], min(W[a + 1 : b]), W[a + 1 : b]) for a, b in itertools.pairwise(pos)]
