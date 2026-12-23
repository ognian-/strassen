"""Compare the two-dimensional score with an affordable moving axis."""

from fractions import Fraction as F

from ..forty.clocks import instances


def run(times, inputs, reciprocal=False, majority=False):
    out = instances()
    from pathlib import Path
    from subprocess import check_output
    from tempfile import TemporaryDirectory

    def solve(row):
        job, ref = row
        i, j, k, (forms, lines) = job
        x, y, _ = ref[-1][0]
        T = F(x) + F(y)
        assert T < 1
        trials = []
        if T:
            # Standardize cost by rescaling the nonpreferred coordinate.
            for k0 in [1] if majority else [16, 64, 256, 1]:
                den = 1

                def scale(t):
                    a, b, c = t
                    if majority and k0 == 1:
                        return [a, c, b]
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
                            int(majority or bool(F(y))),
                            T.numerator,
                            T.denominator,
                        ],
                    )
                )
                counts = list(
                    map(
                        int,
                        check_output(
                            [second if k0 == 1 else exe], input=raw, text=True
                        ).split(),
                    )
                )
                trials.append([k0 if k0 != 1 else 0, *counts])
                if counts[-1]:
                    break
        return [i, j, k, str(T), int(bool(F(y))), trials]

    from concurrent.futures import ThreadPoolExecutor

    from ..fortytwo.common import get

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
        from collections import Counter

        second = Path(tmp) / "free"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).with_name("free.cpp"),
                "-lgmpxx",
                "-lgmp",
                "-o",
                second,
            ]
        )
        controls = get("clocks")
        minority = Counter(
            bool(F(row[-1][0][1])) for row in controls if sum(map(F, row[-1][0][:2]))
        ).most_common()[-1][0]
        out = list(
            pool.map(
                solve,
                [
                    (q, r)
                    for q, r in zip(out, controls, strict=True)
                    if bool(F(r[-1][0][1])) == (minority ^ majority)
                    and sum(map(F, r[-1][0][:2]))
                ],
            )
        )
    return out
