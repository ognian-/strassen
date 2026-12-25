"""Replay a large interaction by resolving the entire 44,653-address graph."""

import json
from time import perf_counter

from ._rdic import Catalogue, Trial, paint


def run(times, inputs):
    panel = json.loads((inputs / "pairpatch.json").read_text())
    e, entry, named, _ = min(panel[0][-1]["examples"])
    paint.cache_clear()
    src = Catalogue(times)
    v = Trial(src, ())
    ids = []
    for (k, i), p in named:
        ids.append(
            next(
                j
                for j, (a, x, *_) in enumerate(v.trials)
                if a == (tuple(k), i) and x == tuple(map(tuple, p))
            )
        )
    data = []
    for s in ((), ids[:1], ids[1:], ids):
        t = perf_counter()
        actual = src.audit((), v, s)
        times["full" + str(len(data))] = perf_counter() - t
        z = v.evaluate(s)
        assert [44653 + z[0], z[1]] == actual
        data.append(actual)
    base, x, y, p = [a[1] for a in data]
    assert p + base - x - y == e and entry[:3] == [p - base, x - base, y - base]
    return {"actual": data, "patches": ids, "interaction": e}
