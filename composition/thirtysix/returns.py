from ..thirtyfive.returns import b, earlier, solve
from .common import get


def run(times, inputs):
    panel = get("returns")[41]
    row = b.get("boxes")["rows"][41]
    ref = earlier("boxes")["rows"][41]
    pool = {k: v for k, v, *_ in ref[-1]["trace"]}
    peak = panel[0]
    initial = row[6]
    dates = sorted({t for t, v in initial})
    triple = [panel[5][2], *panel[5][3]]
    trials = []
    for j in [
        None,
        *[k for k, (t, v) in enumerate(initial) if t != dates[-1] and k not in triple],
    ]:
        G = triple + ([] if j is None else [j])
        for h in dates:
            if h <= max(initial[k][0] for k in G):
                continue
            seq = sorted((h if k in G else t, v) for k, (t, v) in enumerate(initial))
            ans = solve(seq, pool, peak)
            if ans:
                trials.append([G, h, ans[0] + 1, ans[1]])
    assert trials[0][2] == 126
    return dict(control=panel[:2], trials=trials)
