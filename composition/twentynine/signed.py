"""Physical count faults, coefficient retention and terminal actions."""

from collections import Counter
from functools import cache

from ..twentyeight import jets
from ..twentyeight import marks as m
from ..twentyeight import witness as w
from .common import old


def price(trial, words):
    states, digit = trial[0][:2]
    it = iter(words)

    def visit(s, p):
        v = next(it)
        if v == -3:
            return visit(s, p)
        if v == 0:
            assert p < 2 and any(s & ~g == 0 for g in trial[p][2])
            return [(0, 0)] * 5
        if v == -2:
            assert p == 2 and any(s & ~g == 0 for g in trial[3][2])
            groups = [visit(s, b) for b in (0, 1)]
        else:
            c = Counter()
            for j, x in enumerate(states):
                if s >> j & 1:
                    c[(v & x).bit_count()] |= 1 << j
            groups = [visit(c[k], p) for k in sorted(c)]
        out = []
        for fee in range(5):
            cold = max(q[fee][0] for q in groups)
            warm = max(q[fee][1] for q in groups)
            if v == -2:
                out.append((cold, warm))
            else:
                live = 1 + warm
                miss = fee + live if v & digit else cold
                out.append((v.bit_count() + miss, v.bit_count() + min(miss, live)))
        return out

    result = visit((1 << len(states)) - 1, 2)
    assert next(it, None) is None
    return [w for c, w in result]


def index(goals):
    @cache
    def cover(s):
        if not s:
            return ()
        i = s & -s
        return min(((j, *cover(s & ~g)) for j, g in enumerate(goals) if i & g), key=len)

    return cover


def fault(trial, probe):
    states, _, goals = trial[3]
    cover = index(goals)
    full = (1 << len(states)) - 1
    rows = []
    for a in range(probe.bit_count() + 1):
        honest = sum(
            1 << j for j, x in enumerate(states) if (x & probe).bit_count() == a
        )
        wrong = full ^ honest
        assert honest | wrong == full
        rows.append(
            [
                a,
                honest,
                len(cover(honest)),
                len(cover(wrong)),
                len(cover(honest | wrong)),
            ]
        )
    return [probe, cover(full), rows]


def terminal(trial, obs, entry):
    j = entry["j"]
    order = sorted(range(2), key=lambda t: w.terminal_reference(*entry["before"][t], j))
    ends = [[tuple(x) for x in entry["after"][t]] for t in order]
    assert [jets.first(ends, j, p) for p in (2, 3)] == [
        [z["late"][0], z["late"][1]] for z in entry["check"]
    ]
    pts = [(d, jets.raw(x, j, 2)) for d, row in enumerate(ends) for x in row]
    assert [[v[2] % 2 for _, v in pts[k : k + 3]] for k in (0, 3)] == obs
    result = []
    for bit in (0, 1):
        states, digit, goals = trial[bit]
        n = len(states) // 2
        assert all(bool(x & digit) == (i >= n) for i, x in enumerate(states))
        required = [
            i
            for i in range(n)
            if not any(g >> i & 1 and g >> (i + n) & 1 for g in goals)
        ]

        @cache
        def depth(s, a, b):
            if len({pts[t][0] for t in s}) <= 1:
                return 0
            choices = []
            for col, k in [(1, a), (2, b)]:
                if k >= 8:
                    continue
                parts = [
                    tuple(t for t in s if (pts[t][1][col] >> k) & 1 == r)
                    for r in (0, 1)
                ]
                choices.append(
                    1 + max(depth(v, a + (col == 1), b + (col == 2)) for v in parts)
                )
            return min(choices, default=99)

        subset = tuple(i for i, (_, v) in enumerate(pts) if v[2] % 2 == bit)
        cost = depth(subset, 0, 1)
        assert cost < 99
        result.append([len(required), n, cost, cost if required else 0])
    return result


def run(times, inputs):
    panel = old("marks")
    refs, trials = m.prepare()
    reports = []
    for trial, report in zip(trials, panel["reports"], strict=True):
        paths = [
            (j, k + 1, r)
            for j in [0, 3]
            for k, r in enumerate(report["panels"][j]["paths"])
            if r
        ]
        programs = []
        for j, k, (stats, words) in paths:
            check, _ = m.audit(trial, 2, int(j == 3), words)
            assert check == stats and stats[1] <= 2
            prices = price(trial, words)
            programs.append([j, k, stats[0], stats[2], prices])
        best = []
        for d in sorted({p[2] for p in programs}):
            best.append(
                [
                    d,
                    *[
                        min((r[h], j, k) for j, k, n, fee, r in programs if n <= d)
                        for h in range(5)
                    ],
                ]
            )
        probes = sorted(
            {
                w
                for j, k, (_, words) in paths
                for w in [next((x for x in words if x != -3), 0)]
                if w > 0
            }
        )
        reports.append(
            dict(programs=programs, best=best, faults=[fault(trial, w) for w in probes])
        )
    jets0 = old("jets")
    choices = {i: jets0["choices"][k] for i, k, _ in jets0["cases"]}
    rows = []
    for t, (left, right) in refs:
        i, _, _, obs, *_ = left
        rows.append([i, t, terminal(trials[t], obs, choices[i])])
    return dict(rows=rows, reports=reports)
