"""One retained comparison and one unit per date change."""

from ..fortythree.policies import execution, p
from ..thirtythree import windows
from .common import get


def run(times, inputs):
    # Preselect by the price on the previous whole windows, without future replies.
    frozen = {}
    for d, q, before, after, *_ in get("policies")["budgets"]:
        frozen[d] = min(frozen.get(d, (10**18, [])), (sum(t[1] for t in after), q))
    rows = execution(times, 44000)
    old = get("policies")["execution"]
    assert min(rows["splits"]) == min(old["splits"])
    previous = 15
    dated = []
    for seed, _, date, v, b, c, *_ in rows["held"]:
        dated.append([seed, date, v + 1 + (previous != date), b, c])
        previous = date
    report = []
    for r in windows.run(times, inputs, range(3312, 3440, 32)):
        d = r["degree"]
        q = frozen[d][1]
        a = p.replay(r, q)
        b = p.replay(r, (q[0], q[0], q[2]))
        report.append(
            [
                d,
                r["start"],
                q,
                a["hits"],
                a["area"] - b["area"],
                a["worst"] - b["worst"],
            ]
        )
    return dict(dated=dated, frozen=min(rows["splits"]), windows=report)
