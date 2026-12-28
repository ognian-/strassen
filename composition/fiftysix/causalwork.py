"""Fresh natural streams and controlled, verified services on either side of 601."""

from collections import Counter
from random import Random
from string import ascii_lowercase

from ..fiftyfive.windowplay import panel, probe
from ..fiftyfour.latepilot import levels
from ..fiftythree.dates import last
from ..fortyseven.common import past
from ..fortythree.policies import execution
from ..twentynine.calendar import e

FIRST = ("late", "shift", "box")


def source():
    table = e.get("calibration", e.x.ARCHIVE)
    g, roots, _ = e.x.graph()
    rng = Random(170101)
    seen = set()
    plan = e.x.train(
        g, roots, [e.population(rng, "late", 256) for _ in range(16)], table
    )
    final = 16 * (2 * len(g.nodes) + len(roots))

    def batch(names):
        x = y = 0
        for name in names:
            row = e.population(rng, name, 256)
            assert row not in seen
            seen.add(row)
            D = dict(zip(ascii_lowercase, row, strict=True))
            truth = not any(e.x.constraints(row))
            vals = [e.x.replay(g, roots, D, p) for p in (e.x.FROZEN, plan)]
            assert vals[0][0] == vals[1][0] == truth
            x += vals[0][1]
            y += vals[1][1]
        return [x, y]

    def normal(name):
        return [*batch([name] * 4), *batch([name] * 64), False]

    prefix = [normal("late") for i in range(10)] + [normal("shift")]
    follow = {k: [normal(k) for _ in range(12)] for k in FIRST}
    options = []
    for n in (4, 64):
        pairs = (
            {(x, y) for x in range(n + 1) for y in range(n - x + 1)}
            if n == 4
            else {(0, z) for z in range(n + 1)} | {(z, 0) for z in range(n + 1)}
        )
        if n == 64:
            # Add every closest mixed service on either side of the price boundary.
            by_loss = [
                (18 * n - 47 * x - 25 * y, x, y)
                for x in range(n + 1)
                for y in range(n - x + 1)
            ]
            for v in (
                max(t[0] for t in by_loss if t[0] < 601),
                min(t[0] for t in by_loss if t[0] >= 601),
            ):
                pairs.update((x, y) for c, x, y in by_loss if c == v)
        choices = []
        for x, y in sorted(pairs, key=lambda p: (p != (1, 1), p)):
            jobs = ["late"] * x + ["shift"] * y + ["box"] * (n - x - y)
            rng.shuffle(jobs)
            values = batch(jobs)
            assert values == [8 * n + 47 * x + 25 * y, 26 * n]
            choices.append([x, y, *values])
        options.append(choices)
    return final, prefix, follow, options, len(seen)


def controlled():
    paid, prefix, follow, (pilots, service), seen = source()
    labels = []
    # Continue with twelve new ordinary, shifted or late batches,
    # including a change back to late exactly after positions 11 and 16.
    branches = [
        ("late", follow["late"]),
        ("shift", follow["shift"]),
        ("box", follow["box"]),
        ("mixed", follow["box"][:5] + follow["late"][5:]),
    ]
    for i, (*_, u, v) in enumerate(pilots):
        tally = Counter()
        witnesses = {}
        for j, (*_, a, b) in enumerate(service):
            for name, end in branches:
                # The last Boolean is unused by both prior switch rules.
                row = {
                    "training": paid,
                    "batches": [*prefix, [u, v, a, b, False], *end],
                }
                read, stop, d, unused, k, c, margin = probe(row)
                assert not read or (k == 11 and margin == b - a)
                if read:
                    ticks = levels(row)
                    delayed = 18
                    assert ticks[delayed - 6][1] >= c
                    delayed = last(row["batches"])
                    assert d == (11 if stop else delayed)
                    change = (
                        ticks[d - 6][0]
                        + int(d != 15)
                        - ticks[delayed - 6][0]
                        - int(delayed != 15)
                    )
                    tally[name, margin >= 601, change > 0] += 1
                    if 596 <= margin <= 602 or j == 0:
                        witnesses[name, j] = [
                            d,
                            delayed,
                            margin,
                            change,
                            change + 1,
                            change + unused,
                        ]
                else:
                    tally["none", False, False] += 1
        labels.append(
            [
                i,
                [[*k, t] for k, t in sorted(tally.items())],
                [[*k, *t] for k, t in sorted(witnesses.items())],
            ]
        )
    return {
        "training": paid,
        "prefix": prefix,
        "follow": follow,
        "pilots": pilots,
        "services": service,
        "seen": seen,
        "answers": labels,
    }


def run(times, inputs):
    result = []
    hist = past(55, "windowplay")
    old = next(
        r for _, trial in hist["old"] for r in trial["decisions"] if r[0] == 66376
    )
    assert old[1:5] == [11, 60, 1, 0]
    for j, h in enumerate((89, 97, 101, 103, 107)):
        data = execution({}, 100000 + 3000 * j, stride=h)
        result.append([h, panel(data["rows"], data["held"])])
    return {
        "strides": result,
        "old": old,
        "collisions": hist["collisions"],
        "controlled": controlled(),
    }
