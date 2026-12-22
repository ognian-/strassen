"""Select the best finite-delay upper envelope without switching inside a block."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from fractions import Fraction as F
from .common import get


def run(times, inputs):
    S = 10**15

    def coeff(r):
        a, b = 10000, r

        def up(x, y):
            return (x + y - 1) // y

        return [up(S * a**152, (b - a) * b**151)] + [
            up(S * a ** (j + 1), b ** (j + 1)) for j in range(1, 151)
        ]

    tests = [
        (m, n, r)
        for m, n in [
            (729, 2),
            (729, 3),
            (2187, 2),
            (2187, 3),
            (6561, 2),
            (6561, 3),
            (19683, 2),
        ]
        for r in [
            12600,
            12610,
            12620,
            12625,
            12630,
            12635,
            12636,
            12637,
            12638,
            12639,
            12640,
            12641,
            12642,
            12643,
            12644,
            12645,
            12650,
            12658,
            12664,
            12700,
            12800,
            13000,
        ]
    ]
    data = "".join(" ".join(map(str, [m, n, *coeff(r)])) + "\n" for m, n, r in tests)
    rows = []
    with TemporaryDirectory() as d:
        exe = Path(d) / "kernel"
        check_output(
            ["g++", "-O3", "-std=c++20", Path(__file__).with_suffix(".cpp"), "-o", exe]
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
    old = [q for m, n, r, q in get("blocks") if q] + [
        q for q in get("delay")["rows"] if q
    ]

    def ranges(candidates):
        out = []
        for e in range(2001):
            _, r, n, m = min(
                (sum(t["peaks"]) * t["rate"] ** e, t["rate"], t["n"], t["m"])
                for t in candidates
            )
            if not out or out[-1][1:] != [m, n, r]:
                out.append([e, m, n, r])
        return out

    r = min(t["rate"] for t in rows + old)
    a = max(
        F(i, j)
        for j in range(1, 201)
        for i in range(1, j)
        if r ** (12 * i) < 3**j * 10000 ** (12 * i)
    )
    return dict(
        tests=tests,
        rows=rows,
        previous=ranges(old),
        best=ranges(old + rows),
        fraction=str(a),
    )
