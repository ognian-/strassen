"""Replay old minimum peaks. Close the lower-bound equality cases of each shear."""

from functools import cache
from itertools import permutations
from collections import Counter
from .compiler import blocks, make, p, live, verify
from .common import get, XXV


@cache
def stalls(rows):
    n = len(rows[0])
    have = {tuple(int(i == j) for i in range(n)) for j in range(n)}
    need = set(rows) - have
    while need:
        more = {
            p.orient(tuple(x + s * y for x, y in zip(a, b)))
            for a in have
            for b in have
            for s in (-1, 1)
            if s == 1 or a != b
        }
        found = more & need
        if not found:
            break
        have.update(found)
        need -= found
    return sorted(need)


def replay(t, seq):
    def rename(v):
        return address[abs(v)] * (1 if v > 0 else -1)

    address = {i: i for i in range(19)}
    ops = []
    for j in seq:
        op, x, y = t["ops"][j - 19]
        ops.append([op, rename(x), rename(y)])
        assert j not in address
        address[j] = 18 + len(ops)
    alt = dict(t, ops=ops, outputs=list(map(rename, t["outputs"])))
    assert len(ops) == len(t["ops"])
    verify(alt)
    return live(alt)


def run(times, inputs):
    panel = get("compiler", XXV)
    lib = list(blocks())
    hist = Counter()
    stalled = Counter()
    peak = Counter()
    examples = {}
    for (pos, a, b, _, seq), (k, _, _, _, fallback) in zip(
        get("order"), get("compiler")["records"], strict=True
    ):
        assert k == pos
        row = panel["records"][pos]
        base, slots = make(lib, row)
        assert replay(base, seq or fallback) == a == b
        peak[base["products"], base["adds"], a] += 1
        ids = list(p.indices(row[0]))
        rows = [tuple(w[i] for i in ids) for w in slots.values()]
        start = next(i for i, t in enumerate(base["ops"]) if t[0] == "*")
        for x, y in permutations(range(len(ids)), 2):
            for e in (-1, 1):
                forms = {w[:x] + (w[x] + e * w[y],) + w[x + 1 :] for w in rows}
                support = tuple(
                    sorted({p.orient(w) for w in forms if sum(map(abs, w)) > 1})
                )
                lower = start + len(rows) - len(ids) + len(support) + 1
                hist[
                    row[6],
                    row[7],
                    lower,
                    int(any(max(map(abs, w)) > 1 for w in support)),
                ] += 1
                if lower <= row[7]:
                    obstruction = stalls(support)
                    assert obstruction and lower == row[7]
                    stalled[len(obstruction)] += 1
                    examples.setdefault(
                        len(obstruction), [pos, x, y, e, support, obstruction]
                    )
    assert [[list(k), v] for k, v in sorted(hist.items())] == get("compiler", inputs)[
        "hist"
    ]
    return dict(control=sorted(peak.items()), stalled=stalled, examples=examples)
