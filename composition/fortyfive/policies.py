from ..fortythree.policies import execution, p
from ..thirtythree import windows
from .common import get


def reverse(a, q, fee=1, rotate=0):
    b = p.sweep(a)
    i, j, k = q[:3]
    seq = [row[rotate:] + row[:rotate] if rotate else row[::-1] for row in p.menu(a)]
    heads = seq[i][:k]
    used = set(heads)
    tail = [x for x in seq[j] if x not in used]
    charge = {x: (c, h) for x, c, h in a["prices"]}
    vals = [charge[x] for x in heads + tail]
    hits = sum(h for _, h in vals[:k])
    change = i != j and k < 512 and (len(q) == 3 or (hits <= q[3]) == bool(q[4]))
    if change and fee:
        vals.insert(k, (fee, 0))
    if not change:
        vals = [charge[x] for x in seq[i]]
    hi = a["limit"]
    lo = hi * 3 // 4
    events = {t: max(row) for t, row in b["trace"]}
    bills = {lo: 0, hi: 0}
    tick = 0
    for c, h in vals:
        tick += c
        if tick > hi:
            break
        bills[max(lo, tick)] = bills.get(max(lo, tick), 0) + h
    got = 0
    trace = []
    area = 0
    for t in sorted(events.keys() | bills.keys()):
        if trace:
            area += (t - trace[-1][0]) * trace[-1][-1]
        got += bills.get(t, 0)
        if t in events:
            top = events[t]
        trace.append([t, got, top, top - got])
    gap = max(t[-1] for t in trace)
    return dict(
        window=a["start"],
        key=q,
        hits=hits,
        change=change,
        overlap=512 - len(tail) if change else k,
        points=trace,
        worst=gap,
        area=area,
        partial=[p.prefix(vals, hi * j // 8) for j in (6, 7, 8)],
        original=b["keys"],
    )


def run(times, inputs):
    old = get("policies")
    dates = execution(times, 45000)
    # A decision is taken only in a first-batch class that beat fixed 15 on XLIV.
    _, h, _ = min(dates["splits"])
    assert min(dates["splits"]) == old["frozen"]
    # Previous archive stores no initial statistic, use the actual recommended date as class.
    good = {
        d
        for d in {r[1] for r in old["dated"]}
        if sum(v - b for s, k, v, b, c in old["dated"] if k == d) < 0
    }
    out = []
    prev = 15
    for seed, stat, date, v, b, c, _, delta, _ in dates["held"]:
        chosen = date if date in good else 15
        out.append(
            [
                seed,
                stat,
                date,
                v,
                b,
                chosen,
                (v if chosen == date else b) + 1 + (chosen != prev),
                [delta[0], *[x - y for x, y in zip(delta[1:], delta)]],
            ]
        )
        prev = chosen
    ledger = []
    for r in windows.run(times, inputs, range(3312, 3440, 32)):
        d, q0, q, *_ = next(
            t for t in old["windows"] if t[:2] == [r["degree"], r["start"]]
        )
        log = []
        for method in (p.replay, reverse):
            x = method(r, q)
            y = method(r, (q[0], q[0], q[2]))
            log.append([x["hits"], x["area"] - y["area"], x["worst"] - y["worst"]])
        assert [d, q0, q, *log[0]] in old["windows"]
        ledger.append([d, q0, q, *log])
    return dict(good=sorted(good), dated=out, ledger=ledger)
