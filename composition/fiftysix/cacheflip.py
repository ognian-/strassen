"""Pay the store, discovery and revalidation costs across a changed boundary."""

from collections import Counter
from itertools import product

from ..fiftyfour import _larch as u
from ..fiftyfour import _project as p
from ..fiftyfour import filtering
from ..fortyseven.common import get, past

REQUIRES = ("boundaryflip",)
RULES = [None, *product((2, 4, 8, 16, 32), (False, True))]


def tape(case):
    import u33_walk as w

    r = u.local(dict(case, key=case["key"].replace("-", "")))
    panels = {}
    catalogs = {}

    class Trace(p.rule(False, Counter())):
        previous = None

        def evaluate(self, left, right, ones, memo, key, enable):
            mask = right[0][1].mask
            assert all(z.mask == mask for _, z in right)
            if memo is not self.previous:
                assert mask not in panels
                panels[mask] = []
                self.previous = memo
            this = tuple(sorted((y, z.count) for y, z in right))
            assert catalogs.setdefault((mask, key), this) == this
            delta, x = p.project(left, ones, *p.masks(ones, right))
            out = []
            for y, z in right:
                self.pay("exact", 1)
                cost = self.r.f.join(left, y)[1]
                residual = (x & (3 * ones ^ y)).bit_count()
                assert cost == delta + residual
                out.append((residual, y, z.count))
                yield cost, z
            value = min(a[0] for a in out)
            answers = tuple(sorted((y, c) for d, y, c in out if d == value))
            panels[mask].append((key, len(right), left, x, (value, answers)))

    old = w.Screened
    try:
        w.Screened = Trace
        data, _, _, lines, _ = p.attempt(r, "BLOCKS", 4096)
    finally:
        w.Screened = old
    assert data["status"] == "complete" and data["visits"] == filtering.verify(
        r, case, lines
    )
    assert data["signature"] == case["support"]["signature"]
    assert sum(n for q in panels.values() for _, n, *_ in q) == data["exact"]
    return panels, catalogs, data["total"] - data["exact"]


def cost(first, later, rule, action):
    threshold, project = rule or (10**9, False)
    direct = hits = saved = search = setup = read = write = retain = check = share = (
        live
    ) = stale = wrong = 0
    for m in sorted(set(first[0]) | set(later[0])):
        old = None
        prior = {}
        for i, (panels, cat, _) in enumerate((first, later)):
            lines = panels.get(m, [])
            g = next((k for k, n, *_ in lines if n >= threshold), None)
            direct += sum(v[1] for v in lines)
            search += sum(v[1] > 1 for v in lines)
            if g is None:
                continue
            bank = cat[m, g]
            table = {}
            setup += project * len(bank)
            if action == "carry":
                if not i:
                    retain += len(bank)
                elif old:
                    check += len(bank)
                    if old == bank:
                        share += 1
                        table = prior.copy()
            original = set(table)
            for k, n, a, b, answers in lines:
                if g != k:
                    continue
                key = b if project else a
                read += 1 + project
                if i and key in prior:
                    stale += 1
                    wrong += answers != prior[key]
                if key in table:
                    assert table[key] == answers
                    hits += 1
                    saved += n
                    if key in original:
                        live += n
                        original.remove(key)
                else:
                    write += 1 + len(answers[1])
                    table[key] = answers
            if not i:
                prior = table
                old = bank
    if not rule:
        search = 0
    total = direct + search + setup + read + write + retain + check - saved
    return [
        total,
        direct,
        hits,
        saved,
        search,
        setup,
        read,
        write,
        retain,
        check,
        share,
        live,
        stale,
        wrong,
    ]


def fold(cases, base):
    rows = []
    for j in range(len(cases[0]["charts"])):
        tests = [0] * 11
        run = [0] * 11
        for k, r in enumerate(cases):
            out = tests if k in base else run
            for i, t in enumerate(r["charts"][j]):
                out[i] += t[0]

        def cheapest(v):
            m = min(v[1:])
            winners = [i for i, t in enumerate(v) if i and t == m]
            return [winners, [0] if v[0] <= m else winners]

        chosen = cheapest(tests)
        rows.append(
            [
                tests,
                run,
                chosen,
                cheapest(run),
                [run[q[0]] + 4 for q in chosen],
                sum(
                    min(x[0] for x in t["charts"][j])
                    for k, t in enumerate(cases)
                    if k not in base
                ),
            ]
        )
    return rows


def run(times, inputs):
    hist = past(55, "boundarydraws")
    paired = get("boundaryflip", inputs)
    stats = past(55, "cachegroups")[-len(hist) :]
    cases = []
    with u.imports():
        for a, b, old in zip(hist, paired, stats, strict=True):
            X = tape(a)
            Y = tape(b)
            charts = []
            for other, mode in ((Y, "reset"), (Y, "carry"), (X, "carry")):
                studies = [cost(X, other, p, mode) for p in RULES]
                charts.append(studies)
            zero = ({}, {}, 0)
            for i, key in enumerate(RULES[:3]):
                assert cost(X, zero, key, "reset")[0] + X[2] == old["budgets"][i]
            for i in range(len(RULES)):
                r, t = charts[0][i], charts[1][i]
                assert t[0] == r[0] + t[8] + t[9] - t[11] - (r[7] - t[7])
            common = len(set(a["support"]["ranks"]) & set(b["support"]["ranks"]))
            cases.append(
                {
                    "key": a["key"],
                    "charts": charts,
                    "fixed": [X[2], Y[2]],
                    "support": [a["stats"]["names"], b["stats"]["names"], common],
                }
            )
    width = fold(cases, set(range(8)))
    even = fold(cases, set(range(0, len(cases), 2)))
    return {"policy": RULES, "cases": cases, "width": width, "even": even}
