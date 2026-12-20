"""Common schedules and certified minimax regret across clocks and signs."""

from collections import defaultdict
from functools import lru_cache
from itertools import combinations
import json
from math import factorial, prod
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter
from ..campaign24 import ARCHIVE
from ..twentyfour import phase as old, walsh
from ..twentyfour.phase import F, DEG, SIGNS, c, prev

D = 10**10


def reduced(row, t):
    # At sample zero both moments equal one exactly.
    return (0, sum(row), 0, 0) if not t else (t, *row) if any(row[1:]) else (0, *row)


def bounds(row, clocks):
    i, a, b, d = row
    base = a * clocks["scale"]
    return [
        base + sum(k * w[t ^ (k < 0)] for k, w in zip((b, d), clocks["K"][i][1:3]))
        for t in (0, 1)
    ]


def maximum(rows, clocks, sign=1):
    keys = list(dict.fromkeys(rows))
    by = {r: bounds(r, clocks) for r in keys}
    k = max(keys, key=lambda r: sign * by[r][0])
    assert all(
        r == k or (by[k][0] > by[r][1] if sign > 0 else by[k][1] < by[r][0])
        for r in keys
    )
    return dict(
        polynomial=k, interval=by[k], ties=[j for j, r in enumerate(rows) if r == k]
    )


def direct(t, order):
    flags, work, z = t
    dead = paid = 0
    row = [0] * 16
    for i in order:
        fresh = list(c.j.indices(work[i] & ~paid))
        for j, r in enumerate(z):
            if not dead >> j & 1:
                row[j % 16] += sum(r[k] for k in fresh)
        paid |= work[i]
        dead |= flags[i]
    assert sum(row) == c.direct(t, order)
    return row


def prefix(tie):
    n, _, *r = tie
    d = dict(zip(r[::2], r[1::2]))
    path = []
    s = 0
    while d[s].bit_count() == 1:
        path.append(d[s].bit_length() - 1)
        s |= d[s]
    # Every continuation is allowed at this precise state.
    assert n == factorial(14 - len(path))
    for v, m in d.items():
        if v & s == s:
            assert m == (16383 ^ v)
    return tuple(path)


def controls(data):
    @lru_cache(None)
    def table(i):
        _, _, *r = data["ties"][i]
        return dict(zip(r[::2], r[1::2]))

    @lru_cache(None)
    def count(ids):
        @lru_cache(None)
        def walk(s):
            if s == 16383:
                return 1
            q = 16383
            for i in ids:
                q &= table(i).get(s, 0)
            return sum(walk(s | 1 << j) for j in c.j.indices(q))

        return walk(0)

    ret = {}
    for k, item in data["tests"].items():
        pts = [(F(x, d), F(y, d)) for d, x, y in item["vertices"]]
        faces = [[pts[q] for q in r[0]] for r in item["faces"]]
        curve = old.on_curve(faces, [r[-1] for r in item["faces"]])
        assert json.loads(json.dumps(curve)) == item["curve"]
        hits = {}
        for i, (_, ties, common, g, d) in enumerate(item["faces"]):
            n = count(tuple(sorted(set(ties[1:]))))
            assert bool(n) == bool(common)
            hits[i] = n
        ret[k] = dict(
            curve=[[r[0], *[hits[i] for i in r[1::2]]] for r in curve],
            samples=[hits[i] for i in item["samples"]],
        )
    return ret


def conflict(labels, walsh=False):
    # Classes of identical optimizer sets. A minimal conflict takes one
    # member from each listed class, with no repeated class.
    classes = defaultdict(list)
    for i, x in enumerate(labels):
        classes[x].append(i)
    keys = list(classes)
    if walsh:
        limits = []
        for k in range(1, len(keys) + 1):
            for ids in combinations(range(len(keys)), k):
                if any(set(q) <= set(ids) for q in limits):
                    continue
                common = -1
                for j in ids:
                    common &= keys[j]
                if not common:
                    limits.append(ids)
        keep = max(sum(len(classes[v]) for v in keys if v >> j & 1) for j in range(12))
    else:
        # Distinct prefixes here cannot both be extended.
        limits = list(combinations(range(len(keys)), 2))
        assert all(
            p[: len(q)] != q and q[: len(p)] != p for p, q in combinations(keys, 2)
        )
        keep = max(map(len, classes.values()))
    first = min(([classes[keys[i]][0] for i in ids] for ids in limits), default=[])
    total = sum(prod(len(classes[keys[i]]) for i in ids) for ids in limits)
    return dict(
        classes=list(classes.items()),
        incompatible=limits,
        number=total,
        first=first,
        keep=keep,
    )


