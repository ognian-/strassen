"""Date selection from the common paid prefix and independent account."""

import json

from ..fiftytwo.policies import account
from ..fortythree.policies import execution


def charge(row, d):
    total = 7 * row["training"] + 7 - (d == 18)
    active = True
    paid = 0
    for i, (u, v, x, y, _) in enumerate(row["batches"]):
        w = 2 * min(7, 24 - i)
        if i < 18 and active:
            paid += u + v
            total += w * (u + v)
            if i >= d:
                active = 151 * v < 191 * u
            elif i == 0:
                active = v < u
            else:
                active = 100 * v < 135 * u
                total += w * int(active and v >= u)
        total += w * (y if active else x)
    return total, paid


def prefix(batches):
    price = 0
    for i, (u, v, *_) in enumerate(batches[:18]):
        price += u + v
        if (i == 0 and v >= u) or 100 * v >= 135 * u:
            return 6, i, price
        if i >= 6 and 151 * v >= 191 * u:
            return 18, i, price
    return 6, 17, price


def play(data, kind):
    trace = []
    old = 15
    for row, t in zip(data["rows"], data["held"], strict=True):
        seed, u, _, _, b, *_, z = t
        date, i, preview = prefix(row["batches"])
        if kind == "header":
            d = 18 if u == 220 else 6
        elif kind == "probe":
            d = date
        elif kind == "advice":
            d = 6 + z.index(min(z))
        else:
            d = kind
        fee = int(old != d) + int(kind in ("advice", "probe"))
        old = d
        actual = z[d - 6] + fee
        audit = [charge(row, j) for j in range(6, 19)]
        assert [r[0] for r in audit] == z and min(r[1] for r in audit) == preview
        if date == 6:
            assert z[0] - min(z) <= 1
        trace.append([seed, d, fee, b - actual, actual - min(z), date, i, preview])
    return [
        kind,
        sum(t[3] for t in trace),
        max(t[4] for t in trace),
        sum(t[4] > 3 for t in trace),
        trace,
    ]


def run(times, inputs):
    result = []
    for stride, seed in [
        (23, 53000),
        (29, 56000),
        (31, 57000),
        (37, 58000),
        (41, 59000),
    ]:
        data = (
            json.loads((inputs / "batches.json").read_text())
            if stride == 23
            else execution(times.setdefault(seed, {}), seed, stride=stride)
        )
        scores = [play(data, x) for x in (6, 15, 18, "header", "probe", "advice")]
        legacy = account(data["held"], 1, 3, "bit")
        result.append(
            [
                stride,
                scores,
                legacy,
                [data[k] for k in ("rows", "held")] if stride != 23 else None,
            ]
        )
    return result
