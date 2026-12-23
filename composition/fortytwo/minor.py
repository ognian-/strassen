"""Lower iteration on the rounded four-letter operator with a unit floor."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory


def run(times, inputs):
    S = 10**15

    def coeff(r):
        a, b = 100000, r

        def up(x, y):
            return (x + y - 1) // y

        return [up(S * a**152, (b - a) * b**151)] + [
            up(S * a ** (j + 1), b ** (j + 1)) for j in range(1, 151)
        ]

    from .common import get, past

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
                Path(__file__).with_name("minor.cpp"),
                "-o",
                exe,
            ]
        )
        lines = check_output(
            [exe],
            text=True,
            input=" ".join(map(str, [m, 4, *coeff(best["rate"]), *x, *y])),
        ).splitlines()
    *logs, w = [list(map(int, t.split())) for t in lines]
    assert logs[0][2] == 1215 and logs[1][2] == 0 and len(w) == m
    required = [j for j in range(m) if x[j] < w[j]]
    return dict(
        trials=logs[:10],
        bounds=logs[10:],
        forced=required,
        changed=[j for j in range(m) if x[j] != y[j]],
    )