def query(scenarios, clocks, windows, ranges):
    with TemporaryDirectory(prefix="xxv-math-") as tmp:
        exe = old.build(tmp, "phase", Path(__file__).parent)
        panel = Path(tmp) / "queries"
        total = max(sum(map(sum, z)) for flags, work, z in windows)
        with panel.open("w") as out:
            for flags, work, z in windows:
                print(*flags, file=out)
                cols = []
                for i in range(16):
                    masks = [
                        sum(((a >> (i + 16 * j)) & 1) << j for j in range(3))
                        for a in flags
                    ]
                    cols.append(prev.p.prices_from_groups((masks, work, z[i::16])))
                for s in range(1 << 14):
                    for j in range(14):
                        if not s >> j & 1:
                            print(*(x[j][s] for x in cols), file=out)
            print(len(scenarios), total * 18, file=out)
            for step, t, w, _, _ in scenarios:
                r = clocks["K"][t]
                moment = [
                    D,
                    r[1][0] * D // clocks["scale"],
                    r[2][0] * D // clocks["scale"],
                ]
                if not t:
                    assert moment == [D, D, D]
                assert all(0 <= idx <= D for idx in moment)
                assert all(v[1] - v[0] <= 1 for v in r[1:3])
                print(step, *(v * moment[DEG[k]] for k, v in enumerate(w)), file=out)
            for a, b in ranges:
                print(a, b, file=out)
        with panel.open() as raw:
            lines = check_output([exe], stdin=raw, text=True).splitlines()
    out = []
    for line in lines:
        k, *row = map(int, line.split())
        if k == -1:
            a, b, opt, n = row
            candidates = []
        elif k == -2:
            visits, m = row
            assert m == len(candidates)
            out.append((a, b, opt, n, visits, candidates))
        else:
            assert len(row) == k + 1
            candidates.append(row)
    return total * 18, out


def jones(data, clocks):
    q, v = c.population(23023, 16)
    windows = [c.intervene(c.batch(q + v), 3, step) for step in range(2)]
    scenarios = []
    pairs = []
    for key, panel in data.items():
        step = int(key)
        for tag, test in panel["tests"].items():
            a, b = map(int, tag.split("/"))
            pairs.append([step, a, b])
            for t, idx in enumerate(test["samples"]):
                for sig, s in zip(SIGNS, test["faces"][idx][1][1:]):
                    tie = panel["ties"][s]
                    order = panel["orders"][tie[1]]
                    opt = direct(windows[step], order)
                    assert opt == panel["charges"][tie[1]]
                    w = prev.weight(a, b, *sig)
                    scenarios.append((step, t, w, old.plane(w, opt), prefix(tie)))
    ranges = [(28 * i, 28 * (i + 1)) for i in range(5)] + [(0, 112), (0, 140)]
    band, reply = query(scenarios, clocks, windows, ranges)
    result = []
    assert [(a, b) for a, b, *_ in reply] == ranges
    for a, b, opt, n, visits, candidates in reply:
        # Every prefix stopped by the oracle has reached an order-
        # independent suffix for every window used in this family.
        assert len(candidates) == 1
        path, score = candidates[0][:-1], candidates[0][-1]
        assert score == opt
        order = path + sorted(set(range(14)) - set(path))
        charges = []
        for step, t in enumerate(windows):
            if step in {s[0] for s in scenarios[a:b]}:
                flags = t[0]
                assert all(
                    any(flags[i] >> k & 1 for i in path)
                    or not any(x >> k & 1 for x in flags)
                    for k in range(48)
                )
            charges.append(direct(t, order))
        loss = [
            reduced(old.sub(old.plane(w, charges[j]), reference), t)
            for j, t, w, reference, h in scenarios[a:b]
        ]
        exact = maximum(loss, clocks)
        lo, hi = exact["interval"]
        assert (
            (opt - band) * clocks["scale"]
            <= D * lo
            <= D * hi
            <= (opt + band) * clocks["scale"]
        )
        result.append(
            dict(
                window=[a, b],
                prefix=path,
                order=order,
                count=factorial(14 - len(path)),
                loss=loss,
                visits=[n, visits],
                rounded=score,
                regret=exact,
                conflicts=conflict([r[-1] for r in scenarios[a:b]]),
            )
        )
    return dict(
        pairs=pairs,
        scale=D,
        band=band,
        solutions=result,
        controls={key: controls(panel) for key, panel in data.items()},
    )


