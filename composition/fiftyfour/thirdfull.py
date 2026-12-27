"""Trace both signs of the third charge in the full 44,653-address graph."""

import json
from time import perf_counter

from ._rdic import Catalogue, Trial, paint


def run(times, inputs):
    p = json.loads((inputs / "thirdpatch.json").read_text())
    positive = next(
        g["examples"]["positive"] for g in p["groups"] if "positive" in g["examples"]
    )
    negative = next(
        g["examples"]["negative"] for g in p["groups"] if "negative" in g["examples"]
    )
    paint.cache_clear()
    src = Catalogue(times)
    v = Trial(src, ())
    lookup = {(a, b): j for j, (a, b, *_) in enumerate(v.trials)}
    assert len(lookup) == len(v.trials)
    checked = {}
    examples = []
    for h in (positive, negative):
        assert not h["mask"]
        ids = [lookup[(tuple(k), i), tuple(map(tuple, p))] for (k, i), p in h["names"]]
        translate = dict(zip(h["ids"], ids, strict=True))
        events = {}
        bills = 0
        data = []
        for j, (u, delta) in enumerate(h["table"]):
            s = tuple(translate[x] for x in u)
            if s not in checked:
                started = perf_counter()
                checked[s] = src.audit((), v, s)
                times[f"graph{len(checked)}"] = perf_counter() - started
            actual = checked[s]
            record = []
            z = v.evaluate(s, trace=record, require_same=True)
            assert actual == [44653 + z[0], z[1]]
            assert delta == [z[0] - v.extra, z[1] - v.bill]
            bills += (-1) ** (3 - len(u)) * actual[1]
            data.append([s, actual])
            for a, c, _ in record:
                if c:
                    events.setdefault(a, [0] * 8)[j] = c
        local = []
        for a, b in sorted(events.items()):
            mu = -b[0] + sum(b[1:4]) - sum(b[4:7]) + b[7]
            local.append([a, b, mu])
        assert sum(t for _, _, t in local) == bills
        examples.append({"ids": ids, "paths": data, "nodes": local, "third": bills})
    assert examples[0]["third"] > 0 > examples[1]["third"]
    return {"visits": len(checked), "examples": examples}
