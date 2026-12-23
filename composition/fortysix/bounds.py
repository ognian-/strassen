"""Sandwich all intermediate least fixed points between two integer certificates."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from .common import past


def run(times, inputs):
    S = 10**15
    a = 100000
    best = min(past(41, "delay")["rows"], key=lambda t: t["rate"])
    m = best["m"]
    upper = dict(best["weights"])

    def coeff(b):
        def up(x, y):
            return (x + y - 1) // y

        return [up(S * a**152, (b - a) * b**151)] + [
            up(S * a ** (j + 1), b ** (j + 1)) for j in range(1, 151)
        ]

    with TemporaryDirectory() as d:
        path = Path(d) / "floor"
        source = Path(__file__).parents[1] / "fortythree/minor.cpp"
        check_output(
            [
                "g++",
                "-O3",
                "-march=native",
                "-std=c++20",
                "-DACTIVE",
                source,
                "-o",
                path,
            ]
        )
        records = []
        for r in (best["rate"], 126449):
            w = [upper.get(j, 0) for j in range(m)]
            row = list(
                map(
                    int,
                    check_output(
                        [path],
                        text=True,
                        input=" ".join(map(str, [m, 4, *coeff(r), *w, *w])),
                    ).split(),
                )
            )
            i, *z = row
            assert len(z) == 2 * m
            t, v = z[:m], z[m:]
            assert all(y == max(S, x) for j, (x, y) in enumerate(zip(t, v)) if j % 3)
            records.append([r, i, t])
    assert all(x >= y for x, y in zip(records[0][2], records[1][2]))
    classes = []
    for h in (1, 2, 4, 5, 7, 8):
        a, b = [r[-1][h::9] for r in records]
        classes.append(
            [h, min(b) - S, max(a) - S, sum(x > S >= y for x, y in zip(a, b))]
        )
    return dict(records=records, classes=classes)
