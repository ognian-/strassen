"""Fresh window rule, rebilled on every paid pilot and all service horizons."""

from ..fiftyfour.latepilot import levels, score
from ..fiftythree.dates import last
from ..fiftythree.permits import prefix
from ..fortyseven.common import get, past

REQUIRES = ("windowsamples",)


def probe(row, lo=11, hi=16):
    B = row["batches"]
    date, i, pay = prefix(B)
    read = date == 18 and lo <= i <= hi
    x, y = B[i][2:4]
    stop = read and y - x >= 601
    d = i if stop else last(B)
    assert not read or stop or d > i
    extra = (y if stop else x) if read else 0
    return [int(read), int(stop), d, extra, i, pay, y - x]


def panel(rows, held):
    old = score(rows, held)
    control = [
        [name, gain, loss, len(bad), sum(x[2] for x in v), sum(x[3] for x in v)]
        for name, gain, loss, bad, v in old["scores"]
    ]
    records = []
    prev = 15
    for row, h in zip(rows, held, strict=True):
        read, stop, d, extra, i, pay, margin = probe(row)
        V = levels(row)
        assert [x[0] for x in V] == h[-1] and pay <= V[d - 6][1]
        if stop:
            assert V[d - 6][1] == pay and V[d - 6][3] == i
        else:
            assert V[d - 6][1] == max(x[1] for x in V)
        switch = int(d != prev)
        b = V[d - 6][0] + 1 + switch
        prev = d
        records.append(
            [h[0], i, margin, read, stop, d, switch, extra, b - min(h[-1]), V[9][0] - b]
        )
    for name, p in (("window", 3), ("repeated", 7)):
        loss = [s[8] + s[p] for s in records]
        control.append(
            [
                name,
                sum(s[9] - s[p] for s in records),
                max(loss),
                sum(x > 3 for x in loss),
                sum(s[6] for s in records),
                sum(1 + s[p] for s in records),
            ]
        )
    return {"prices": control, "decisions": records}


def run(times, inputs):
    seeds = set()
    out = []
    for trials in [past(54, "strides"), get("windowsamples", inputs)]:
        P = []
        for step, rows, held in trials:
            S = {t["seed"] for t in rows}
            assert len(S) == 24 and seeds.isdisjoint(S)
            seeds.update(S)
            P.append([step, panel(rows, held)])
        out.append(P)
    old = next(t for _, r in out[0] for t in r["decisions"] if t[0] == 66376)
    assert old[1:5] == [11, 60, 1, 0]
    # The thirteen supports have precisely the same pilot tape.
    row = past(53, "batches")["rows"][9]
    old = past(54, "dateadvice")
    data = []
    for d, _, _, _, regret in old["instances"]:
        B = [
            [*u, *(b if d < 18 and i >= d else a), False]
            for i, (u, a, b) in enumerate(old["service"])
        ]
        read, stop, chosen, *_ = probe({"batches": B})
        v = levels(dict(row, batches=B))
        assert [x[0] - v[d - 6][0] for x in v] == regret
        data.append([d, read, stop, chosen, regret[chosen - 6]])
    return {"old": out[0], "new": out[1], "collisions": data}
