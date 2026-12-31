"""Committed early packet menus before the first purchase on every legal mask."""

from collections import Counter
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftysix.inside import instance
from ..fortyseven.common import past


def run(times, inputs):
    src = Path(__file__).with_name("_packetfront.cpp")
    with TemporaryDirectory() as folder:
        prog = Path(folder) / "all"
        check_output(["g++", "-std=c++20", "-O3", "-o", prog, src])
        axes, W = instance()
        C = Counter(
            {
                tuple(s): v
                for s, v in past(54, "maskreplay")["coefficients"]
                if len(s) == 3
            }
        )
        data = []
        for m, v, x, w in W:
            u = v - sum(C[q] for q in combinations(w, 3))
            data.append(f"{m} {x} {v} {u}\n")
        raw = check_output([prog], input="".join(data), text=True)
    total = Counter()
    out = [[], [], []]
    for line in raw.splitlines():
        p, i, j, k, t, b, r, n, m, a, c = map(int, line.split())
        assert not a & c and (m & a) == a and (m & c) == c
        assert (i, j, k) == (a.bit_count(), c.bit_count(), (m ^ a ^ c).bit_count())
        assert 1 <= b <= t <= r
        total[p, i, j, k] += n
        out[p].append([i, j, k, t, b, r, n, m, a, c])
    size = Counter(m for m, v, x, w in W)
    wanted = sum(3 ** m.bit_count() - 2 * 2 ** m.bit_count() + 1 for m in size)
    for p in range(3):
        assert total[p, 1, 1, 0] == 108 and total[p, 1, 1, 1] == 708
        assert sum(n for (q, i, j, k), n in total.items() if q == p and j) == wanted

    def strongest(pooled, col):
        return max(
            (row for row in out[0] if (row[1] == 0) == pooled), key=lambda x: x[col]
        )

    return {
        "axes": axes,
        "cuts": wanted,
        "columns": "early prescribed late_free one packing all count M A C, C=0 when pooling",
        "families": out,
        "maxima": [[strongest(p, j) for j in (3, 5)] for p in (False, True)],
    }
