"""Physical openings after a legal reassociation. Keep the output order."""

from .compiler import compute, c, check_output, TemporaryDirectory, Path
from copy import deepcopy


def run(times, inputs):
    _, _, base = next(iter(c.schedules()))
    plan = deepcopy(base)
    plan["ops"][41:43] = [["+", 40, 34], ["+", 60, 36]]
    with TemporaryDirectory() as d:
        path = Path(__file__).with_name("cut.cpp")
        exe = Path(d) / "held"
        check_output(["g++", "-march=native", "-std=c++20", "-O3", path, "-o", exe])
        records = compute(exe, plan)
    for _, _, _, steps in records:
        c.replay(plan, [i for i, m in steps])
    return dict(plan=plan, records=records)
