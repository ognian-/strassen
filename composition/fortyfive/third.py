"""Fresh control. Freeze the maximum of seeds 2 and 3 before this run."""

from pathlib import Path
from random import Random
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from composition.fortyfour.compiler import alternatives, c, order, pairs


def run(times, inputs):
    P = Path(__file__).parent
    controls = [14, 142, 194]
    text = []
    seeds = [1, 2, 3]
    for k in seeds:
        ids = list(range(1, 67))
        Random(k).shuffle(ids)
        text += ids
    base = next(iter(c.schedules()))[2]

    def key(t):
        return tuple(map(tuple, t["ops"]))

    d = list(pairs(base))
    seen = {key(t) for _, t in alternatives(base)} | {key(t) for _, _, t in d}
    cases = []
    for i in controls + [j for j in range(len(d)) if j not in controls]:
        a, b, p = d[i]
        for e, plan in alternatives(p):
            if key(plan) in seen:
                continue
            seen.add(key(plan))
            c.replay(plan, order(plan))
            text.extend([len(cases), len(plan["outputs"])])
            for _, x, y in plan["ops"]:
                text.extend((abs(x), abs(y)))
            text.extend(map(abs, plan["outputs"]))
            cases.append([i, a, b, e])
    with TemporaryDirectory() as d:
        exe = Path(d) / "ordered"
        check_call(
            [
                "g++",
                "-DTHIRD",
                "-std=c++20",
                "-O3",
                "-march=native",
                str(P / "pilots/ordered.cpp"),
                "-o",
                exe,
            ]
        )
        out = check_output([exe], input=" ".join(map(str, text)), text=True)
    records = {}
    for line in out.splitlines():
        j, n, m, *t = map(int, line.split())
        rows = [t[k : k + 4] for k in range(0, len(t), 4)]
        assert len(rows) in (0, 8)
        if rows:
            assert all(
                rows[0][i] <= z[i] <= rows[-1][i] for z in rows for i in [1, 2, 3]
            )
        records[j] = [n, m, rows]
    assert len(records) == len(cases)
    errors = [
        [j, k, rows[-1][k] - max(rows[i][k] for i in (3, 4))]
        for j, (_, _, rows) in records.items()
        if rows
        for k in (1, 2, 3)
        if rows[-1][k] > max(rows[i][k] for i in (3, 4))
    ]
    summary = dict(
        count=len(cases),
        feasible=sum(bool(r[2]) for r in records.values()),
        misses=errors,
        minimum=[
            min((v[-1][k], j) for j, (n, m, v) in records.items() if v)
            for k in (1, 2, 3)
        ],
    )
    summary["marked_misses"] = [
        [j, k, rows[-1][k] - max(rows[i][k] for i in (5, 6))]
        for j, (_, _, rows) in records.items()
        if rows
        for k in (1, 2, 3)
        if rows[-1][k] > max(rows[i][k] for i in (5, 6))
    ]
    from .common import get

    assert cases[:56] == get("fresh", inputs)["cases"]
    return dict(
        summary=summary, controls=controls, seeds=seeds, cases=cases, records=records
    )
