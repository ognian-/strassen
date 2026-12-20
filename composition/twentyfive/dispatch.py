"""Threshold disclosure when an OR update arrives after the first answer."""

from collections import Counter
from .common import get
from ..twentyfour.dispatch import groups


def run(times, inputs):
    panel = get("dispatch")
    opts = panel["cells"]
    n = len(opts)
    sizes = Counter()
    records = []
    assert groups(opts) == panel["global_groups"]
    # Minimize total worst-case questions, then adaptive leaf count,
    # retaining the full Pareto input (all splits and all continuations).
    for x in range(512):
        edits = sorted({x} | {x | (1 << i) for i in range(9)})
        rows = [[r[t] for t in edits] for r in opts]
        fixed = groups(rows)
        choices = []
        for i in range(1, n):
            tails = []
            for a, b in [(0, i), (i, n)]:
                tails.append([len(groups([[r[t]] for r in opts[a:b]])) for t in edits])
            count = max(map(max, tails))
            choices.append(
                [1 + (count - 1).bit_length(), sum(map(max, tails)), i, *tails]
            )
        best = min(t[:2] for t in choices)
        obvious = len(fixed) == 1
        adaptive = 0 if obvious else best[0]
        static = (len(fixed) - 1).bit_length()
        assert adaptive <= static
        sizes[f"{static}/{adaptive}"] += 1
        records.append(
            dict(
                edits=edits,
                fixed=fixed,
                best=best,
                ties=[r[2] for r in choices if r[:2] == best],
                depth_ties=[r[2] for r in choices if r[0] == best[0]],
                profiles=[r[:2] for r in choices],
            )
        )
    # A universal first question, with the edited request then revealed.
    shared = []
    for i in range(1, n):
        v = [
            max(len(groups([[r[t]] for r in a])) for t in range(512))
            for a in (opts[:i], opts[i:])
        ]
        shared.append([1 + (max(v) - 1).bit_length(), i, *v])
    return dict(
        records=records,
        hist=sizes,
        shared=shared,
        baseline=panel["questions"],
        cuts=panel["cuts"],
    )
