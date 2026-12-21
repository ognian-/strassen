"""Directed minimizer tests on nested cuts and exact d6 probe counts."""

import json
from itertools import combinations

from .larch import P, load, read


def nested():
    out = []
    for tips in (5, 70):
        rows = [
            r
            for r in read(P / "publication/strassen/d10-interfaces.tsv")
            if int(r["tips"]) == tips
        ]
        left, right, excess = {}, {}, {}
        for r in rows:
            i, j = int(r["inside"]), int(r["outside"])
            for k, side, a in [(i, left, "inside"), (j, right, "outside")]:
                n = int(r[a + "_count"])
                assert side.setdefault(k, n) == n > 0
            excess[i, j] = int(r["excess"])
        tests = []
        for i, k in combinations(left, 2):

            def price(a, b):
                return sum(right[j] * excess[b, j] for j in right if not excess[a, j])

            tests.append([i, k, price(i, k), price(k, i)])
        count = sum(left[i] * right[j] for i, j in excess if not excess[i, j])
        assert count == 2756148702220415328583680000
        out.append(
            dict(
                tips=tips,
                inside=list(left.values()),
                outside=list(right.values()),
                matrix=[[excess[i, j] for j in right] for i in left],
                directed=tests,
                count=count,
            )
        )
    return out


def probes(cases, new):
    earlier = {
        int(r["trial"]): list(map(int, r["prices_by_class"].split(",")))
        for r in read(P / "publication/A15-B15/d6-stem-witnesses.tsv")
    }
    ids = {305: 3, 307: 3, 308: 3, 309: 39}
    results = []
    for mode, data in cases.items():
        for r in data:
            late = r["box"] == 125
            f = {t: v for t, v, g in new["named"]} if late else earlier
            w = list(zip(*f.values(), strict=True))
            if late:
                sub = [1, 3, 5, 7, 8, 11, 12, 18]
            else:
                sub = [5, 11, 13]
                assert r["halfspaces"]["triangle"]
                keys = [
                    (v, f[ids[v]][j] if v in ids else None) for j, v in enumerate(f[52])
                ]
                assert all(
                    (keys[i] == keys[j]) == (w[i] == w[j])
                    for i, j in combinations(range(18), 2)
                )
            bound = 0
            for i, j, c, h, mean, sq in r["rows"]:
                assert (w[i - 1] == w[j - 1]) == (not c and not h)
                if i in sub and j in sub:
                    bound = max(
                        bound,
                        *[
                            abs(c + sum(fn(y for _, y in v) for _, v in h))
                            for fn in (min, max)
                        ],
                    )
            assert bound + 1 < len({w[i - 1] for i in sub}) == len(sub)
            results.append([mode, r["box"], len(set(w)), sub, bound])
    return dict(results=results, prices=earlier, second=ids)


def run(times, inputs):
    load()
    return dict(
        cuts=nested(),
        d6=probes(
            *(
                json.loads((inputs / (n + ".json")).read_text())
                for n in ("stems", "named")
            )
        ),
    )
