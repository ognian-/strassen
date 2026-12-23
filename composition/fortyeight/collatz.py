"""Sandwich all intermediate least fixed points between two integer certificates."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from .common import old, past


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
            _i, *z = row
            assert len(z) == 2 * m
            t, v = z[:m], z[m:]
            assert all(y == max(S, x) for j, (x, y) in enumerate(zip(t, v)) if j % 3)
            table[r] = t

        start = old("collatz")["endpoints"][1]
        table[126498] = start
        rows = []
        for residue in (7, 5):
            if residue == 7:
                lo0 = 126449
                evaluate(lo0)
                assert all(x <= S for x in start[7::9])
                assert any(x > S for x in table[lo0][7::9])
                # Locate the last contact, once no member remains active.

            def fresh(r, *, residue=residue):
                if r not in table:
                    evaluate(r)
                if residue == 7:
                    return all(x <= S for x in table[r][7::9])
                return [
                    k
                    for k, x in enumerate(table[r])
                    if k % 9 == residue and start[k] > S >= x
                ]

            lo, hi = 126498, 126548
            if residue == 7:
                lo, hi = lo0, 126498
            while not fresh(hi):
                hi += 200
                assert hi < 130000
            while hi - lo > 1:
                mid = (lo + hi) // 2
                if fresh(mid):
                    hi = mid
                else:
                    lo = mid
            assert not fresh(lo) and fresh(hi)
            rows.append(
                [
                    residue,
                    lo,
                    hi,
                    [
                        k
                        for k in range(residue, m, 9)
                        if table[lo][k] > S >= table[hi][k]
                    ],
                    table[lo],
                    table[hi],
                ]
            )
        return {"checks": sorted(table), "rows": rows}
