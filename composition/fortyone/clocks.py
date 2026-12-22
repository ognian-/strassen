"""Threshold against unrestricted single-product motion."""

from ..forty.clocks import instances
from fractions import Fraction as F


def run(times, inputs):
    out = instances()
    from tempfile import TemporaryDirectory
    from subprocess import check_output
    from pathlib import Path

    def solve(job):
        i, j, k, (forms, lines) = job
        raw = " ".join(
            map(
                str,
                [len(forms), len(lines), *(x for row in forms + lines for x in row)],
            )
        )
        p, q, n, *z = map(int, check_output([exe], input=raw, text=True).split())

        def price(u, v, d):
            scores = sorted(abs(a * d + b * u + c * v) for a, b, c in forms)
            return F(scores[-5], scores[-1])

        def record(u, v, d):
            return [str(F(u, d)), str(F(v, d)), str(price(u, v, d))]

        assert price(*z[:3]) == F(p, q)
        log = [record(*z[:3])]
        if n:
            assert price(*z[3:6]) == F(p, q) > price(*z[6:])
            assert price(*(x + y for x, y in zip(z[3:6], z[6:]))) < F(p, q)
            log.extend([record(*z[3:6]), record(*z[6:])])
        return [i, j, k, n, log]

    from concurrent.futures import ThreadPoolExecutor

    with TemporaryDirectory() as tmp, ThreadPoolExecutor(3) as pool:
        exe = Path(tmp) / "square"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).with_name("budget.cpp"),
                "-lgmpxx",
                "-lgmp",
                "-o",
                exe,
            ]
        )
        out = list(pool.map(solve, out))
    return out
