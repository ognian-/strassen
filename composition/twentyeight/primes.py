"""Train at all completion times with a single change of traversal."""

from itertools import product
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..twentysix.primes import LENGTH, base, build, sweep
from ..twentythree.execution import prefix
from .common import HERE, XXV, XXVI, get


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


def train(items, exe, fee):
    table = []
    for a in items:
        ids = {x: i for i, (x, c, h) in enumerate(a["prices"])}
        assert all(c > 0 and h in (0, 1) for x, c, h in a["prices"])
        data = [
            len(ids),
            a["limit"],
            fee,
            *(v for x, c, h in a["prices"] for v in (c, h)),
            *(ids[x] for row in menu(a) for x in row),
        ]
        it = iter(
            map(
                int,
                check_output([exe], input=" ".join(map(str, data)), text=True).split(),
            )
        )
        table.append(list(zip(it, it, it)))
    return table


def replay(a, q, fee=1):
    b = sweep(a)
    i, j, k = q[:3]
    seq = menu(a)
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
        hits=hits,
        change=change,
        overlap=512 - len(tail) if change else k,
        points=trace,
        worst=gap,
        area=area,
        partial=[prefix(vals, hi * j // 8) for j in (6, 7, 8)],
        original=b["keys"],
    )


def fit(table):
    N = len(table)
    best = [None] * (N + 1)
    count = 0
    for (i, j, k), t in zip(
        product(range(15), range(15), range(513)), zip(*table), strict=True
    ):
        fixed = [v[(i * 15 + i) * 513] for v in table]
        cuts = sorted({h for h, a, b in t})
        for h in cuts:
            for low in [1, 0]:
                if not low and h == cuts[-1]:
                    continue
                q = i, j, k, h, low
                s = [
                    (a, b) if (c <= h) == bool(low) else v[1:]
                    for (c, a, b), v in zip(t, fixed)
                ]
                total = sum(v for _, v in s)
                peak = max(x for x, _ in s)
                count += 1
                for m in range(N + 1):
                    if m < N:
                        if h == t[m][0] and sum(y[0] == h for y in t) == 1:
                            continue
                        if not low and not any(
                            y[0] > h and r != m for r, y in enumerate(t)
                        ):
                            continue
                        score = (
                            max(x for r, (x, v) in enumerate(s) if r != m),
                            total - s[m][1],
                            q,
                        )
                    else:
                        score = peak, total, q
                    if best[m] is None or score < best[m]:
                        best[m] = score
    return count, best


def run(times, inputs):
    panel = get("primes")
    prev = get("primes", XXV)["windows"] + get("primes", XXVI)["fresh"]
    out = {}
    with TemporaryDirectory() as d:
        exe = build(d, "primes", HERE)
        for deg in (4, 5):
            first = [a for a in prev if a["degree"] == deg]
            old = train(first, exe, 0)
            opt = min(
                (max(t[1] for t in s), sum(t[2] for t in s), list(q))
                for q, s in zip(
                    product(range(15), range(15), range(513)), zip(*old), strict=True
                )
            )
            assert list(opt) == panel["fitted"][str(deg)]["best"]
            del old
            rows = first + [a for a in get("windows") if a["degree"] == deg]
            held = [a for a in get("windows", inputs) if a["degree"] == deg]
            table = train(rows, exe, 1)
            count, best = fit(table)
            fixed = min(
                (max(t[1] for t in s), sum(t[2] for t in s), q)
                for q, s in zip(
                    product(range(15), range(15), range(513)), zip(*table), strict=True
                )
            )
            trials = []
            for j, (worst, area, q) in enumerate(best):
                z = [replay(a, q) for a in rows]
                sample = [t for i, t in enumerate(z) if i != j]
                assert worst == max(t["worst"] for t in sample) and area == sum(
                    t["area"] for t in sample
                )
                trials.append([worst, area, q, z[j] if j < len(z) else z])
            out[deg] = dict(
                old=opt,
                count=count,
                fixed=fixed,
                training=trials,
                held=[
                    [replay(a, q) for a in held]
                    for q in (opt[2], fixed[2], best[-1][2])
                ],
            )
            del table
    return out
