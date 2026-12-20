"""Train at all completion times with a single change of traversal."""

from itertools import product
from tempfile import TemporaryDirectory
from subprocess import check_output
from time import perf_counter
from ..twentysix.primes import sweep, base, LENGTH, build
from ..twentythree.execution import prefix
from .common import get, XXV, HERE


def menu(a):
    bs = [base(a["degree"], a["start"] + i) for i in range(LENGTH)]
    seq = []
    for r in a["selected"].values():
        cs = r["constants"]
        seq.extend(
            [
                [b + c for b in bs for c in cs],
                [b + c for b in bs for c in reversed(cs)],
                [b + c for c in cs for b in bs],
            ]
        )
    assert len(seq) == 15 and all(len(set(r)) == len(r) == 512 for r in seq)
    return seq


def train(items, exe):
    table = []
    for a in items:
        ids = {x: i for i, (x, c, h) in enumerate(a["prices"])}
        assert all(c > 0 and h in (0, 1) for x, c, h in a["prices"])
        data = [
            len(ids),
            a["limit"],
            *(v for x, c, h in a["prices"] for v in (c, h)),
            *(ids[x] for row in menu(a) for x in row),
        ]
        it = iter(
            map(
                int,
                check_output([exe], input=" ".join(map(str, data)), text=True).split(),
            )
        )
        table.append(list(zip(it, it)))
    scores = [
        (max(v for v, w in t), sum(w for v, w in t), q)
        for t, q in zip(
            zip(*table), product(range(15), range(15), range(513)), strict=True
        )
    ]
    best = min(scores)
    return dict(
        count=len(scores),
        best=best,
        ties=sum(t[:2] == best[:2] for t in scores),
        fixed=min(t for t in scores if t[2][0] == t[2][1]),
    )


def replay(a, q):
    b = sweep(a)
    i, j, k = q
    seq = menu(a)
    heads = seq[i][:k]
    used = set(heads)
    tail = [x for x in seq[j] if x not in used]
    charge = {x: (c, h) for x, c, h in a["prices"]}
    vals = [charge[x] for x in heads + tail]
    hi = a["limit"]
    lo = hi * 3 // 4
    events = {t: max(row) for t, row in b["trace"]}
    bills = {lo: 0, hi: 0}
    p = 0
    for c, h in vals:
        p += c
        if p > hi:
            break
        bills[max(lo, p)] = bills.get(max(lo, p), 0) + h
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
        overlap=512 - len(tail),
        points=trace,
        worst=gap,
        area=area,
        partial=[prefix(vals, hi * j // 8) for j in (6, 7, 8)],
        original=b["keys"],
    )


def run(times, inputs):
    panel = get("primes")
    observed = get("primes", XXV)["windows"] + panel["fresh"]
    prior = []
    for a, r in zip(observed, panel["results"], strict=True):
        t = sweep(a)
        assert t["worst"] == r["worst"] and t["area"] == r["area"]
        prior.append(t["worst"][r["policy"]])
    out = {}
    with TemporaryDirectory() as d:
        exe = build(d, "primes", HERE)
        for deg in (4, 5):
            data = [a for a in observed if a["degree"] == deg]
            t = perf_counter()
            result = train(data, exe)
            times[deg] = perf_counter() - t
            key = result["best"][2]
            result["training"] = rows = [replay(a, key) for a in data]
            assert (
                max(t["worst"] for t in rows),
                sum(t["area"] for t in rows),
            ) == result["best"][:2]
            out[deg] = result
    for a in get("windows", inputs):
        v = out[a["degree"]]
        v.setdefault("fresh", []).append(replay(a, v["best"][2]))
        v.setdefault("original", []).append(replay(a, v["fixed"][2]))
    return dict(prior=prior, fitted=out)
