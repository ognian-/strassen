"""Price all occupied cuts and keep an executable order per optimum."""

from ..thirtynine.compiler import c
from tempfile import TemporaryDirectory
from pathlib import Path
from subprocess import check_output


def compute(exe, plan):
    text = [len(plan["ops"]), len(plan["outputs"])]
    for op, a, b in plan["ops"]:
        text.extend((abs(a), abs(b)))
    text.extend(map(abs, plan["outputs"]))
    log = iter(
        check_output([exe], input=" ".join(map(str, text)), text=True).splitlines()
    )
    rows = []
    for cap, extra in [(14, 0), (15, 0), (14, 1), (15, 1)]:
        C, early, best, n, start, floor, states = map(int, next(log).split())
        assert C == cap and early == extra
        steps = []
        for _ in plan["ops"]:
            i, a, b = map(int, next(log).split())
            steps.append((i, a | (b << 64)))
        rows.append([[n, floor, states], best, start, steps])
    return rows


def run(times, inputs):
    from .isotypes import canonical

    with TemporaryDirectory() as d:
        exe = Path(d) / "cut"
        check_output(
            [
                "g++",
                "-O3",
                "-std=c++20",
                "-march=native",
                Path(__file__).with_name("cut.cpp"),
                "-o",
                exe,
            ]
        )
        tag, _, base = next(iter(c.schedules()))
        sig, cols = canonical(base)
        result = compute(exe, base)
    out = []
    for tag, _, plan in c.schedules():
        sig2, col = canonical(plan)
        assert sig == sig2 and len(set(col.values())) == len(col)
        back = {v: i for i, v in col.items()}
        ren = {i: back[v] for i, v in cols.items()}
        assert {ren[abs(i)] for i in base["outputs"]} == set(map(abs, plan["outputs"]))
        for i, (_, a, b) in enumerate(base["ops"], 19):
            assert sorted([ren[abs(a)], ren[abs(b)]]) == sorted(
                map(abs, plan["ops"][ren[i] - 19][1:])
            )

        def move(m):
            return sum(1 << j for i, j in ren.items() if m >> i & 1)

        paths = []
        for n, b, s, path in result:
            order = [[ren[i], move(m)] for i, m in path]
            c.replay(plan, [i for i, m in order])
            paths.append([n, b, move(s), order])
        out.append([tag, paths])
    return out
