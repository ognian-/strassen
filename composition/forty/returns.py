from ..thirtyfive.returns import b, earlier, solve
from ..thirtysix.common import get


def run(times, inputs):
    panel = get("returns")[41]
    row = b.get("boxes")["rows"][41]
    ref = earlier("boxes")["rows"][41]
    pool = {k: v for k, v, *_ in ref[-1]["trace"]}
    peak = panel[0]
    initial = row[6]
    dates = sorted({t for t, v in initial})
    from itertools import combinations, permutations

    out = []
    assert dates[-1] == 74 and solve(initial, pool, peak)[0] == 141
    for G in combinations(range(15), 4):
        options = {}
        for d in range(74, 49, -1):
            dates = (d, 74, 74, 74)
            fee = 74 - d + 1
            rows = []
            for h in sorted(set(permutations(dates))):
                if any(initial[k][0] >= d for k, d in zip(G, h)):
                    continue
                move = dict(zip(G, h))
                ans = solve(
                    sorted((move.get(k, t), v) for k, (t, v) in enumerate(initial)),
                    pool,
                    peak,
                )
                if ans:
                    rows.append([ans[0] + fee, h, ans[1]])
            if rows:
                options.setdefault(fee, []).append([len(rows), min(rows)])
        out.append(
            [
                G,
                [
                    [q, sum(x for x, y in g), min(y for x, y in g)]
                    for q, g in sorted(options.items())
                ],
            ]
        )
    return out