def group(impulses, clocks):
    # Return every optimizer for each sample, then minimize the maximum
    # loss. Duplicate labels remain separate for the orientation control.
    losses = []
    labels = []
    for t, planes in impulses:
        costs = [reduced(q, t) for q in planes]
        m = maximum(costs, clocks, -1)["ties"]
        labels.append(sum(1 << j for j in m))
        losses.append([reduced(old.sub(r, planes[m[0]]), t) for r in planes])
    worst = [maximum(r, clocks) for r in zip(*losses)]
    minim = maximum([row["polynomial"] for row in worst], clocks, -1)
    return dict(
        regret=minim, worst=worst, conflicts=conflict(labels, True), masks=labels
    )


def programs(data, clocks):
    controls = json.loads((old.ARCHIVE / "phase.json").read_text())["walsh"]
    rows = [
        [key, b, prev.program(record, b, False)]
        for program in (prev.circuits(), walsh.circuits())
        for key, record in program.items()
        for b in (0, 8)
    ]
    assert rows[:6] == controls["programs"]
    # The parent is strictly dominated even when both higher moments
    # vanish. Its other changing labels cannot affect the envelope.
    skip = {i for i, (k, b, r) in enumerate(rows) if k == "parent"}
    assert all(
        all(a >= b for a, b in zip(rows[j][2], rows[-1][2]))
        and rows[j][2][0] > rows[-1][2][0]
        for j in skip
    )
    lookup = [j for j in range(len(rows)) if j not in skip]
    oracle = old.walsh_oracle([rows[j] for j in lookup])

    def ask(w, pt):
        plane, mask, p = oracle(w, pt)
        return plane, sum(1 << j for i, j in enumerate(lookup) if mask >> i & 1), p

    panels = {}
    pairs = []
    allcases = []
    for key, rec in data.items():
        a, b = map(int, key.split("/"))
        legacy = old.evaluate(a, b, old.walsh_oracle(rows[:6]), clocks)
        assert all(json.loads(json.dumps(v)) == rec[k] for k, v in legacy.items())
        new = old.evaluate(a, b, ask, clocks)
        panels[key] = new
        for i, j in rec["pairs"]:
            pairs.append([i, j])
            assert (i & 9, j & 9) == (a, b)
            cases = []
            for t, face in enumerate(new["samples"]):
                for h, sign in enumerate(SIGNS):
                    w = prev.weight(i, j, *sign)
                    planes = [old.plane(w, r) for k, swap, r in rows]
                    cases.append((t, planes))
            allcases.extend(cases)

    def family(n):
        tables = []
        pool = []
        for i in range(len(pairs)):
            tests = [(t, r[:n]) for t, r in allcases[28 * i : 28 * (i + 1)]]
            item = group(tests, clocks)
            p, q = pairs[i]
            key = f"{p & 9}/{q & 9}"
            panel = (data if n == 6 else panels)[key]
            assert item["masks"] == [
                j for x in panel["samples"] for j in panel["faces"][x][1][1:]
            ]
            pool.extend(tests)
            tables.append(item)
        return dict(per_pair=tables, pooled=group(pool, clocks))

    return dict(
        pairs=pairs,
        bank=rows,
        legacy=family(6),
        extended=family(12),
        deterministic=panels,
    )


def run(times, inputs):
    phase = json.loads((ARCHIVE / "phase.json").read_text())
    clocks = json.loads((inputs / "clocks.json").read_text())
    start = perf_counter()
    a = jones(phase["jones"], clocks)
    times["jones"] = perf_counter() - start
    start = perf_counter()
    b = programs(phase["walsh"], clocks)
    times["programs"] = perf_counter() - start
    return dict(
        signs=SIGNS, times=clocks["times"], scale=clocks["scale"], jones=a, walsh=b
    )
