"""Impose all 16 triple challenges at their frozen dates on both reversals."""

import json
from itertools import combinations

from .peak import alternatives, c, earlier, minimum, prev, reverse
from .schedules import labels


def run(times, inputs):
    panel = prev("schedules")
    ex = panel["example"]
    frozen = json.loads((inputs / "schedules.json").read_text())
    _, k, pos, *_ = ex
    _, _, _, _, j, _, _ = next(r for r in panel["rows"] if r[:2] == [k, pos])
    rows, inv, b, *_ = earlier("boundary")["winners"][k]
    base, slots = c.make(list(c.blocks()), c.get("compiler", c.XXV)["records"][pos])
    choices = list(alternatives(tuple(map(tuple, rows)), tuple(map(tuple, inv)), b))
    result = []
    tasks = {
        (f, g)
        for f, h, *_ in frozen["examples"]
        for d in (1, 2, 3)
        for g in combinations(h, d)
    }
    for f, h in sorted(tasks):
        (wire, cut, *_), plan = reverse(base, slots, choices[j], f)
        prod = labels(plan)
        target = {prod[sorted(prod)[i]]: frozen["deadlines"][i] for i in h}
        cert = minimum(plan, cut, target)
        assert cert[0] and cert[0] <= 19
        result.append([f, h, *cert])
    return result
