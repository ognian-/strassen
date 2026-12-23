"""Compare the two-dimensional score with an affordable moving axis."""

from ..forty.clocks import instances
from fractions import Fraction as F


def run(times, inputs):
    out = instances()
    from tempfile import TemporaryDirectory
    from subprocess import check_output
    from pathlib import Path

    def solve(row):
        job, ref = row
        i, j, k, (forms, lines) = job
        raw = " ".join(
            map(
                str,
                [len(forms), len(lines), *(x for row in forms + lines for x in row)],
            )
        )

        assert [i, j, k] == ref[:3]
        x, y, _ = ref[-1][0]
        T = F(x) + F(y)
        extra = [0, 0, 0]
        if T:
            raw += f" {int(bool(F(y)))} {T.numerator} {T.denominator}"
            extra = list(map(int, check_output([exe], input=raw, text=True).split()))
        return [i, j, k, str(T), *extra]

    from .common import get
    from concurrent.futures import ThreadPoolExecutor

    with TemporaryDirectory() as tmp, ThreadPoolExecutor(3) as pool:
        exe = Path(tmp) / "square"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).with_name("axis.cpp"),
                "-lgmpxx",
                "-lgmp",
                "-o",
                exe,
            ]
        )
        out = list(pool.map(solve, zip(out, get("clocks"), strict=True)))
    return out
