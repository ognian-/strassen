"""Price all occupied cuts and keep an executable order per optimum."""

from ..thirtynine.compiler import model, c
from tempfile import TemporaryDirectory
from pathlib import Path
from subprocess import check_output
from concurrent.futures import ThreadPoolExecutor


def compute(exe, plan):
    text = [len(plan["ops"]), len(plan["outputs"])]
    for op, a, b in plan["ops"]:
        text.extend((abs(a), abs(b)))
    text.extend(map(abs, plan["outputs"]))
    log = iter(
        check_output([exe], input=" ".join(map(str, text)), text=True).splitlines()
    )
    rows = []
    for cap in (14, 15):
        C, early, best, n, start = map(int, next(log).split())
        assert C == cap and early == (cap == 15)
        steps = []
        for _ in plan["ops"]:
            i, a, b = map(int, next(log).split())
            steps.append((i, a | (b << 64)))
        rows.append([n, best, start, steps])
    return rows


def run(times, inputs):
    result = []
    saved = {}
    with TemporaryDirectory() as d, ThreadPoolExecutor(2) as pool:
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
        for tag, _, plan in c.schedules():
            ops, _, _, uses = model(plan, 0)
            k = (
                tuple(ops.values()),
                tuple(uses.values()),
                tuple(map(abs, plan["outputs"])),
            )
            if k not in saved:
                saved[k] = len(result), pool.submit(compute, exe, plan)
            i, f = saved[k]
            result.append([tag, i, f if i == len(result) else None])
        for (_, _, plan), r in zip(c.schedules(), result, strict=True):
            if r[2]:
                r[2] = r[2].result()
            for _, _, _, path in result[r[1]][2]:
                c.replay(plan, [i for i, m in path])
    return result
