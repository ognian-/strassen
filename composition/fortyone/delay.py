"""Select the best finite-delay upper envelope without switching inside a block."""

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

    tests = [(2187, 4, r) for r in (126400, 126425, 126450, 126475, 126490)]
    data = "".join(" ".join(map(str, [m, n, *coeff(r)])) + "\n" for m, n, r in tests)
    rows = []
    with TemporaryDirectory() as d:
        exe = Path(d) / "kernel"
        check_output(
            [
                "g++",
                "-O3",
                "-std=c++20",
                Path(__file__).parents[1] / "thirtyfive/delay.cpp",
                "-o",
                exe,
            ]
        )
        for (m, n, r), line in zip(
            tests, check_output([exe], text=True, input=data).splitlines(), strict=True
        ):
            k, *v = map(int, line.split())
            if k:
                assert k == m and len(v) == n + m and min(t for t in v[n:] if t) == S
                rows.append(
                    dict(
                        m=m,
                        n=n,
                        rate=r,
                        peaks=v[:n],
                        weights=[[i, t] for i, t in enumerate(v[n:]) if t],
                    )
                )

    from .common import past

    old = [t for n in (35, 36, 37, 38, 40) for t in past(n, "delay")["rows"]]
    return dict(
        tests=tests,
        rows=rows,
        comparison=[
            [
                e,
                min(
                    [
                        sum(t["peaks"])
                        * (t["rate"] * (10 if t["rate"] < 100000 else 1)) ** e,
                        t["n"],
                        t["m"],
                        t["rate"],
                    ]
                    for t in rows + old
                )[1:],
            ]
            for e in [0, 1, 16, 128, 1000, 5000]
        ],
    )
