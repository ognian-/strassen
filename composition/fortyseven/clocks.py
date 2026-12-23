"""Price every split at a common total through each preferred optimum."""

from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction as F
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..forty.clocks import instances
from ..fortytwo.common import get


def run(times, inputs):
    with TemporaryDirectory() as tmp, ThreadPoolExecutor(3) as pool:
        exe = Path(tmp) / "strip"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).with_name("strip.cpp"),
                "-lgmpxx",
                "-lgmp",
                "-o",
                exe,
            ]
        )

        def solve(row):
            job, ref = row
            i, j, k, (forms, lines) = job
            x, y, _ = ref[-1][0]
            T = F(x) + F(y)
            assert 0 < T < 1

            def swap(q):
                return [q[0], q[2], q[1]] if not F(y) else q

            def check(z):
                text = [
                    len(forms),
                    len(lines),
                    *(x for q in forms + lines for x in swap(q)),
                    1,
                    z.numerator,
                    z.denominator,
                ]
                return list(
                    map(
                        int,
                        check_output(
                            [exe], input=" ".join(map(str, text)), text=True
                        ).split(),
                    )
                )

            trials = [[0, *check(T)]]
            assert trials[0][3] == 0
            return [i, j, k, str(T), int(bool(F(y))), trials]

        return list(
            pool.map(
                solve,
                [
                    (q, r)
                    for q, r in zip(instances(), get("clocks"), strict=True)
                    if sum(map(F, r[-1][0][:2]))
                ],
            )
        )
