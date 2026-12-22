from ..thirtyfive.packing import p, assess


def run(times, inputs):
    work, _, extra, _ = p.old.prepare()

    def work_count(tree):
        return 0 if len(tree) == 1 else 1 + sum(map(work_count, tree[1:]))

    rows = []
    for case in range(1, 1890, 47):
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
                g.append([clean.bit_count() + spent.bit_count(), work_count(tree)])
            rows.append([case, i, g, r])
    from .common import get

    train = get("packing")["prices"]
    result = []
    other = [p for k, _, t, *_ in train for p in t]
    slope = len(other) * sum(x * y for x, y in other) - sum(x for x, y in other) * sum(
        y for x, y in other
    )
    for case, i, g, r in rows:
        arm = min(range(2), key=lambda j: g[j][0] * slope)
        result.append([case, i, g, arm, g[arm][1]])
    return dict(
        prices=result, lower=[[k, i, t["bound"]] for k, i, _, t in rows], slope=slope
    )
