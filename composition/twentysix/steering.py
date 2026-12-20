"""Learn within-menu cost differences from lifetimes and reuse."""

from collections import defaultdict
from math import sqrt
from ..twentyfour.steering import assess
from .common import get


def fit(groups):
    # Within-menu centering removes the host and mask fixed effects.
    data = []
    for group in groups:
        means = [sum(v) / len(group) for v in zip(*group)]
        data.extend([[u - v for u, v in zip(row, means)] for row in group])
    width = len(data[0]) - 1
    scale = [
        max(1, sqrt(sum(v * v for v in col) / len(data)))
        for col in list(zip(*data))[1:]
    ]
    eq = [[0.0] * (width + 1) for _ in range(width)]
    for row in data:
        x = [v / s for v, s in zip(row[1:], scale)]
        for i, u in enumerate(x):
            for j, v in enumerate(x + [-row[0]]):
                eq[i][j] += u * v
    for i in range(width):
        eq[i][i] += 1
    for i, r in enumerate(eq):
        d = r[i]
        for j in range(width + 1):
            r[j] /= d
        for k, t in enumerate(eq):
            if k != i:
                w = t[i]
                for j, v in enumerate(r):
                    t[j] -= w * v
    return [round(r[-1] / s * 10**8) for r, s in zip(eq, scale)]


def run(times, inputs):
    panel = get("compiler")
    extra = get("compiler", inputs)
    out = {}
    masks = sorted({r[0] for r in panel["records"]})
    for rate in (1, 32):
        groups = defaultdict(lambda: defaultdict(list))
        for (m, i, j, k, h, a, n, r, l, *v), t in zip(
            panel["records"], extra["features"], strict=True
        ):
            side = "fit" if m in masks[:4] else "late"
            z = [rate * n + r, h, a, -min(v), v[0] - min(v), *t]
            groups[side, "all"][m].append(z)
            groups[side, "fixed"][m, i, j].append(z)
        for (h, m, idx, axis, rows), obs in zip(
            panel["hosts"], extra["hosts"], strict=True
        ):
            side = axis + ("/new" if h >= 27 else "/old")
            for j, ((_, u, a, n, r, l, *v), t) in enumerate(
                zip(rows, obs, strict=True)
            ):
                z = [rate * n + r, u, a, -min(v), v[0] - min(v), *t]
                groups[side, "all"][h, m].append(z)
                groups[side, "fixed"][h, m, j % 3].append(z)
        for (side, kind), sub in groups.items():
            train = "fit" if side in ("late", "fit") else "row/old"
            w = fit(groups[train, kind].values())

            def learned(r):
                return [r[0], sum(a * b for a, b in zip(w, r[1:]))]

            report = {
                "weights": w,
                "learned": assess(
                    (key, list(map(learned, v))) for key, v in sub.items()
                ),
            }
            for label, idx in [
                ("live", [0, 1, 2, 3, 4]),
                ("capacity", [0, 3, 1, 2, 4]),
            ]:
                report[label] = assess(
                    (key, [[z[i] for i in idx] for z in v]) for key, v in sub.items()
                )
            out[f"{rate}/{side}/{kind}"] = report
    return out
