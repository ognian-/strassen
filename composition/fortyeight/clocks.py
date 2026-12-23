"""Price every split at a common total through spend one."""

from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction as F
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..forty.clocks import instances
from ..fortytwo.common import get


def run(times, inputs):
    with TemporaryDirectory() as tmp, ThreadPoolExecutor(8) as pool:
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

            upper = check(F(1))
            trials = [upper[:3]]
            if upper[2]:
                u, v, d, x1, x2 = upper[3:]
                lo, hi = F(x1, x2), F(u + v, d)
                assert hi > T and hi - lo <= F(1, 2**18)

                def active(a, b):
                    q = sorted(
                        (abs(p * d + x * a + y * b), idx, p * d + x * a + y * b)
                        for idx, (p, x, y) in enumerate(map(swap, forms))
                    )
                    return [[q[t][1], q[t][2]] for t in (-5, -1)]

                left, right = active(u, v), active(0, u + v)
                assert abs(left[0][1] * right[1][1]) < abs(right[0][1] * left[1][1])
                trials.append([str(lo), str(hi), u, v, d, left, right])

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
