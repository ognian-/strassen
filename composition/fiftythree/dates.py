"""Fixed probes, differing continuations, and a late threshold."""

import json
from random import Random
from string import ascii_lowercase

from ..twentyeight.execution import population, x
from .permits import charge


def last(batches):
    a = 5
    soft = False
    for i, (u, v, *_) in enumerate(batches[:18]):
        if (i == 0 and v >= u) or 100 * v >= 135 * u:
            break
        if i >= 6 and 151 * v >= 191 * u:
            a = i
            soft = False
        elif i >= 6 and v >= u:
            soft = True
    return a + 1 if soft else 18


def common(inputs):
    data = json.loads((inputs / "batches.json").read_text())
    out = []
    for stride, *_, block in json.loads((inputs / "permits.json").read_text()):
        rows, held = block if block else (data["rows"], data["held"])
        res = []
        prev = 15
        for row, t in zip(rows, held, strict=True):
            z = t[-1]
            d = last(row["batches"])
            bill = z[d - 6] + 1 + int(prev != d)
            prev = d
            pilot = [charge(row, j)[1] for j in range(6, 19)]
            assert pilot[d - 6] == max(pilot)
            assert z[d - 6] == min(q for q, r in zip(z, pilot) if r == max(pilot))
            res.append([t[0], d, bill - min(z), t[4] - bill])
        out.append([stride, max(r[2] for r in res), sum(r[3] for r in res), res])
    return out


def run(times, inputs):
    # Complete the mixed phase by prescribed draws from its support.
    row = json.loads((inputs / "batches.json").read_text())["rows"][9]
    assert row["switches"] == [6, 23] and row["groups"] == ["late", "mixed", "late"]
    g, roots, _ = x.graph()
    rng = Random(row["seed"])
    taken = set()

    def packet(types):
        out = [0, 0]
        for kind in types:
            r = population(rng, kind, row["width"])
            assert r not in taken
            taken.add(r)
            env = dict(zip(ascii_lowercase, r))
            for j, order in enumerate([x.FROZEN, row["order"]]):
                valid, cost = x.replay(g, roots, env, order)
                assert valid == (not any(x.constraints(r)))
                out[j] += cost
        return out

    packet(["late"] * 16)
    families = []
    for i in range(24):
        mixed = 6 <= i < 23
        uv = packet(["late", "box", "box", "box"] if mixed else ["late"] * 4)
        assert uv == ([79, 104] if mixed else [220, 104])
        late = packet(["late"] * 64)
        box = packet(["box"] * 64) if mixed else late
        families.append([uv, late, box])
    results = []
    for opt in range(6, 19):
        # At 18 or later the probe schedule is exhausted.
        batches = [
            [*uv, *(b if opt <= i and opt < 18 else a), False]
            for i, (uv, a, b) in enumerate(families)
        ]
        v = [charge(dict(row, batches=batches), d)[0] for d in range(6, 19)]
        gap = [z - min(v) for z in v]
        assert gap[opt - 6] == 0 and sorted(gap)[1] > 3
        results.append(gap)
    return {
        "packets": families,
        "distinct": len(taken),
        "regret": results,
        "late": common(inputs),
    }
