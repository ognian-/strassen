"""Five to seven changed basis directions. Couple named supplier choices."""

from collections import Counter
from pathlib import Path

from ..twentynine.matrix import batch, forced
from .common import earlier, old


def run(times, inputs):
    panel = old("matrix")
    table = {(k, m): (s, u, v) for k, (m, s, u, n, *v) in forced()}
    jobs = []
    for k, m, _, records in panel["scan"]:
        assert not records
        s, u, v = table[k, m]
        for depth in (5, 6, 7):
            jobs.append((k, [m, s, u, *v, depth]))
    raw = batch("five", jobs, times, 4, Path(__file__).parent)
    scan = []
    for k, rows in raw.items():
        for i, (m, *v) in enumerate(rows):
            depth = 5 + i % 3
            assert len(v) == 21 + (depth + 1) * v[19]
            scan.append(
                [
                    k,
                    m,
                    depth,
                    v[:21],
                    [v[j : j + depth + 1] for j in range(21, len(v), depth + 1)],
                ]
            )
    allcases = []
    for k, rows in earlier("supplier")["results"].items():
        for m, *r in rows:
            tags = list(zip(*[iter(r)] * 3, strict=True))
            # Each selected label forces a particular basis product or is unbound.
            # Two distinct labels on the same leg cannot occupy that same slot.
            counts = Counter()
            slots = {}
            for leg, x, mask in tags:
                if mask.bit_count() == 1:
                    slots.setdefault((leg, mask), []).append(x)
                for other, y, v in tags:
                    if (leg, x) >= (other, y):
                        continue
                    kind = (
                        "multiple"
                        if max(v.bit_count(), mask.bit_count()) > 1
                        else ("incompatible" if leg == other else "shared")
                        if v & mask
                        else "free"
                    )
                    counts[kind] += 1
            allcases.append(
                [
                    k,
                    m,
                    dict(counts),
                    sorted((a, b, c) for (a, b), c in slots.items() if len(c) > 1),
                ]
            )
    assert (
        len(allcases) == 581
        and sum(q.get("shared", 0) for k, m, q, s in allcases) == 374
    )
    return dict(scan=scan, slots=allcases)
