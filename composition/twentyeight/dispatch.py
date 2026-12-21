"""An edit channel shared across all requests."""

import json
from functools import cache

from ..twentyfour.dispatch import groups
from ..twentysix.dispatch import run as replay
from .common import XXIV, XXVI, get


def partitions(allowed, n):
    @cache
    def best(s):
        if not s:
            return 0, 1, []
        a = s
        r = n + 1
        ways = 0
        while a:
            if a & s & -s and a in allowed:
                d, count, x = best(s ^ a)
                if d + 1 < r:
                    r, ways, example = d + 1, 0, [a] + x
                if d + 1 == r:
                    ways += count
            a = (a - 1) & s
        return r, ways, example

    return best((1 << n) - 1)


def run(times, inputs):
    panel = get("dispatch", XXVI)
    assert json.loads(json.dumps(replay(times, XXVI))) == panel
    cells = get("dispatch", XXIV)["cells"]
    n = len(cells)

    @cache
    def data(edits):
        g = groups([[v[t] for t in edits] for v in cells])

        def count(a, b):
            return len(groups([[v[t] for t in edits] for v in cells[a:b]]))

        d = (len(g) - 1).bit_length()
        ties = [i for i in range(1, n) if max(count(0, i), count(i, n)) * 2 <= 2**d]
        assert not d or ties
        return d, g, ties

    out = []
    for x, edits, d, _, _, _, static in panel["rows"]:
        if d == static:
            continue
        options = [x] + [x | 1 << j for j in range(9)]
        assert sorted(set(options)) == edits
        tab = []
        valid = set()
        for a in range(1, 1 << len(edits)):
            e = tuple(t for j, t in enumerate(edits) if a >> j & 1)
            score, g, ties = data(e)
            if score <= d:
                valid.add(a)
            tab.append([a, score, g, ties])
        out.append(
            dict(
                x=x,
                options=options,
                d=d,
                local=partitions(valid, len(edits)),
                table=tab,
            )
        )
    answers = []
    widths = [512] + [r["size"] for r in get("fold")["tables"]]
    for demand in (2, 1, 0):
        W = [r for r in out if not demand or demand == r["d"]]

        def check(a, r):
            e = tuple(sorted({t for j, t in enumerate(r["options"]) if a >> j & 1}))
            return data(e)[0] <= r["d"]

        allowed = {a for a in range(1, 1024) if all(check(a, r) for r in W)}
        size, count, sig = partitions(allowed, 10)
        assert [demand, len(allowed), size, count, sig] == next(
            x[:5] for x in get("dispatch")["common"] if x[0] == demand
        )

        @cache
        def choose(m, k):
            if not k:
                return (0, 0, ()) if not m else (9999, 9999, ())
            if m.bit_count() < k:
                return (9999, 9999, ())
            vals = []
            for a in allowed:
                if a & m != a or not a & m & -m:
                    continue
                h, w, t = choose(m ^ a, k - 1)
                # With empty edit at the start there is no coalescence.
                d = widths[a.bit_length() - 1] if a.bit_count() == 1 else 512
                vals.append((max(h, d), w + d * a.bit_count(), (a, *t)))
            return min(vals, default=(9999, 9999, ()))

        answers.append(
            [demand, size, count, [[k, *choose(1023, k)] for k in range(size, 11)]]
        )
    return dict(control=panel["counts"], costs=widths, results=answers)
