"""One physical signed table, with six, seven, eight or nine columns missing."""

from functools import cache
from itertools import chain

from ..fiftyfour.boxmenu import EDITS, antichain, check, examine, load, panel, search


def compare(groups):
    boxes, sigs, raw, ties = load(groups)
    rows, fixed, menus, pools = zip(
        *(examine(boxes, sigs, k) for k in range(6, 10)), strict=True
    )
    F = rows[-1]["first"]
    assert F == rows[-2]["first"] == rows[-3]["first"]
    ask = [sum(1 << i for i in v[4]) for v in F[:2]]

    @cache
    def hit(M):
        return panel(M, ties)

    for i, row in enumerate(rows):
        row["fixed"] = hit(antichain(fixed[i]))
        row["service"] = hit(antichain(menus[i]))
        row["either"] = (
            [hit(antichain(menus[i] + [t])) for t in ask] if i else [row["service"]] * 2
        )
    merged = list(chain.from_iterable(menus))
    shared = [hit(antichain(merged + X)) for X in [[], [ask[0]], [ask[1]], ask]]
    data = []
    for i in range(2):
        tab = shared[-1]
        bills = check(rows, raw, boxes, pools, tab["addresses"], i)
        alone = sum(row["either"][i]["storage"] for row in rows)
        data.append(
            {
                "bills": bills,
                "separate": alone,
                "public": tab["storage"] + sum(r["conditional"] for r in bills),
                "private": tab["storage"] + sum(r["direct"] for r in bills),
            }
        )
    return {
        "rows": rows,
        "fixed": hit(antichain(chain.from_iterable(fixed))),
        "any_first": shared[0],
        "either": shared[1:3],
        "both": shared[-1],
        "policies": data,
    }


def run(times, inputs):
    # Existing LIV procedure stops at the stored translated rows.
    return search(times, 232, 1400000000, EDITS, True, compare)
