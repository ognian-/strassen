"""From the strassen root: PYTHONPATH=. python -B /path/to/replay.py"""

import json
from pathlib import Path
from subprocess import check_call
from tempfile import TemporaryDirectory

from _records import R

from composition.fortyfour.compiler import alternatives, audit, c
from composition.fortythree.transports import peak
from composition.thirtyfour.compiler import model

d = json.loads((R / "fresh.json").read_text())
case = 7
plan = next(iter(c.schedules()))[2]
for edit in d["cases"][case][1:]:
    plan = next(t for e, t in alternatives(plan) if edit == e)
assert peak(plan)[-1] == 0


def check(trial):
    rows = []
    for cap, target in zip((14, 15), (54, 26)):
        log = []
        for n in range(17 - cap, 49):
            q = trial(cap, n, 0)
            assert q[2] == target
            log.append(q)
            if q[-1]:
                break
        assert q[-1]
        support, out, steps = q[-1]
        ops, left, _, users = model(plan, 0)
        c.replay(plan, [i for i, m in steps])

        def active():
            return sum(b for b, h in users.items() if not b & left and h & (left | 1))

        assert not out & ~active() and (active() & ~out).bit_count() <= cap
        union = out
        opened = paid = out.bit_count()
        for i, m in steps:
            assert left >> i & 1 and not left & ops[i]
            out &= ~ops[i]
            assert (active() & ~out).bit_count() <= cap
            left ^= 1 << i
            assert active().bit_count() <= 17
            assert not m & ~active() and (active() & ~m).bit_count() <= cap
            opened += (m & ~out).bit_count()
            paid += m.bit_count()
            union |= m
            out = m
        assert (left, union, opened, paid) == (0, support, n, target)
        rows.append(dict(cap=cap, bill=paid, openings=n, trials=log))
    return rows


with TemporaryDirectory() as folder:
    exe = Path(folder) / "cut"
    check_call(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-march=native",
            "composition/fortythree/cut.cpp",
            "-o",
            exe,
        ]
    )
    print(
        json.dumps(
            dict(
                program={k: v for k, v in plan.items() if k not in ("lower", "peak")},
                edits=d["cases"][case][1:],
                records=audit(plan, exe, check),
            ),
            indent=1,
        )
    )
