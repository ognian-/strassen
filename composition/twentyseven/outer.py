"""Independently replay new exclusions. Check every retained component."""

from .matrix import instances
from .common import get, batch
from collections import defaultdict, Counter


def valid(side, adj, mask):
    while mask:
        start = mask & -mask
        seen = 0
        while start:
            bit = start & -start
            start ^= bit
            mask ^= bit
            i = bit.bit_length() - 1
            g = 1 << side[i]
            if seen & g:
                return False
            seen |= g
            start |= mask & adj[i]
    return True


def run(times, inputs):
    panel = get("matrix", inputs)
    index = {(k, m): rows for k, m, rows in panel}
    work = defaultdict(list)
    counts = Counter()
    for k, m, base, trials, vs, adj in instances():
        side, u = base[1:3]
        for mask, i, x, legal, c, *tail in index[k, m]:
            a = [0, *adj]
            failures = list(zip(*[iter(tail)] * 5))
            for idx, leg, h, j, w in failures:
                if idx < 0:
                    assert side == i
                    t = [m, i, u, x, -1, 0, leg, h]
                else:
                    d, y = vs[idx]
                    t = [m, i, u, x, d, y, leg, h]
                    if h == 10:
                        t.extend([j, w])
                    a[idx + 1] |= 1 << len(vs)
                    a[0] |= 1 << idx
                work[k].append(t)
            if side < 0:
                assert (
                    valid([q for q, y in vs] + [i], a[1:] + a[:1], mask | 1 << len(vs))
                    == legal
                )
            else:
                assert legal == int(not tail)
            counts[len(vs), bool(legal)] += 1
    chunks = [
        (k, sum(v[i : i + 48], []))
        for k, v in work.items()
        for i in range(0, len(v), 48)
    ]
    proof = batch("verify_new", chunks, times, 3)
    for k, rows in proof.items():
        assert [r[:3] for r in rows] == [[t[0], t[1], t[4]] for t in work[k]]
    return dict(
        counts=sorted(counts.items()),
        replays={
            k: [len(v), sum(x[-1] for x in v if x[1] != x[2])] for k, v in proof.items()
        },
    )
