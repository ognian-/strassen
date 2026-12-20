"""First-insertion disclosure under a hidden optional refill."""

import json
from functools import cache
from ..twentysix.fold import run as legacy, intersections, BITS
from .common import get, ARCHIVE, XXIV


def run(times, inputs):
    panel = get("fold")
    assert json.loads(json.dumps(legacy({}, ARCHIVE))) == panel
    opts = get("dispatch", XXIV)["cells"]
    # Under a hidden reset after two updates, three arbitrary updates
    # remain possible following the first. Distinct successors separate.
    assert panel["pairs"]["3"] == 103
    tables = []
    for b in BITS:
        groups = []
        for x in range(512):
            if x & b:
                continue
            t = [x | b, x]
            if all(intersections(t, opts)):
                groups.append(t)
            else:
                groups.extend([[v] for v in t])
        ids = {x: i for i, g in enumerate(groups) for x in g}
        answers = [intersections(g, opts) for g in groups]
        transitions = [[ids[g[0] | e] for e in BITS] for g in groups]
        for x in range(512):
            t = ids[x]
            assert transitions[t][BITS.index(b)] == ids[x | b]
            if x & b:
                assert all(transitions[t][j] == ids[x | e] for j, e in enumerate(BITS))
            assert all(y and not y & ~o[x] for y, o in zip(answers[t], opts))
        tables.append(
            dict(
                bit=b,
                size=len(groups),
                groups=groups,
                transitions=transitions,
                answers=answers,
            )
        )
    # No class containing two possible first insertions allows a merge.
    for a in range(512):
        for b in range(a):
            assert sum((a | e) == (b | e) for e in BITS) <= 1

    # If decoded after initialization, two different histories assigned
    # one state would have to survive every value, forcing equality.
    @cache
    def best(mask, n):
        if not n:
            return (0, 0, ()) if not mask else (9999, 9999, ())
        possible = []
        a = mask
        while a:
            if a & mask & -mask:
                w = tables[a.bit_length() - 1]["size"] if a.bit_count() == 1 else 512
                d, c, s = best(mask ^ a, n - 1)
                possible.append((max(w, d), w * a.bit_count() + c, (a, *s)))
            a = (a - 1) & mask
        return min(possible, default=(9999, 9999, ()))

    return dict(
        control=[len(t["groups"]) for t in panel["hidden"].values()],
        partitions=[
            [n, (n - 1).bit_length(), *best(511, n), 512] for n in range(1, 10)
        ],
        tables=tables,
    )
