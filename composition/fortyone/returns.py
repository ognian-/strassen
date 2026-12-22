from ..thirtyfive.returns import b as boxes, earlier, solve
from ..thirtysix.common import get


def run(times, inputs):
    panel = get("returns")[41]
    row = boxes.get("boxes")["rows"][41]
    ref = earlier("boxes")["rows"][41]
    pool = {k: v for k, v, *_ in ref[-1]["trace"]}
    peak = panel[0]
    initial = row[6]
    dates = sorted({t for t, v in initial})

    out = []
    assert dates[-1] == 74 and solve(initial, pool, peak)[0] == 141
    for i, (a, x) in enumerate(initial):
        for j, (b, y) in enumerate(initial):
            if a == b:
                continue
            trials = []
            for d in range(1, min(74 - b, a - 1) + 1):
                move = {i: a - d, j: b + d}
                if a - d < 0:
                    continue
                ans = solve(
                    sorted((move.get(k, t), v) for k, (t, v) in enumerate(initial)),
                    pool,
                    peak,
                )
                if ans:
                    trials.append([ans[0], ans[0] + 2 * d, d, ans[1]])
            out.append(
                [
                    i,
                    j,
                    len(trials),
                    min(trials, default=None),
                    min(trials, key=lambda t: t[1:], default=None),
                ]
            )
    return dict(peak=peak, dates=initial, pairs=out)
