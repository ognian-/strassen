"""Preset purchase thresholds and one flagged erasure plus one bad response."""

from ..thirtytwo.optics import instruments, phase, p, previous
from .common import get
from collections import Counter


def run(times, inputs):
    panel = get("optics")
    clocks, *_ = p.source()
    boundaries = []
    for (fee, masks, overlap, regimes), z in zip(
        previous("optics")["phase"], phase()[1::2], strict=True
    ):
        baselines = [q[1] for q in regimes]
        rows = [
            [tuple(a - b for a, b in zip(u, v)) for u in g[-1]]
            for g, v in zip(regimes, baselines)
        ]
        opts = [{j for j, t in enumerate(q) if not any(t)} for q in rows]
        assert opts[0] & opts[1] and opts[2]
        gap = p.old.maximum([tuple(z[3])], clocks)["interval"]
        # Commit a preset before the bit. One branch keeps it. The
        # other branch pays a change or keeps the old regret.
        boundaries.append(
            [fee, masks, z[3], gap, clocks["scale"], [sorted(g) for g in opts]]
        )
    qs, prices = instruments()
    a, b = sorted(panel["optical"]["pair"], key=lambda j: -prices[j][0])
    decoder = {v: i for i, v in enumerate(zip(qs[a], qs[b]))}
    trials = Counter()
    for i in range(len(decoder)):
        for lost in range(-1, 6):
            for bad in range(-1, 6):
                if lost == bad >= 0:
                    continue
                paid = k = 0
                done = False
                out = []
                for x in (a, b):
                    replies = []
                    while len(replies) < (1 if done else 2) or (
                        len(replies) == 2 and len(set(replies)) == 2
                    ):
                        if k != lost:
                            replies.append(qs[x][i] + (k == bad))
                        k += 1
                        paid += prices[x][0]
                    if len(replies) == 3:
                        done = True
                    out.append(Counter(replies).most_common(1)[0][0])
                assert decoder[tuple(out)] == i
                trials[paid] += 1
    return dict(
        boundaries=boundaries,
        erasure=sorted(trials.items()),
        prices=[prices[a], prices[b]],
    )
