"""One thawed mixed root, deadline permutations, and tagged cache slots."""

from collections import Counter, defaultdict
from itertools import combinations_with_replacement, groupby, product

from ..twentyfive.rotations import keys, loads
from ..twentynine.ownership import r
from ..twentynine.readings import w
from ..twentynine.returns import b
from .common import earlier, old


def walsh():
    out = []
    for idx, record in enumerate(w.examples()):
        _, root, s, t, u, v = record["mixed"]
        q = w.x.Program(16)
        q.ops = record["ops"][: v - 16]
        q.outputs = list(range(1, v + 1))
        cols = list(
            zip(*(q.execute([int(i == j) for i in range(16)]) for j in range(16)))
        )

        def value(i):
            return tuple(x if i > 0 else -x for x in cols[abs(i) - 1])

        def pairs(k):
            for i, j in combinations_with_replacement(range(1, k), 2):
                for a, d in product([i, -i], [j, -j]):
                    yield (a, d, 0), tuple(x + y for x, y in zip(value(a), value(d)))

        targets = [value(i) for i in [t, u, v]]
        lookup = defaultdict(list)
        for i in range(1, root):
            for a in [i, -i]:
                lookup[value(a)].append(a)
        # Replacing a root that has other consumers would need a further
        # repair. In these four programs its last use lies in this block.
        assert all(root not in map(abs, z[:2]) for z in record["ops"][v - 16 :])

        def signed(h):
            return tuple(-x for x in h)

        count = changed = 0
        best = None
        for start, A in pairs(root):
            lookup[A].append(root)
            lookup[signed(A)].append(-root)
            cols[root - 1] = A
            fixed = [
                [g for g, z in pairs(k) if s not in map(abs, g[:2]) and z == want]
                for k, want in zip((t, u, v), targets)
            ]
            for gate, H in pairs(s):
                opts = []
                for want in targets:
                    opts.append(
                        [
                            (j * s, i, 0)
                            for j in (1, -1)
                            for i in lookup.get(
                                tuple(x - j * y for x, y in zip(want, H)), ()
                            )
                        ]
                    )
                if sum(map(bool, opts)) < 2:
                    continue
                for a, d, c in product(*(x + y for x, y in zip(fixed, opts))):
                    if sum(s in map(abs, z[:2]) for z in (a, d, c)) < 2:
                        continue
                    key = [start, gate, a, d, c]
                    z = w.x.Program(16)
                    z.ops = record["ops"][: root - 17] + key + record["ops"][v - 16 :]
                    z.outputs = record["outputs"]
                    try:
                        ledger = z.ledger()
                    except ArithmeticError:
                        continue
                    z.check()
                    data = dict(record, ops=z.ops, ledger=ledger)
                    cs = [w.charge.old.prev.program(data, k, False) for k in (0, 8)]
                    count += 1
                    changed += start != record["ops"][root - 17]
                    trial = [max(map(max, cs)), sum(map(sum, cs)), key, cs]
                    if best is None or trial < best:
                        best = trial
                        sched = w.charge.schedule("shared", data, True)
            lookup[A].pop()
            lookup[signed(A)].pop()
        out.append([idx, count, changed, best, sched])
    return out


def boxes():
    out = []
    for row, ref, control in zip(
        b.get("boxes")["rows"], earlier("boxes")["rows"], old("returns"), strict=True
    ):
        returns = row[6]
        pool = {k: v for k, v, *_ in ref[-1]["trace"]}

        def exp(t, v):
            return bool(v and abs(v) - 17 < t - 9)

        groups = [
            (t, [v for _, v in q]) for t, q in groupby(returns, key=lambda x: x[0])
        ]
        # Retaining even one coefficient consumes at least the one scratch
        # slot it could save. First optimize peak with all regenerated.
        dp = {0: (max(pool.values()), 0, ())}
        for j, (t, g) in enumerate(groups):
            next_t = groups[j + 1][0] if j + 1 < len(groups) else t
            by = defaultdict(list)
            for v in g:
                by[exp(t, v), exp(next_t, v)].append(v)
            kinds = sorted(by)
            start = tuple(len(by[a]) for a in kinds)
            tab = {(start, x): z for x, z in dp.items()}
            for _ in g:
                nxt = {}
                for (counts, x), (peak, cost, path) in tab.items():
                    for i, k in enumerate(counts):
                        if not k:
                            continue
                        v = by[kinds[i]][k - 1]
                        a = counts[:i] + (k - 1,) + counts[i + 1 :]
                        d = exp(t, x) + exp(t, v)
                        z = max(peak, pool[t] + d), cost + d * 16, path + (v,)
                        if (a, v) not in nxt or z < nxt[a, v]:
                            nxt[a, v] = z
                tab = nxt
            dp = {v: z for (counts, v), z in tab.items()}
        peak, cost, path = min(dp.values())
        assert peak <= control[-1][-1][0]
        events = []
        pos = 0
        for t, h in pool.items():
            events.append((h, (), path[pos - 1 : pos] + path[pos:], t))
            while pos < len(path) and returns[pos][0] == t:
                pair = path[max(0, pos - 1) : pos + 1]
                events.append((h, pair, path[max(0, pos - 1) :], t))
                pos += 1
        assert pos == 16

        def bill(keep):
            high = fee = 0
            for h, pair, active, t in events:
                x = h + sum(keep[v] for v in active if exp(t, v))
                for v in pair:
                    if exp(t, v):
                        fee += 16 - keep[v]
                        x += int(keep[v] < 16)
                high = max(high, x)
            return high, fee

        keep = Counter()
        assert bill(keep) == (peak, cost)
        for v in path:
            for k in range(16, 0, -1):
                keep[v] = k
                if bill(keep)[0] <= peak:
                    break
            else:
                keep[v] = 0
        out.append([peak, cost, bill(keep)[1], path, [keep[v] for v in path]])
    return out


def rotations():
    out = []
    for f in r.get("rotations", r.XXVI):
        for slot, spare, fee in product(range(4), range(3), (1, 2)):
            options = []
            for i, program in enumerate(f["witnesses"]):
                dem = [keys(p) for p in program]
                cap = f["k"] + (spare or 1)
                if max(len(d[0]) for d in dem) > cap:
                    continue
                # A conversion upgrades one cached value at a time,
                # before its use, in place. Pay for ancestry once per
                # converted entry. Or maintain wire identities throughout.
                for wire in (0, 1):
                    demand = [d[wire] for d in dem]
                    cost = loads(demand, cap, True)[int(not spare)] * fee + sum(
                        len(v) - f["k"] for v in demand
                    )
                    conversion = 0 if wire else len(dem[slot][0])
                    options.append((cost + conversion, i, wire, conversion))
            win = min(options)
            bound = f["costs"][f"values/1/{spare}/{fee}"][0]
            assert win[0] >= bound
            out.append([slot, spare, fee, bound, *win])
    return out


def run(times, inputs):
    return dict(boxes=boxes(), rotations=rotations(), walsh=walsh())
