"""Propagate all path obstructions in a simultaneous two-leg section."""

import json
from collections import Counter
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..twentyseven.search import build, graphs, paths, repairs
from .common import HERE, XXVI, get


def run(times, inputs):
    panel = get("search")
    old = get("retained", XXVI)
    assert json.loads(json.dumps(repairs())) == get("search", XXVI)["repairs"]
    data = []
    opts = []
    for (k, m, v, e), r, s in zip(
        graphs(XXVI), old["records"], panel["records"], strict=True
    ):
        if len(v) != 24:
            continue
        assert [x for x, y in v] == [i // 8 for i in range(24)]
        b = paths(v, e)
        assert [k, m] == s[:2] == r[:2] and all(x in b for x in s[7])
        data.extend([len(b), *b])
        opts.append((r, s))
    with TemporaryDirectory() as d:
        lines = check_output(
            [build(d, "search", HERE)], input=" ".join(map(str, data)), text=True
        ).splitlines()
    out = []
    tally = Counter()
    for (r, s), line in zip(opts, lines, strict=True):
        a = list(map(int, line.split()))
        assert a[6:10] == r[3:5] + r[6:8]
        assert a[0] >= a[6] and 24 - a[6] >= len(s[7])
        tally[len(s[7]), 24 - a[0], 24 - a[6]] += 1
        out.append([*s[:2], len(s[7]), a[:6], a[6:]])
    return dict(
        records=out, hist=sorted(tally.items()), restoration=panel["restoration"]
    )
