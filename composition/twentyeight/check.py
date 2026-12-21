"""Reconstruct extension conflicts in physical directions without the plane index."""

from collections import Counter, defaultdict

from ..twentyseven.matrix import instances
from ..twentyseven.outer import valid
from .common import HERE, batch, get


def requests(inputs):
    specs = {(k, m): (vs, adj) for k, m, _, _, vs, adj in instances() if len(vs) != 7}
    jobs = defaultdict(set)
    totals = Counter()
    for k, m, choices, trials in get("outer", inputs):
        vs, adj = specs.pop((k, m))
        sides = [i for i, _ in vs]
        assert all(valid(sides, adj, s) for s in choices)
        for mask, i, x, ok, tested, fresh, *edges in trials:
            assert mask in choices
            augmented = adj + [0]
            for a, leg, side in zip(*[iter(edges)] * 3, strict=True):
                j, y = vs[a]
                assert i != j and mask >> a & 1
                augmented[a] |= 1 << len(vs)
                augmented[-1] |= 1 << a
                jobs[k].add((m, i, 0, x, j, y, leg, side))
                totals["conflicts"] += 1
            assert valid(sides + [i], augmented, mask | (1 << len(vs))) == ok
            totals["trials"] += 1
            totals["passed"] += ok
    assert not specs
    return {k: sorted(v) for k, v in jobs.items()}, totals


def run(times, inputs):
    jobs, totals = requests(inputs)
    chunks = [
        (k, [x for t in v[j : j + 48] for x in t])
        for k, v in jobs.items()
        for j in range(0, len(v), 48)
    ]
    replay = batch("verify", chunks, times, 10, HERE.parent / "twentysix")
    hist = Counter()
    for k, rows in jobs.items():
        for (m, i, _, x, j, y, leg, side), r in zip(rows, replay[k], strict=True):
            assert [m, i, j] == r[:3] and r[3] in (63, 127, 255)
            hist[r[3]] += 1
    return dict(
        counts=totals,
        sizes=hist,
        distinct=sum(hist.values()),
        directions=sum(k * n for k, n in hist.items()),
        hosts={k: len(v) for k, v in jobs.items()},
    )
