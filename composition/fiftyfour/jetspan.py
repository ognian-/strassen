"""Exact fixed positional jets. The upper tree needs only collisions."""

from collections import Counter
from math import comb
from pathlib import Path
from subprocess import check_output
from subprocess import run as compile_cpp
from tempfile import TemporaryDirectory
from time import perf_counter


def measure(mask, orders):
    pos = [i for i in range(mask.bit_length()) if mask >> i & 1]
    return (
        mask & 1,
        len(pos),
        sum((-1) ** i for i in pos),
        *(sum(comb(i, j) for i in pos) for j in orders),
    )


def upper():
    D = {}
    for line in Path(__file__).with_name("_collisions.txt").read_text().splitlines():
        r, s, t, M, u, v = map(int, line.split())
        J = tuple(j for j in (r, s, t) if j)
        assert 0 <= v < u and u.bit_length() == M + 1 and not (v & u)
        assert measure(u, J) == measure(v, J)
        assert J not in D
        D[J] = [M, u, v]
    proposals = [set() for _ in range(5)]

    def walk(J):
        proposals[len(J)].add(J)
        if len(J) == 4:
            return
        M = D[J][0]
        for j in range((J[-1] + 1) if J else 1, M + 1):
            walk((*J, j))

    walk(())
    assert set(D) == set.union(*proposals[:4])
    return D, proposals


def solve(name, times):
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "jet"
        compile_cpp(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                str(Path(__file__).with_name(name + ".cpp")),
                "-o",
                str(path),
            ],
            check=True,
        )
        a = perf_counter()
        D = [
            list(map(int, q.split()))
            for q in check_output([str(path)], text=True).splitlines()
        ]
        times[name] = perf_counter() - a
        return D


def run(times, inputs):
    D, proposals = upper()
    out = []
    winners = set()
    for P in proposals[:4]:
        top = max(D[J][0] for J in P)
        W = sorted(J for J in P if D[J][0] == top)
        winners.update(W)
        out.append([len(P), top, W, sorted(Counter(D[J][0] for J in P).items())])
    proof = solve("jetspan", times)
    for r, s, t, m, u, v, _ in proof:
        J = tuple(i for i in (r, s, t) if i)
        winners.remove(J)
        assert measure(u, J) == measure(v, J) and u > v >= 0
        assert D[J][0] == m
    assert not winners
    long = solve("longword", times)
    assert [i for i, y in long] == list(range(89, 220))
    return {
        "upper": out,
        "four": len(proposals[4]),
        "proof": proof,
        "guard": long,
        "maxima": [
            [n, [comb(n, j + 1).bit_length() for j in (3, 9, 26, 89)]]
            for n in (95, 220)
        ],
    }
