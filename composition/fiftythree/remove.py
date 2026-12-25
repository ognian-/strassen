"""Which savings from dropping a live incidence survive tensor replay?"""

from collections import Counter

from ._cut import model, old, past, plan, replay


def evaluate(ops, outs, erase=None):
    vals = [{}] + [{j: 1} for j in range(18)]

    def read(x):
        return {k: a if x > 0 else -a for k, a in vals[abs(x)].items()}

    for i, (op, a, b) in enumerate(ops, 19):
        u = {} if (i, 0) == erase else read(a)
        v = {} if (i, 1) == erase else read(b)
        if op == "+":
            for j, h in v.items():
                u[j] = u.get(j, 0) + h
        else:
            assert op == "*" and all(j < 9 for j in u) and all(9 <= j < 18 for j in v)
            u = {18 + j * 9 + k - 9: w * t for j, w in u.items() for k, t in v.items()}
        vals.append({k: x for k, x in u.items() if x})
    return [read(i) if erase != (0, j) else {} for j, i in enumerate(outs)]


def intervals(ops, outs, erase=None):
    n = len(ops)
    counts = [0] * (n + 1)
    uses = [[] for _ in range(n + 19)]
    for j, x in enumerate(outs):
        if erase != (0, j):
            uses[abs(x)].append(n)
    for i, (_, a, b) in enumerate(ops):
        for j, x in enumerate([a, b]):
            if erase != (19 + i, j):
                uses[abs(x)].append(i)
    for label, reads in enumerate(uses):
        if reads:
            for t in range(max(0, label - 18), max(reads) + 1):
                counts[t] += 1
    return counts


def run(times, inputs):
    result = []
    for j, d in old("spells")["controls"]:
        p = plan(past(45, "third")["cases"][j][1:])
        for cap in ("12", "13"):
            if cap not in d:
                continue
            k = int(cap)
            z, _ = replay(p, d[cap][3])
            ops, outs = z["ops"], z["outputs"]
            initial = intervals(ops, outs)
            _Q, m, _, U = model(z, 0)
            for i, n in enumerate(initial):
                assert n == sum(not m & b and bool(v & (m | 1)) for b, v in U.items())
                if i < len(ops):
                    m ^= 1 << (19 + i)
            ref = evaluate(ops, outs)
            assert z["mask"] == 219
            assert ref == [
                {18 + 9 * (3 * (i // 3) + s) + 3 * s + i % 3: 1 for s in range(3)}
                for i in (0, 1, 3, 4, 6, 7)
            ]
            jobs = [(i, o) for i in range(19, 19 + len(ops)) for o in (0, 1)] + [
                (0, o) for o in range(len(outs))
            ]
            ledger = []
            for e in jobs:
                live = intervals(ops, outs, e)
                x = sum(max(0, u - k) - max(0, v - k) for u, v in zip(initial, live))
                assert all(a - b in (0, 1) for a, b in zip(initial, live))
                y = evaluate(ops, outs, e)
                diffs = [
                    sum(g.get(i, 0) != h.get(i, 0) for i in g.keys() | h.keys())
                    for g, h in zip(ref, y)
                ]
                ledger.append((*e, sum(initial) - sum(live), x, diffs))
            result.append(
                {
                    "program": j,
                    "capacity": k,
                    "trace": initial,
                    "savings": sorted(Counter(x for i, o, s, x, g in ledger).items()),
                    "deletions": ledger,
                }
            )
    return result
