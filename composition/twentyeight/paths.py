"""One purchased character coordinate, adaptive traversal and common continuations."""

import json
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import chain
from time import perf_counter

from ..twentyseven import paths as old
from .common import XXIV, get

HORIZONS = (2, 4, 5)
ZERO = (0,) * 6
UNIT = (1,) * 6
ALL = 63
INF = 10**9
CATEGORIES = ("stop", "local", "complete", "fresh")


def add(bank, key, value, count=1):
    if key in bank:
        old_count, w = bank[key]
        bank[key] = old_count + count, w
    else:
        bank[key] = count, value


def legacy(perm):
    grid = get("grid", XXIV)["rows"]
    prior = {tuple(r["cells"]): r for r in get("paths", XXIV)["grid"]}
    walks = list(zip(*(prior[tuple(g["sites"])]["walks"] for g in grid)))
    boundary = list(zip(*(g["values"] for g in grid)))
    menu = {}
    for v, rows in enumerate((walks, boundary)):
        for i, col in enumerate(rows):
            reply = tuple(col[k] for k in perm)
            fee = old.plus(UNIT, reply) if not v else UNIT
            add(menu, (old.cells(reply), fee), (v, i, reply))
    return menu


@lru_cache(None)
def readings(side, w, perm):
    frames = old.catalog()[side, 2]
    packed = {}
    # Charge all 180 choices. Aggregate observations are controls only.
    for ch in (0, 1):
        for tag in old.signatures():
            raw = [old.reading(tag, old.spelling(frames[k], w, ch)) for k in perm]
            for i, data in enumerate(zip(*raw)):
                add(packed, old.cells(data), (ch, tag, i // 9, i % 9, data))
    assert sum(c for c, l in packed.values()) == 180
    return packed


def meter(frames, w):
    return tuple(old.costs(v, w) for v in frames)


def words(side, n):
    return sorted(
        {w for v in old.catalog()[side, n] for h, w in v["trips"] if len(w) > 1}
    )


@lru_cache(None)
def continuation(side, n, S, u, paid):
    frames = old.catalog()[side, n]
    active = [j for j in range(6) if S >> j & 1]
    reference = [min(v["terms"]) for v in frames]
    common = set.intersection(*(set(frames[j]["goals"]) for j in active))
    fixed = [
        (old.plus(row, [n * z["rule"][y] for z in frames]), route)
        for y in sorted(common)
        for row, route in old.pareto(u)[y].items()
    ]
    free = old.options(u, n)
    values = [(max(paid[j] for j in active), sorted(common)) if common else (INF, None)]
    for regret in (False, True):
        for eligible in (fixed, free.items()):
            best = min(
                (
                    (
                        max(
                            paid[j] + charge[j] - (reference[j] if regret else 0)
                            for j in active
                        ),
                        route,
                    )
                    for charge, route in eligible
                ),
                default=(INF, None),
            )
            values.append(best)
    return values


def price(side, n, perm):
    horizon = words(side, n)
    frames = old.catalog()[side, n]
    root = frames[0]["root"]
    controls = legacy(perm)
    complete = defaultdict(set)
    for frame in frames:
        for h, w in frame["trips"]:
            if h or len(w) == 1:
                continue
            for g, r in frame["trips"]:
                if not g and r[-1] == w[-1]:
                    stitched = w + r[-2::-1]
                    assert stitched in horizon
                    complete[w].add(stitched)

    @lru_cache(None)
    def fresh(u):
        out = {}
        for cost, path in old.pareto(u)[root].items():
            assert cost == meter(frames, path)
            for w in horizon:
                fee = old.plus(old.plus(cost, UNIT), meter(frames, w))
                for cells, (count, info) in readings(side, w, perm).items():
                    add(out, (cells, fee, w[-1]), (path, w, info), count)
        return out

    def acquire(w):
        u = w[-1]
        new = {}
        for v in sorted(complete[w]):
            fee = old.plus(UNIT, meter(frames, v[len(w) - 1 :]))
            for cells, (count, info) in readings(side, v, perm).items():
                add(new, (cells, fee, root), (v, info), count)
        return [
            {((ALL,), ZERO, u): (1, None)},
            {(cells, fee, u): entry for (cells, fee), entry in controls.items()},
            new,
            fresh(u),
        ]

    return acquire


def outcomes(side, n, meter, first, choices):
    # Return the worst whole-route bill for every second choice,
    # and its restriction to each possible observed answer.
    tables = [[], *([] for _ in first)]
    for mode, candidates in enumerate(choices):
        for (split, extra, v), (multi, label) in candidates.items():
            total = old.plus(meter, extra)
            plans = []
            for j, cell in enumerate(first):
                children = [q for y in split if (q := y & cell)]
                bounds = [continuation(side, n, z, v, total) for z in children]
                scores = tuple(max(r[i][0] for r in bounds) for i in range(5))
                record = (
                    mode,
                    multi,
                    scores,
                    (label, split, extra, v, children, bounds),
                )
                tables[1 + j].append(record)
                plans.append(record)
            combined = tuple(max(r[2][i] for r in plans) for i in range(5))
            tables[0].append((mode, multi, combined, [r[3] for r in plans]))
    return tables


def family(tables, parts, allowed, adaptive):
    vals = tables[1:] if adaptive else tables[:1]
    groups = [tuple(z for z in row if z[0] in allowed) for row in vals]
    result = []
    for i in range(5):
        prices = []
        witness = []
        worst = 0
        for g in groups:
            if not g:
                worst = INF
                break
            low = min(g, key=lambda r: r[2][i])
            value = low[2][i]
            if value == INF:
                worst = INF
                break
            worst = max(value, worst)
            prices.append(value)
            block = [low[3]] if adaptive else low[3]
            witness.extend(
                (CATEGORIES[low[0]], v[:5], [b[i] for b in v[5]]) for v in block
            )
        if worst == INF:
            result.append(None)
            continue
        ways = 1
        for g in groups:
            ways *= sum(r[1] for r in g if r[2][i] <= worst)
        assert len(witness) == len(parts)
        result.append((worst, ways, witness))
    return result


def choose(pool):
    minima = []
    ties = []
    examples = []
    for i in range(5):
        candidates = [
            (v[i][0], count * v[i][1], (x, v[i][2])) for x, count, v in pool if v[i]
        ]
        if not candidates:
            minima.append(None)
            ties.append(0)
            examples.append(None)
            continue
        best = min(r[0] for r in candidates)
        minima.append(best)
        ties.append(sum(c for b, c, x in candidates if b == best))
        examples.append(next(x for b, c, x in candidates if b == best))
    return {"minima": minima, "ties": ties, "witness": examples}


def study(side, perm):
    frames = old.catalog()[side, 2]
    for v, other in zip(frames, old.catalog()[0, 2]):
        assert v["rule"] == other["rule"] and v["charges"] == other["charges"]
    options = {n: price(side, n, perm) for n in HORIZONS}
    words_by = {n: words(side, n) for n in HORIZONS}
    all_words = sorted(set(chain.from_iterable(words_by.values())))
    versions = {
        "single": ((0,), False),
        "fixed_pair": ((2, 3), False),
        "adaptive_pair": ((2, 3), True),
        "adaptive_travel": ((0, 2, 3), True),
        "fixed_old": ((1,), False),
        "adaptive_old": ((0, 1), True),
        "fixed": ((0, 1, 2, 3), False),
        "adaptive": ((0, 1, 2, 3), True),
    }
    report = defaultdict(list)
    hidden = defaultdict(list)
    advance = defaultdict(list)
    threshold = []
    edges = old.cells([tuple(sorted(frames[i]["labels"].items())) for i in perm])
    refined = (63,)
    summary = Counter()
    for w in all_words:
        meter_ = old.plus(UNIT, meter(frames, w))
        second = {n: factory(w) for n, factory in options.items()}
        for classes, (count, info) in readings(side, w, perm).items():
            label = w, meter_, classes, info
            if w in words_by[5]:
                refined = old.combine(refined, classes)
                for cut in sorted(set(meter_))[:-1]:
                    split = old.combine(classes, old.cells([z <= cut for z in meter_]))
                    fee = old.plus(UNIT, meter_)
                    extra = outcomes(side, 5, fee, split, second[5][:1])
                    threshold.append(
                        ((label, cut), count, family(extra, split, (0,), False))
                    )
            answers = defaultdict(list)
            for n in HORIZONS:
                table = outcomes(side, n, meter_, classes, second[n])
                for name, (modes, adaptive) in versions.items():
                    z = family(table, classes, modes, adaptive)
                    if w in words_by[n]:
                        report[n, name].append((label, count, z))
                    if name in ("adaptive", "fixed", "adaptive_travel"):
                        answers[name].append(z)
                        advance[n, name].append((label, count, z))
                    if n == 5 and w in words_by[5]:
                        summary[name, bool(z[0])] += count
            for name, all_rows in answers.items():
                res = []
                for outcomes_ in zip(*all_rows):
                    if any(z is None for z in outcomes_):
                        res.append(None)
                        continue
                    res.append(
                        (max(z[0] for z in outcomes_), 1, [z[2] for z in outcomes_])
                    )
                hidden[name].append((label, count, res))
    records = [{k: choose(report[n, k]) for k in versions} for n in HORIZONS]
    future = {}
    for name, pool in hidden.items():
        best = choose(pool)
        beforehand = []
        for i in range(5):
            cost = [r[name]["minima"][i] for r in records]
            beforehand.append(max(cost) if None not in cost else None)
        public = [choose(advance[n, name]) for n in HORIZONS]
        same = []
        for i, v in enumerate(best["minima"]):
            a = [r["minima"][i] for r in public]
            z = max(a) if None not in a else None
            assert v is None or z is not None and z <= v
            same.append(z)
        future[name] = {
            "hidden": best,
            "advance": beforehand,
            "same_menu": same,
            "each": public,
        }
    assert refined == edges == (12, 18, 33)
    refused = []
    for n in HORIZONS:
        for cell in edges:
            goals = [
                set(v["goals"])
                for j, v in enumerate(old.catalog()[side, n])
                if cell >> j & 1
            ]
            if not set.intersection(*goals):
                refused.append((n, cell))
    return {
        "rows": records,
        "uncertain": future,
        "edges": edges,
        "incompatible": refused,
        "threshold": choose(threshold),
        "words": [len(words_by[n]) for n in HORIZONS],
        "all": len(all_words),
        "valid": sorted(summary.items()),
    }


def run(times, inputs):
    started = perf_counter()
    before = get("paths")
    assert json.loads(json.dumps(old.run({}, inputs))) == before
    control = []
    for x in before["records"]:
        for r in x["answers"]:
            q = r["choices"]
            count = dict(q["pair"]["valid"])[6]
            assert count == 320
            if x["n"] == 4:
                assert (q["mixed"]["minima"][0], q["single"]["minima"][0]) == (88, 1)
            control.append(
                [x["root"], x["n"], count, q["mixed"]["minima"], q["single"]["minima"]]
            )
    times["XXVII"] = perf_counter() - started
    out = []
    for side in (0, 1):
        for perm in [range(6), before["mirror"]]:
            started = perf_counter()
            out.append(study(side, tuple(perm)))
            times[str(len(out))] = perf_counter() - started
    return {"controls": control, "mirror": before["mirror"], "rows": out}
