"""Sandwich all intermediate least fixed points between two integer certificates."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fortyfive.cohorts import run as cohorts
from .common import get, past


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
        table = {}

        def evaluate(r):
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
            table[r] = t
            return any(x <= S for k, x in enumerate(t) if k % 3 and k % 9 != 7)

        lo = 126449
        hi = 126550
        while not evaluate(hi):
            hi += 200
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if evaluate(mid):
                hi = mid
            else:
                lo = mid
        A = get("bounds")["records"][1][-1]
        a = table.get(lo, A)
        b = table[hi]
        assert all(x >= y for x, y in zip(a, b))
        return dict(
            bracket=[lo, hi],
            checked=sorted(table),
            first=[i for i, x in enumerate(b) if i % 3 and i % 9 != 7 and x <= S],
            classes=[
                [h, sum(x > S >= y for x, y in zip(A[h::27], b[h::27]))]
                for h in (7, 16, 25)
            ],
            endpoints=[a, b],
            cohorts=cohorts(times, inputs, 11),
        )
