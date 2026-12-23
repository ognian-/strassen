"""Exchange opposite pivots and check the projected supplier equations."""

from ..thirtytwo.common import earlier
from ..twentynine.matrix import batch
from pathlib import Path
from ..thirtyseven.common import get


def run(times, inputs):
    panel = earlier("supplier")
    rows = []
    tasks = []
    for name, i, m, s, t, tags in get("residual"):
        for slot in range(7):
            if slot in (s[0], t[0]):
                continue
            for b, u, v in tags:
                if b != s[1] or v & ~(1 << slot):
                    continue
                for c, w, r in tags:
                    if c != s[3] or r & ~(1 << slot):
                        continue
                    record = panel["records"][i][1]
                    menu = []
                    rejected = 0
                    for a in range(7):
                        if a in (s[0], slot, t[0]):
                            continue
                        for mask in [
                            *[
                                (1 << j) | (512 << k)
                                for j in range(9)
                                for k in range(9)
                            ],
                        ]:
                            y = t[1] ^ (mask & 511)
                            z = t[2] ^ (mask >> 9)
                            if y and z:
                                for left in [s[0]] + [i for i in range(7) if i != s[0]]:
                                    for right in [slot] + [
                                        i for i in range(7) if i != slot
                                    ]:
                                        f = (1 << s[0]) | (1 << left)
                                        g = (1 << slot) | (1 << right)
                                        h = (1 << t[0]) | (1 << a)
                                        if f == g or g == h or h == f or f ^ g == h:
                                            rejected += 1
                                            continue
                                        if (
                                            f.bit_count() + g.bit_count() != 4
                                            or left == right
                                        ):
                                            continue
                                        for d in range(9):
                                            bit = 1 << d
                                            if bit not in (u, s[2]):
                                                for bit2 in [1 << j for j in range(9)]:
                                                    if bit2 != bit and bit2 != u:
                                                        menu.append(
                                                            [f, g, h, y, z, bit, bit2]
                                                        )
                    rows.append([name, i, s, t, [slot, u, w], rejected, menu])
                    tasks.append(
                        (
                            name,
                            record
                            + s
                            + [slot, u, w]
                            + [len(menu)]
                            + [x for r in menu for x in r],
                        )
                    )
    assert len(rows) == 2
    raw = batch("physical", tasks, times, 2, Path(__file__).parent)
    out = []
    for name, i, s, t, q, rejected, menu in rows:
        m, *data = raw[name].pop(0)
        trials = list(zip(menu, *[iter(data)] * 3, strict=True))
        from collections import Counter

        assert m
        out.append(
            [
                name,
                i,
                s,
                t,
                q,
                rejected,
                len(trials),
                sorted(Counter((a, b) for _, a, b, hit in trials).items()),
                [v for v in trials if v[1] == -1],
                trials[:1],
                sum(v[-1] for v in trials),
            ]
        )
    return out
