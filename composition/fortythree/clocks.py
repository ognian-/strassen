"""Compare the two-dimensional score with an affordable moving axis."""

from ..forty.clocks import instances
from fractions import Fraction as F


def run(times, inputs, reciprocal=False):
    out = instances()
    from tempfile import TemporaryDirectory
    from subprocess import check_output
    from pathlib import Path

    def solve(row):
        job, ref = row
        i, j, k, (forms, lines) = job
        x, y, _ = ref[-1][0]
        T = F(x) + F(y)
        assert T < 1
        trials = []
        if T:
            # Standardize cost by rescaling the nonpreferred coordinate.
            for k0 in [3, 4, 8] if reciprocal else [2, 8, 64, 1024, 65536]:
                den = 1 if reciprocal else k0 - 1

                def scale(t):
                    a, b, c = t
                    return [
                        a * (den),
                        b * (k0 if F(y) else den),
                        c * (den if F(y) else k0),
                    ]

                raw = " ".join(
                    map(
                        str,
                        [
                            len(forms),
                            len(lines),
                            *(x for row in forms + lines for x in scale(row)),
                            int(bool(F(y))),
                            T.numerator,
                            T.denominator,
                        ],
                    )
                )
                counts = list(
                    map(int, check_output([exe], input=raw, text=True).split())
                )
                trials.append([k0, *counts])
                if not reciprocal and not counts[-1]:
                    break
        return [i, j, k, str(T), int(bool(F(y))), trials]

    from ..fortytwo.common import get
    from concurrent.futures import ThreadPoolExecutor

    with TemporaryDirectory() as tmp, ThreadPoolExecutor(3) as pool:
        exe = Path(tmp) / "square"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).parents[1] / "fortytwo/axis.cpp",
                "-lgmpxx",
                "-lgmp",
                "-o",
                exe,
            ]
        )
        out = list(pool.map(solve, zip(out, get("clocks"), strict=True)))
    return out
