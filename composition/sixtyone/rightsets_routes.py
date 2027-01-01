"""Exact bottlenecks for the outstanding 32-block board exchanges."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyseven.rightsets import read
from ..fiftysix.toruslocks import Board
from ..sixty.rightsets_matrix import inversion, replay
from .rightsets_common import emit

# Search hints found by the interval descent. Each is independently
# tested by witnessing the attained peak, then closing strictly below it.
# Left, right, inherited opening price, trial width, reverse, claimed peak.
HINTS = """
0 10 40 6 0 5
0 15 42 7 1 7
0 23 44 4 0 4
0 31 44 6 0 6
1 8 40 4 0 4
1 10 42 3 0 3
1 12 42 5 1 5
1 18 44 9 0 9
1 20 44 9 0 9
1 23 44 9 0 9
1 25 44 9 0 9
1 27 44 3 0 3
1 31 44 9 1 9
4 20 44 14 1 11
4 23 44 14 0 12
4 27 44 3 0 3
7 27 42 3 0 3
8 19 41 5 1 5
8 20 42 9 0 9
8 23 44 4 0 4
8 29 44 9 0 7
8 31 44 5 1 5
10 20 42 6 0 6
10 23 44 4 0 4
10 31 44 6 0 6
12 18 42 3 0 3
12 20 42 3 0 3
12 23 44 4 0 4
12 29 44 9 0 7
12 31 44 5 1 5
15 20 40 6 0 5
15 23 42 4 0 4
16 25 42 4 0 4
18 25 40 4 0 4
27 29 38 3 0 3
27 30 38 3 0 3
"""


def controls(board, old):
    solved = []
    for i, j, goal, _, _, proof in old:
        if not proof:
            continue
        k, h, w, T = proof
        assert h == goal and replay(board, i, j, w) == (goal, T)
        assert k == inversion(board, [i, j, *w])
        solved.append([i, j, k, h, len(w)])
    assert len(solved) == 56
    h, T = replay(board, 20, 23, [20, 21, 22, 20, 21, 20, 21])
    assert h == 40
    return {"radii": solved, "seven": T}


def run():
    b = Board()
    data = read("gocstepmatrix", 59)["pairs"]
    assert list(b.order) == data["orders"]
    old = read("rightsets_matrix", 60)["swaps"]["extension"]
    settled = controls(b, old)
    closed = {(i, j, h) for i, j, h, *_, L, t in data["rows"] if h == L}
    assert len(closed) == 400
    # The four adjacent right exchanges use the separate LVI proof.
    adjacent = {(i, j, h) for i, j, h, *_, L, t in data["rows"] if i + 1 == j and L < h}
    assert adjacent == {(2, 3, 36), (5, 6, 36), (13, 14, 37), (21, 22, 37)}
    assert all(replay(b, i, j, [i])[0] == h for i, j, h in adjacent)
    closed.update(adjacent)
    hints = [list(map(int, l.split())) for l in HINTS.strip().splitlines()]
    assert [r[:3] for r in hints] == [[i, j, L] for i, j, L, H, t, k in old if not k]
    args = [
        b.order,
        *[[u, len(t), *t] for u, t in zip(b.star, b.moves, strict=True)],
        *hints,
    ]
    payload = "".join(" ".join(map(str, row)) + "\n" for row in args)
    with TemporaryDirectory() as d:
        path = Path(d) / "cross"
        check_output(
            [
                "c++",
                "-std=c++20",
                "-O2",
                "-march=native",
                Path(__file__).with_name("rightsets_intervals.cpp"),
                "-o",
                path,
            ]
        )
        text = check_output([path], text=True, input=payload)
    lines = iter(text.splitlines())
    out = []

    def record():
        return list(map(int, next(lines).split()))

    for i, j, h, k, rev, peak in hints:
        a, c = record(), record()
        assert a[:2] == [i, j] and c[:2] == [j, i]
        assert all(0 <= r[2] <= r[3] <= peak for r in (a, c))
        visits, inserted, *w = record()
        if rev:
            w.reverse()
        assert peak == inversion(b, [i, j, *w]) <= k
        price, T = replay(b, i, j, w)
        assert price == h and b.endpoint(b.order) <= price
        n, *hist = record()
        assert len(hist) == peak and sum(hist) == n > 0
        out.append(
            {
                "i": i,
                "j": j,
                "h": h,
                "k": peak,
                "isolated": [a, c],
                "search": [k, rev, visits, inserted],
                "moves": w,
                "closure": hist,
                "trace": T,
            }
        )
    assert not list(lines)
    closed.update((r[0], r[1], r[3]) for r in settled["radii"])
    closed.update((r["i"], r["j"], r["h"]) for r in out)
    assert len(closed) == 496
    assert {(i, j) for i, j, h in closed} == {
        (i, j) for i in range(32) for j in range(i + 1, 32)
    }
    return {
        "closed": sorted(Counter(h for i, j, h in closed).items()),
        "controls": settled,
        "resolved": out,
    }


if __name__ == "__main__":
    emit(run)
