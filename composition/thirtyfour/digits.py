"""Price installed banks and independent physical reads. HiGHS is local to this panel."""

from itertools import permutations, combinations
from ..thirtytwo.common import old
from ..twentyeight.common_digits import bits
from .common import get
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context


def solve(job):
    import highspy as hi
    import numpy as np

    clauses, pat, relax = job
    groups = [*pat, *[(i,) for i in range(6) if all(i not in e for e in pat)]]
    rows = [[v.bit_length() - 1 for v in bits(x)] for x in clauses]
    cols = sorted(set().union(*map(set, rows)))
    public = [i for i in cols if i < 132]
    local = [[i for i in cols if i // 132 == j + 1] for j in range(6)]
    installed = [
        (k, i)
        for k, e in enumerate(groups)
        for i in sorted({i % 132 for j in e for i in local[j]})
    ]
    price = len(public) + len(installed)
    variables = price + len(cols) - len(public)
    bank = {x: len(public) + i for i, x in enumerate(installed)}
    raw = {x: (i if x < 132 else i + len(installed)) for i, x in enumerate(cols)}
    h = hi.Highs()
    h.setOptionValue("output_flag", False)
    h.setOptionValue("threads", 1)
    h.setOptionValue("mip_rel_gap", 0.0)
    h.setOptionValue("mip_abs_gap", 0.0)
    h.addVars(variables, np.zeros(variables), np.ones(variables))
    h.changeColsCost(price, np.arange(price), np.ones(price))
    h.changeColsIntegrality(
        variables, np.arange(variables), np.ones(variables, dtype=np.uint8)
    )

    def add(ids, lo, up, neg=False):
        co = np.ones(len(ids))
        if neg:
            co[0] = -1
        status = h.addRow(lo, up, len(ids), ids, co)
        assert status == hi.HighsStatus.kOk

    def suppliers(i):
        if i < 132:
            return [raw[i]]
        return [bank[k, i % 132] for k, e in enumerate(groups) if i // 132 - 1 in e]

    for row in rows:
        add([raw[i] for i in row], 1, hi.kHighsInf)
        if relax:
            add(sorted({a for i in row for a in suppliers(i)}), 1, hi.kHighsInf)
    if not relax:
        for i in cols:
            if i >= 132:
                add([raw[i], *suppliers(i)], 0, hi.kHighsInf, True)
    base = h.getNumRow()
    for r in local:
        add([raw[i] for i in public + r], 0, 132)
    ans = []
    for limit in [132, 18, 19, 20, 21, 22, 23, 24, 25, 26]:
        for j in range(6):
            h.changeRowBounds(base + j, 0, limit)
        status = h.run()
        assert (
            status == hi.HighsStatus.kOk
            and h.getModelStatus() == hi.HighsModelStatus.kOptimal
        )
        info = h.getInfo()
        x = h.getSolution().col_value
        assert all(abs(q - round(q)) < 1e-5 for q in x)
        take = {j for j, q in enumerate(x) if q > 0.5}
        cost = len({j for j in take if j < price})
        assert abs(info.mip_dual_bound - cost) < 1e-5
        a = sum(1 << i for i in public if raw[i] in take)
        v = [sum(1 << (i % 132) for i in r if raw[i] in take) for r in local]
        masks = [
            sum(1 << i for (k, i), b in bank.items() if b in take and k == p)
            for p in range(len(groups))
        ]
        assert cost == a.bit_count() + sum(b.bit_count() for b in masks)
        assert all(a.bit_count() + w.bit_count() <= limit for w in v)
        from functools import reduce
        from operator import or_

        cover = [
            reduce(or_, (b for e, b in zip(groups, masks) if j in e)) for j in range(6)
        ]
        assert relax or all(not w & ~q for w, q in zip(v, cover))
        for seq in [v, cover]:
            t = a + sum(w << (132 * (1 + j)) for j, w in enumerate(seq))
            assert all(t & c for c in clauses)
        ans.append([limit, cost, a, v, masks])
        if limit < 132 and cost == ans[0][1]:
            break
    return [groups, relax, ans]


def run(times, inputs):
    result = []
    with ProcessPoolExecutor(8, mp_context=get_context("spawn")) as pool:
        for panel, prior in zip(old("digits"), get("digits"), strict=True):
            clauses, n, w = panel["separate"]
            assert n == 99 and all(c & w for c in clauses)
            assert [[q[0] for r, q in g] for g in prior["fronts"]] == [
                [54, 53, 52],
                [90, 86, 85, 83, 82],
            ]
            jobs = [
                (clauses, ((a, b), (b, c), (c, d)), flag)
                for a, b, c, d in permutations(range(6), 4)
                if a < d
                for flag in [False, True]
            ]
            jobs.extend(
                (clauses, ((a, b), (b, c), (a, c)), flag)
                for a, b, c in combinations(range(6), 3)
                for flag in [False, True]
            )
            rows = list(pool.map(solve, jobs))
            fronts = []
            for size in [4, 3]:
                for flag in [False, True]:
                    menu = [
                        (j, r)
                        for j, (g, f, r) in enumerate(rows)
                        if len(set(sum(g[:3], ()))) == size and flag == f
                    ]
                    floor = min(r[0][1] for j, r in menu)
                    out = []
                    for lim in range(18, 27):
                        cost, pos = min(
                            (min(v[1] for v in r[1:] if v[0] <= lim), j)
                            for j, r in menu
                        )
                        if not out or cost < out[-1][1]:
                            out.append([lim, cost, pos])
                        if cost == floor:
                            break
                    fronts.append([size, flag, floor, out])
            result.append(dict(fronts=fronts, rows=rows))
    return result
