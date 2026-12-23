"""Prospective A27 single-action admission after paying for a lower bound."""

from ..fortyfive.founders import R, replay
from .common import get


def bound(t, a):
    def depth(mask):
        p = t
        d = 0
        while p and p.mask != mask:
            if not p.left:
                return 0
            p = p.left if p.left.mask & mask else p.right
            d += 1
        return d

    m, d, x = a
    return max(0, depth(m) - 1, depth(d) - 1 if d else 0)


def run(times, inputs):
    z = replay(times, inputs, R / "larch3-A27-B27.vrbzyRru/temporal", bound)
    rows = z["result"]["history"]["rows"]

    def score(data, h, r):
        picked = [a[-1][0] for a in data if a[-1][0][3] <= h]
        return [sum(r * t[1] - t[3] - t[5] for t in picked) - len(data), len(picked)]

    results = []
    for r in (6, 10, 12):
        train = get("founders")["rows"]
        gain, h = max((score(train, h, r), h) for h in range(97))
        results.append([r, h, gain, score(rows, h, r), score(rows, 96, r)])
    for r, h, train, paid, full in results:
        # Count two depth reads even for rejected proposals.
        items = [q[-1][0] for q in rows if q[-1][0][-1] <= h]
        full.append(
            [sum(r * t[1] - t[3] - t[5] for t in items) - 2 * len(rows), len(items)]
        )
    return dict(rows=rows, prices=results, pins=z["pins"])
