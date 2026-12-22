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
    from itertools import combinations

    out = []
    assert dates[-1] == 74 and solve(initial, pool, peak)[0] == 141
    for G in combinations(range(15), 4):
        runs = []
        for h in [(74,) * 4, (71, 72, 73, 74), (73, 73, 74, 74)]:
            if any(initial[k][0] >= d for k, d in zip(G, h)):
                continue
            move = dict(zip(G, h))
            ans = solve(
                sorted((move.get(k, t), v) for k, (t, v) in enumerate(initial)),
                pool,
                peak,
            )
            if ans:
                runs.append([list(h), ans[0] + len(set(h)), ans[1]])
        out.append([G, runs])
    return out
