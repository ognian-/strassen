"""Can one label pair close the XOR gap?"""

from collections import defaultdict
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ._lights import Lights
from .latched import XOR


def source(g):
    n = {x: k for k, x in enumerate(g.nodes)}
    labels = {i: t for t, i in enumerate(sorted({j for _, j, _ in g.edges}))}
    assert len(labels) <= 32 and len(XOR) == 14
    ranks = defaultdict(set)
    for H in g.H[1:]:
        for s, w, x in H:
            W = "".join("a" if j == 23 else g.name[j] for j in w)
            assert sorted(g.word(x)) == sorted(W)
            ranks[g.word(x)].add(W)
    nodes = [(s, T[s], sorted(ranks[s])) for T in g.classes[1:] for s in T]
    assert (
        max(sum(max(map(XOR.index, s)) == i for s, k, R in nodes) for i in range(14))
        <= 64
    )
    yield str(len(nodes))
    for s, k, R in nodes:
        yield f"{s} {k} {len(R)} " + " ".join(R)
    yield f"{len(n)} {len(g.edges)}"
    for x in g.nodes:
        yield str(sum(1 << XOR.index(j) for j in g.word(x)))
    for x, i, y in g.edges:
        yield f"{n[x]} {labels[i]} {n[y]}"


def run(times, inputs):
    S = "\n".join(source(Lights()))
    with TemporaryDirectory() as d:
        path = Path(d) / "pair"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                "-Wall",
                "-Wextra",
                Path(__file__).with_suffix(".cpp"),
                "-o",
                path,
            ]
        )
        out = check_output([path], text=True, input=S).splitlines()
    rows = [list(map(int, t.split())) for t in out]
    assert len(rows) == 55 and all(row[2] == 63 and row[14] == 0 for row in rows)
    return {
        "columns": XOR,
        "cases": rows,
        "totals": [sum(f) for f in zip(*(q[2:] for q in rows))],
    }
