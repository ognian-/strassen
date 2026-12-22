"""Remove barrier edges in two stages and verify the resulting schedules."""

from ..thirtytwo.peak import minimum, prev, earlier, c, alternatives, reverse
from ..thirtytwo.schedules import labels, verify
from ..geometry_pilot import schedules
from .common import get


def release(plan, cut):
    prod = labels(plan)
    seen = {prod[sorted(prod)[15]]}
    for i, (_, a, b) in enumerate(plan["ops"], 19):
        if {abs(a), abs(b)} & seen:
            seen.add(i)
    tail = set(range(cut + 1, len(plan["ops"]) + 19))
    return sorted(tail & seen)


def replay(plan, path):
    ren = {i: i for i in range(1, 19)}

    def wire(x):
        return ren[abs(x)] * (1 if x > 0 else -1)

    ops = []
    for j in path:
        op, a, b = plan["ops"][j - 19]
        ops.append([op, wire(a), wire(b)])
        ren[j] = len(ops) + 18
    obj = dict(plan, ops=ops, outputs=list(map(wire, plan["outputs"])))
    verify(obj)
    return obj, ren


def relaxed(plan, cut, dates=None):
    lift = release(plan, cut)
    full = minimum(plan, 0, dates)
    part = minimum(plan, cut, dates, lift)
    assert full[0] <= part[0]
    return lift, part, full


def run(times, inputs):
    panel = get("schedules")
    ref = get("peak")
    out = []
    for (tag, cut, plan), row in zip(schedules(), ref, strict=True):
        assert list(tag[:2]) == row[:2] and row[2] == 17
        result = relaxed(plan, cut)
        assert result[1][0] <= 17
        out.append([tag, cut, *result])
    _, k, pos, *_ = prev("schedules")["example"]
    j = next(r[4] for r in prev("schedules")["rows"] if r[:2] == [k, pos])
    rows, inv, b, *_ = earlier("boundary")["winners"][k]
    base, slots = c.make(list(c.blocks()), c.get("compiler", c.XXV)["records"][pos])
    choices = list(alternatives(tuple(map(tuple, rows)), tuple(map(tuple, inv)), b))
    faces = []
    for f, h, peak, *_ in get("deadlines"):
        (_, cut, *_), plan = reverse(base, slots, choices[j], f)
        prod = labels(plan)
        dates = {prod[sorted(prod)[i]]: panel["deadlines"][i] for i in h}
        lift, part, full = relaxed(plan, cut, dates)
        assert part[0] <= peak
        faces.append([f, h, peak, lift, part, full])
    assert len(out) == 144 and len(faces) == 118
    return dict(rows=out, faces=faces)
