"""Recompute obligations on each residual, then price the extra physical slot."""

from collections import defaultdict, Counter
from pathlib import Path
from ..twentynine.matrix import batch
from ..thirtytwo.common import earlier
from .common import get


def run(times, inputs, wide=False, right=False, *, moved=False):
    panel = earlier("supplier")
    old = {
        tuple([i, *s]): set((a, u, w) for a, u, w, *_ in q)
        for k, i, m, s, q in get("coupled") + get("third")
    }
    work = defaultdict(list)
    refs = defaultdict(list)
    for k, i, m, s, t, tags in get("residual", inputs):
        if wide:
            assert sum(a == s[1] for a, u, v in tags) == 511
        left, h, _, j, _ = s
        if right:
            from ..thirtyfour.common import get as control

            base = next(q[-1] for q in control("residual") if q[1] == i and q[3] == s)
            keep = {u for b, u, v in base if b == h}
            tags = [q for q in tags if q[0] == j or q[1] in keep]
        choices = []
        for a in range(7):
            if a in [left, *t[:1]]:
                continue
            for b, u, v in tags:
                if b != h or v & ~(1 << a):
                    continue
                for c, w, r in tags:
                    if c != j or r & ~(1 << a):
                        continue
                    choices.append([a, u, w])
        name = "third" if t else "coupled"
        work[name].append(
            (k, panel["records"][i][1] + s + t + [len(choices)] + sum(choices, []))
        )
        refs[name, k].append((i, m, s + t, choices))
    rows = []
    for name, jobs in work.items():
        data = batch(
            name,
            jobs,
            times.setdefault(name, {}),
            2,
            Path(__file__).parents[1] / "thirtytwo",
        )
        for k, raw in data.items():
            for (i, m, s, opts), (u, *r) in zip(refs[name, k], raw, strict=True):
                assert m == u and len(r) == 2 * len(opts)
                control = old.get((i, *s), set()) if moved else old[i, *s]
                hist = Counter()
                passed = []
                for q, v, b in zip(opts, r[::2], r[1::2]):
                    hist[tuple(q) in control, v, b] += 1
                    if v < 0:
                        passed.append(q)
                rows.append([i, m, s, len(control), sorted(hist.items()), passed])
    return rows
