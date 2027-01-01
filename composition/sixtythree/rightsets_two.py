"""One compulsory pair in the slice space. Covers every unmarked decomposition."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixty import rightsets_rank as lx
from ._write import emit


def inputs():
    old = lx.read("sevenlabels")["packed"][0]
    T = lx.tensor(lx.decode(old[1:]))
    goal = [((T ^ lx.tensor([lx.FIX])) >> (81 * j)) & lx.FULL for j in range(9)]
    groups = [
        {lx.outer(y, z) for _, y, z in Z if (y, z) != (32, 6)}
        for _, _, Z, _ in lx.read("split", 52)["types"]
    ]
    pool = set().union(*groups)
    Q = lx.span(goal)
    assert len(Q) == 8
    B = sorted(y for y in pool if not lx.normal(Q, y))
    assert B == [8, 8404992]
    assert any(set(B) <= G for G in groups)
    return T, goal, groups, B


def program(K):
    s = Path(lx.__file__).with_name("rightsets_ten.cpp").read_text()
    assert s.count("K = 10,") == s.count("i < 16; i *= 2") == 1
    return (
        s.replace("K = 10,", f"K = {K},")
        .replace("i < 16; i *= 2", "i < 4; i *= 2")
        .replace("kernel[16]", "kernel[4]")
    )


def solve(K, goal, B):
    n, ranks, data = lx.cases(B, goal)
    assert n == 64
    with TemporaryDirectory() as d:
        path = Path(d) / "pairs"
        check_output(
            ["g++", "-x", "c++", "-", "-std=c++20", "-O3", "-march=native", "-o", path],
            text=True,
            input=program(K),
        )
        result = check_output(
            [path], text=True, input="0 " + " ".join(map(str, data)) + "\n"
        )
    idx, labels, wide, *tail = map(int, result.split())
    assert idx == 0
    count = tail[K + 1]
    assert len(tail) == K + 2 + count * K
    return {
        "width": K,
        "labels": labels,
        "wide": wide,
        "depth": tail[: K + 1],
        "hist": sorted(Counter(ranks).items()),
        "count": count,
        "lists": [tail[K + 2 + K * i : K + 2 + K * (i + 1)] for i in range(count)],
    }


def run():
    _T, goal, _groups, B = inputs()
    return {
        "pair": B,
        "measurements": [lx.one(x) for x in B],
        "test": solve(11, goal, B),
    }


if __name__ == "__main__":
    emit(run)
