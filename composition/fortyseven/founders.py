"""Prospective A27 single-action admission after paying for a lower bound."""

from ..fortyfive.founders import R, replay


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
    return [max(0, depth(m) - 1), max(0, depth(d) - 1) if d else 0]


def run(times, inputs):
    z = replay(times, inputs, R / "larch3-A27-B27.vrbzyRru/temporal", bound)
    rows = z["result"]["history"]["rows"]

    assert all(max(x[-1]) <= x[3] for q in rows for x in q[-1])
    mid = len(rows) // 2

    def score(data, h, r, k):
        items = [t[-1][0] for t in data]
        second = [x for x in items if x[-1][k] <= h]
        keep = [x for x in second if max(x[-1]) <= h]

        def gain(q):
            return sum(r * t[1] - t[3] - t[5] for t in q)

        return [
            gain(keep) - len(items) - len(second),
            gain(items),
            len(second),
            len(keep),
        ]

    results = []
    for r in (6, 10, 12):
        _, h, k = max(
            (score(rows[:mid], h, r, k)[0], h, k) for h in range(97) for k in (0, 1)
        )
        results.append(
            [r, h, k, score(rows[:mid], h, r, k), score(rows[mid:], h, r, k)]
        )
    return dict(rows=rows, prices=results, pins=z["pins"])
