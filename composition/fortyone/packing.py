from ..thirtyfive.packing import p, assess


def panel(offset):
    work, _, extra, _ = p.old.prepare()

    def work_count(tree):
        return 0 if len(tree) == 1 else 1 + sum(map(work_count, tree[1:]))

    rows = []
    for case in range(offset, 1890, 47):
        for i in range(6):
            probes, v = work[extra[case][1]]
            if probes[i].bit_count() > 35:
                continue
            r = assess(probes, v, i, True)
            _, states, tests = r["rows"][0]
            B, record = tests[-1]
            if not record.get("parts") or B != r["bound"]:
                continue
            g = []
            for ids, tree in zip(record["parts"], record["trees"], strict=True):
                clean = spent = 0
                for j in ids:
                    a, b, h = states[j]
                    clean |= a
                    spent |= b
                from functools import cache
                from ..thirtyfive.packing import p as model

                goals = tuple(sum(1 << z for z in range(3) if x & (73 << z)) for x in v)

                @cache
                def shorter(state, budget):
                    if any(d > budget for c, s, d in state):
                        return None
                    mask = 0
                    for c, s, d in state:
                        mask |= c | s
                    if not mask or model.meet(mask, goals):
                        return 0
                    if max(d for c, s, d in state) == budget:
                        return None
                    for q in probes[6:]:
                        kids = [
                            tuple(
                                sorted(
                                    set(
                                        (c & y, (s & y) | (c & ~y), d)
                                        for c, s, d in state
                                        if c or s & y
                                    )
                                )
                            )
                            for y in (q, ~q)
                        ]
                        ans = [shorter(k, budget - 1) for k in kids]
                        if None not in ans:
                            return 1 + sum(ans)

                cut = shorter(tuple(tuple(states[j]) for j in ids), B - 2)
                g.append(
                    [
                        clean.bit_count() + spent.bit_count(),
                        work_count(tree),
                        cut,
                        shorter.cache_info().currsize,
                    ]
                )
            rows.append([case, i, g, r])
    by = {}
    for k, i, g, r in rows:
        first, second = g
        gate = min(range(2), key=lambda j: (g[j][0], -j))
        by[k, i] = [
            k,
            i,
            g,
            second[1],
            g[gate][1],
            min(a[1] for a in g),
            0 if first[1] == 0 else second[1],
            1 + (0 if first[1] == 0 else second[1]),
        ]
    return list(by.values())


def run(times, inputs):
    return [panel(k) for k in (6, 7, 8, 9)]
