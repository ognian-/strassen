"""Two-date tests on a new installation designed only for calendar decisions."""

from ._units import population, sample
from .diagnosis import HOLES
from .holelaw import members
from .shortmark import histories


def frame():
    L, R = histories(population())
    X = [[int(j not in c) for j in range(8)] for c in HOLES]
    return (
        sample(1025)
        + "\n"
        + "\n".join(
            " ".join(map(str, row))
            for row in [*X, *L[::240], *R[:240], [members(j) for j in range(1, 31)]]
        )
        + "\n"
    )


def run(times=None, inputs=None):
    """Use every law in each side of the comparison. Charge zero taps too."""
    from itertools import combinations
    from math import comb
    from pathlib import Path
    from subprocess import check_output
    from tempfile import TemporaryDirectory

    source = frame()
    types = sorted({members(i) for i in range(1, 31)})

    def shared(words):
        m = 63
        for w in words:
            m &= w
        return m

    for k in range(1, len(types) + 1):
        for v in combinations(types, k):
            if not shared(v):
                assert any(not (a & b) for a, b in combinations(v, 2))
    receipts = []
    with TemporaryDirectory() as d:
        path = Path(d) / "two"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-o",
                path,
                Path(__file__).with_name("_twogaps.cpp"),
            ]
        )
        for low, goal in ((0, 37), (1, 57)):
            result = check_output([path, str(low), str(goal)], input=source, text=True)
            out = {k: [] for k in ("bill", "cut", "success")}
            for line in result.splitlines():
                t, *rest = line.split()
                out[t].append(list(map(int, rest)))
            assert len(out["success"]) == 1
            (w,) = out["success"]
            assert min(w) >= low and sum(w) == goal
            assert len(out["bill"]) == goal - 8 * low + 1
            assert len(out["cut"]) == out["bill"][-1][-1]
            for i, _, n, _, _ in out["bill"][:-1]:
                assert n * 8 >= comb(i - 8 * low + 7, 7)
            receipts.append(out)
    return {
        "types": types,
        "pairs": [[i, j] for i, j in combinations(types, 2) if not i & j],
        "runs": receipts,
    }
