"""Paired changes at the earlier error switch and measured read tariffs."""

from fractions import Fraction as F
from collections import Counter
from .common import get


def run(times, inputs):
    panel = get("witness", inputs)
    w0 = min(
        F(start)
        for p, s, _, front, keep in panel
        for cap, start, *_ in keep
        if F(start) > 0
    )
    changes = []
    for w in (F(0), F(1, 66), F(1, 65), F(1, 64), w0, F(1)):
        pts = []
        for p, s, v, _, T in panel:
            rows = [
                (k, 2 * a + w * b, a, b)
                for k, start, h, left, right, a, b, plan in T
                if (F(start) < w or (F(start) == w and left))
                and (F(h) > w or (F(h) == w and right))
            ]
            assert rows
            pts.append(set((k, a, b) for k, y, a, b in rows))
        if not w:
            initial = pts
        changes.append(
            [
                str(w),
                sum(len(t) for t in pts),
                sum(not u == v for u, v in zip(pts, initial)),
            ]
        )
    reads = []
    for name, (_, base, shared) in get("meta", inputs).items():
        a, b = base[0], shared[0]
        saved = a["validation_coordinates"] - b["validation_coordinates"]
        fee = b["index_reads"]
        assert a["hits"] == b["hits"] and a["chart_edges"] == b["chart_edges"]
        reads.append([name, saved, fee, str(F(saved, fee)), a["hits"]])
    gate, off, on = get("steering", inputs)["test"]
    prices = []
    for a, b in [(on, off), (gate, off), (gate, on)]:
        prices.append([b[0] - a[0], a[2] - b[2]])
    rates = []
    for root in [0, 1]:
        for shift in [-2, 2]:
            keys = []
            for (r, o, s), rows in get("angles", inputs):
                if r != root or shift != s:
                    continue
                R = {}
                for (pos, i, a, b, p, z, *h), m in rows:
                    T = R.setdefault((pos, i, tuple(a), tuple(b)), Counter())
                    T[4] += m
                    for j in range(4):
                        T[j] += m * (h[j] == 3 + j // 2)
                keys.append(R)
            U = set.intersection(*map(set, keys))
            assert len(keys) == 3
            rates.append(
                [
                    root,
                    shift,
                    len(U),
                    [
                        sum(len({F(V[u][j], V[u][4]) for V in keys}) > 1 for u in U)
                        for j in range(4)
                    ],
                    [sum(V[u][j] for V in keys for u in U) for j in range(5)],
                ]
            )
    return dict(changes=changes, reads=reads, prices=prices, angles=rates)
