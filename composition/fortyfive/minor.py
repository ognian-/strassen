"""Lower iteration on the rounded four-letter operator with a unit floor."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory


def run(times, inputs, limit=126432):
    S = 10**15

    def coeff(r):
        a, b = 100000, r

        def up(x, y):
            return (x + y - 1) // y

        return [up(S * a**152, (b - a) * b**151)] + [
            up(S * a ** (j + 1), b ** (j + 1)) for j in range(1, 151)
        ]

    from ..fortytwo.common import get, past

    old = min(past(40, "delay")["rows"], key=lambda t: t["rate"])
    best = min(get("delay")["rows"], key=lambda t: t["rate"])
    m = best["m"]

    def weights(row):
        w = [0] * m
        for i, v in row["weights"]:
            w[i] = v
        return w

    x, y = map(weights, (old, best))
    with TemporaryDirectory() as d:
        exe = Path(d) / "minor"
        check_output(
            [
                "g++",
                "-march=native",
                "-O3",
                "-std=c++20",
                Path(__file__).parents[1] / "fortythree/minor.cpp",
                "-o",
                exe,
            ]
        )
        results = []
        for rate in range(best["rate"], limit):
            k, *w = map(
                int,
                check_output(
                    [exe],
                    text=True,
                    input=" ".join(map(str, [m, 4, *coeff(rate), *x, *y])),
                ).split(),
            )
            assert k < 1500
            forced = [i for i in range(m) if w[i] > x[i]]
            results.append([rate, k, forced, w])

        log = []
        for a, b in zip(results, results[1:]):
            gone = sorted(set(a[2]) - set(b[2]))
            assert set(b[2]) <= set(a[2])
            log.append([b[0], b[1], gone, sorted(set(i % 9 for i in gone))])
        return log
