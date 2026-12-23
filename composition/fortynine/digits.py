"""One binary parity-dependent insertion. Check the subsequence sets independently."""

from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory


def run(times, inputs):
    with TemporaryDirectory() as d:
        path = Path(d) / "labels"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-march=native",
                "-O3",
                Path(__file__).with_suffix(".cpp"),
                "-o",
                path,
            ]
        )
        out = [
            list(map(int, t.split()))
            for t in check_output([path], text=True).splitlines()
        ]
    seen = set()
    if len(out[-1]) > 3:
        n, _, _, s, other, q, b, *seq = out[-1]
        for j, t in enumerate(i for i in range(64) if i.bit_count() == 3):
            w = [t >> k & 1 for k in seq]
            w.insert(
                other if (t & q).bit_count() % 2 else s,
                (b >> ((t & q).bit_count() % 2)) & 1,
            )
            sub = {
                tuple(x for h, x in enumerate(w) if h not in e)
                for e in combinations(range(n + 1), 2)
            }
            assert not seen & sub
            seen |= sub
    return {"rows": out, "words": len(seen)}
