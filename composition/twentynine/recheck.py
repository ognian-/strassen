"""Price every minimum and rerun the previous solver without the new cuts."""

import json

from ..campaign28 import ARCHIVE
from ..twentyeight import closure
from ..twentyeight import equality as e
from . import jones as j
from .common import old


def run(times, inputs):
    panel = json.loads((inputs / "jones.json").read_text())
    eq = e.run({}, ARCHIVE)
    assert json.loads(json.dumps(eq)) == old("equality")
    restart = closure.run({}, ARCHIVE)
    assert json.loads(json.dumps(restart)) == old("closure")
    letters, info, laws = j.tables()
    i = 3
    budget = 137
    v = old("representations")[i]
    with j.TemporaryDirectory() as d:
        blind = j.compiled(d, j.blind_source(budget + 1), "blind")
        odd = j.compiled(d, j.prefix(False, budget + 1), "odd")
        exe = e.build(d, "joint_orders", e.HERE)
        pre = j.scan(blind, i, laws[0], True)
        extra = j.scan(odd, i, laws[1])
        sets = [
            [r[2:] for r in v["post"] if r[0] == side and r[1] <= budget]
            for side in (1, 0)
        ]
        sets[1].extend(r[2:] for r in old("boundary")[i] if r[1] <= budget)
        sets.append(sorted({tuple(r[2:]) for r in v["pre"] + pre if r[1] <= budget}))
        sets.append([r[2:] for r in extra if r[0] == 1])
        data = "\n".join(" ".join(map(str, t)) for l in laws for t in l)
        text = j.check_output(
            [exe],
            text=True,
            input="\n".join(j.payload(budget, i, 12000000, data, sets)),
        )
        rows = [list(map(int, r.split())) for r in text.splitlines()]
        hits = [r[1:] for r in rows[1:-1] if r[0]]
        pending = [r[1:] for r in rows[1:-1] if not r[0]]
        assert hits == [w for w in panel["results"][3]["counts"] if sum(w) <= budget]
        winners = [e.replay(letters, info, w, i) for w in hits]
        assert all(t[1] for t, f in winners)
    return dict(
        control=len(eq["controls"]), work=rows[-1], unresolved=pending, winners=winners
    )
