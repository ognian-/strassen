from ..thirtythree import union
from .common import get
from itertools import combinations


def run(times, inputs):
    tables = union.run(
        times, inputs, [{tuple(r[0]): r for r in t["records"]} for _, t in get("union")]
    )
    needs = []
    for t, (_, old) in zip(tables, get("union")):
        for row, q in zip(t["records"], old["records"], strict=True):
            assert row[: len(q)] == q
            if row[3]:
                needs.append({i for i, *_ in row[5]})
    tariffs = []
    for omit in [-1, 1, 4, 5, 6, 7, 9]:
        for weights in ([1] * 14, [1 + x % 4 for x in range(14)]):
            ans = [
                (sum(weights[i] for i in g), g)
                for n in range(14)
                for g in combinations(range(14), n)
                if omit not in g and all(t.intersection(g) for t in needs)
            ]
            tariffs.append(
                [
                    omit,
                    weights,
                    min(ans, default=None),
                    [i for i, t in enumerate(needs) if t == {omit}],
                ]
            )
    return dict(tables=tables, tariffs=tariffs)
