"""Fixed menu rotation and a costed preceding-batch decision."""

from ..fortyfive.policies import execution, reverse, windows
from .common import get


def run(times, inputs):
    old = get("policies")
    dates = execution(times, 46000)
    train = old["dated"]

    def price(rows, h):
        prev = 15
        total = 0
        for seed, stat, date, v, b, *_ in rows:
            pick = date if stat <= h and date == 6 else 15
            total += (v if pick == 6 else b) + 1 + (pick != prev)
            prev = pick
        return total

    _, h = min((price(train, h), h) for h in [-1] + [t[1] for t in train])
    held = dates["held"]
    ledger = []
    for r in windows.run(times, inputs, range(3312, 3440, 32)):
        d, k, q, *_ = next(
            t for t in old["ledger"] if t[:2] == [r["degree"], r["start"]]
        )
        u, v = [reverse(r, t, rotate=32) for t in [q, (q[0], q[0], q[2])]]
        ledger.append(
            [d, k, u["change"], u["area"] - v["area"], u["worst"] - v["worst"]]
        )
    return dict(
        threshold=h,
        rows=[r[:5] for r in held],
        bill=price(held, h),
        fixed=sum(r[4] for r in held),
        ledger=ledger,
    )
