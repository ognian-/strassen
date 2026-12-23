"""Pay the two extra additions per local reversible conversion inside the actual DAG."""

from copy import deepcopy

from .common import get
from .compiler import (
    Path,
    TemporaryDirectory,
    alternatives,
    audit,
    c,
    check_call,
    check_shear,
)


def explicit(base, a, b):
    plan = deepcopy(base)
    before = base
    for e, (i, (x, y)) in zip([a, b], check_shear(base, a, b)):
        after = next(t for k, t in alternatives(before) if k == e)
        # Keep the old intermediate, then execute two unit shears on it.
        old = len(plan["ops"]) + 19
        plan["ops"].extend([plan["ops"][i - 19], ["+", old, x]])
        plan["ops"][i - 19] = ["+", old + 1, y]
        plan["ops"][e[1] - 19] = after["ops"][e[1] - 19]
        before = after
    return plan


def run(times, inputs):
    panel = get("compiler", inputs)
    select = sorted(
        {min(range(len(panel)), key=lambda i: panel[i][3][j][1][-1][2]) for j in (0, 1)}
    )
    base = next(iter(c.schedules()))[2]
    records = []
    with TemporaryDirectory() as d:
        exe = Path(d) / "cut"
        check_call(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                Path(__file__).parents[1] / "fortythree/cut.cpp",
                "-o",
                exe,
            ]
        )
        for i in select:
            a, b, _, controls = panel[i]
            assert not set(a[:2]) & set(b[:2])
            t = explicit(base, a, b)

            def probes(trial):
                bills = []
                for cap in (14, 15):
                    log = []
                    for n in range(17 - cap, 53):
                        q = trial(cap, n, 0)
                        log.append(q)
                        if q[2] >= 999 or q[-1]:
                            break
                    bills.append(log)
                return bills

            records.append([i, a, b, audit(t, exe, probes)])
    return records
