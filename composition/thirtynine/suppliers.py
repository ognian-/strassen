"""Reopen the retained supplier after each failed projected lift."""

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
                                menu.append([8 * (1 + t[0]) + a, y, z])
                    rows.append([name, i, s, t, [slot, u, w], menu])
                    tasks.append(
                        (name, record + s + [slot, u, w] + [len(menu)] + sum(menu, []))
                    )
    assert len(rows) == 2
    raw = batch("physical", tasks, times, 2, Path(__file__).parent)
    out = []
    for name, i, s, t, q, menu in rows:
        m, *data = raw[name].pop(0)
        trials = list(zip(menu, *[iter(data)] * 3, strict=True))
        assert m and all(a // 8 - 1 == t[0] for (a, y, z), *_ in trials)
        out.append([name, i, s, t, q, trials])
    return out
