"""Price fixed observation itineraries with a common continuation in each fibre."""

from collections import Counter, defaultdict
from functools import lru_cache
from heapq import heappop, heappush
from itertools import pairwise
from time import perf_counter

from .common import XXIII, XXIV, get
from .exchange import catalog, reading, signatures, spelling


def plus(x, y):
    return tuple(a + b for a, b in zip(x, y))


def below(x, y):
    return all(a <= b for a, b in zip(x, y))


def costs(v, w):
    return sum(v["charges"][e] for e in pairwise(w))


@lru_cache(None)
def pareto(root):
    # Costs of one *shared* future route, over all six possible placements.
    frames = catalog()[0, 2]
    adj = defaultdict(list)
    for u, v in frames[0]["charges"]:
        adj[u].append((v, tuple(g["charges"][u, v] for g in frames)))
    seen = [{} for _ in range(429)]
    todo = [(0, root, (0,) * 6, (root,))]
    while todo:
        d, u, charge, path = heappop(todo)
        if any(below(z, charge) for z in seen[u]):
            continue
        seen[u][charge] = path
        for v, fee in adj[u]:
            new = plus(fee, charge)
            heappush(todo, (sum(new), v, new, path + (v,)))
    for i, labels in enumerate(seen):
        assert labels
        for z, path in labels.items():
            assert z == tuple(costs(v, path) for v in frames)
            for j, fee in adj[i]:
                new = plus(z, fee)
                assert any(below(y, new) for y in seen[j])
    return seen


@lru_cache(None)
def options(u, n):
    allopts = []
    frames = catalog()[0, n]
    for v, table in enumerate(pareto(u)):
        for row, w in table.items():
            cost = plus(row, [n * r["rule"][v] for r in frames])
            allopts.append((sum(cost), cost, w))
    kept = {}
    for k, z, w in sorted(allopts):
        if not any(below(x, z) for x in kept):
            kept[z] = w
    return kept


def cells(features):
    parts = defaultdict(int)
    for i, a in enumerate(features):
        parts[a] |= 1 << i
    return tuple(sorted(parts.values()))


def combine(g, h):
    return tuple(sorted(v for i in g for j in h if (v := i & j)))


def store(menu, key, label, count=1):
    if key in menu:
        prev, first = menu[key]
        menu[key] = (prev + count, first)
    else:
        menu[key] = (count, label)


def cross(left, right):
    out = {}
    for (a, fee, u), (m, i) in left.items():
        for (b, g, v), (n, j) in right.items():
            store(out, (combine(a, b), plus(fee, g), u), (i, j), m * n)
    return out


def menus(frames, walks, boundary, perm):
    root = frames[0]["root"]
    old = []
    for j, catalogue in enumerate((walks, boundary)):
        menu = {}
        for i, raw in enumerate(catalogue):
            reading_ = tuple(raw[k] for k in perm)
            fee = tuple(x + 1 for x in reading_) if j == 0 else (1,) * 6
            store(menu, (cells(reading_), fee, root), (j, i))
        old.append(menu)
    single = {}
    for s in old:
        for key, (m, t) in s.items():
            store(single, key, t, m)
    out = {"none": {((63,), (0,) * 6, root): (1, None)}, "single": single, "pair": cross(*old)}
    words = sorted({w for v in frames for h, w in v["trips"] if len(w) > 1})
    fresh = [{}, {}]
    report = Counter()
    for i, w in enumerate(words):
        travel = tuple(costs(v, w) for v in frames)
        for channel in (0, 1):
            for tag in signatures():
                values = [reading(tag, spelling(frames[k], w, channel)) for k in perm]
                for order in range(2):
                    blocks = [v[9 * order : 9 * (order + 1)] for v in values]
                    for ix in range(-1, 9):
                        delivered = [sum(z) if ix == -1 else z[ix] for z in blocks]
                        classes = cells(delivered)
                        report[channel, order, int(ix == -1), len(classes)] += 1
                        label = (i, channel, tag, order, ix)
                        store(fresh[channel], (classes, plus(travel, (1,) * 6), w[-1]), label)
    for j, channel in enumerate(("mixed", "anchor")):
        out[channel] = fresh[j]
        out[channel + "_old"] = cross(fresh[j], single)
    return words, out, sorted(report.items())


def price(frames, n, menus):
    baseline = tuple(min(v["terms"]) for v in frames)

    @lru_cache(None)
    def common(S):
        return sorted(
            set.intersection(*(set(v["goals"]) for i, v in enumerate(frames) if S >> i & 1))
        )

    @lru_cache(None)
    def best(mask, u, meter, fixed):
        active = [i for i in range(6) if mask >> i & 1]
        if fixed:
            rows = (
                (tuple(z[i] + n * frames[i]["rule"][v] for i in range(6)), w)
                for v in common(mask)
                for z, w in pareto(u)[v].items()
            )
        else:
            rows = options(u, n).items()
        return min((max(meter[i] + z[i] for i in active), w) for z, w in rows)

    results = {}
    for mode, candidates in menus.items():
        opt = [None] * 5
        ties = [0] * 5
        examples = [None] * 5
        valid = Counter()
        for (groups, meter, u), (count, label) in candidates.items():
            ok = all(common(S) for S in groups)
            if ok:
                valid[len(groups)] += count
            for index in range(5):
                if index in (0, 1, 3) and not ok:
                    continue
                if index:
                    adjusted = meter if index < 3 else tuple(x - y for x, y in zip(meter, baseline))
                    plans = [best(S, u, adjusted, index in (1, 3)) for S in groups]
                    score = max(x for x, w in plans)
                else:
                    score = max(meter)
                    plans = [common(S) for S in groups]
                if opt[index] is None or score < opt[index]:
                    opt[index] = score
                    ties[index] = 0
                    examples[index] = [label, groups, meter, u, plans]
                if opt[index] == score:
                    ties[index] += count
        results[mode] = dict(
            total=sum(m for m, t in candidates.values()),
            classes=len(candidates),
            valid=sorted(valid.items()),
            minima=opt,
            ties=ties,
            witness=examples,
        )
    return results


def run(times, inputs):
    started = perf_counter()
    grid = get("grid", XXIV)["rows"]
    masks = [g["mask"] for g in grid]
    perm = [masks.index(sum(1 << (-i % 4) for i in range(4) if m >> i & 1)) for m in masks]
    mirror = get("paths", XXIII)["geometry"]["mirror"]
    prior = {tuple(r["cells"]): r for r in get("paths", XXIV)["grid"]}
    walks = list(zip(*(prior[tuple(g["sites"])]["walks"] for g in grid)))
    boundary = list(zip(*(g["values"] for g in grid)))
    previous = get("paths")
    for n in (2, 4, 5):
        a, b = catalog()[0, n], catalog()[1, n]
        for i, v in enumerate(a):
            rv = b[perm[i]]
            assert {mirror[x] for x in v["goals"]} == set(rv["goals"])
            for (x, y), z in v["charges"].items():
                assert rv["charges"][mirror[x], mirror[y]] == z
                assert rv["labels"][mirror[x], mirror[y]][0] == -v["labels"][x, y][0]
    times["geometry"] = perf_counter() - started
    out = []
    ends = set()
    for (side, n), frames in sorted(catalog().items()):
        started = perf_counter()
        answers = []
        for mirrored, ids in enumerate((range(6), perm)):
            before = previous["mirrored" if mirrored else "roots"][side]
            ref = next(x for x in before["frames"] if x["start"] == n)
            words, candidates, stats = menus(frames, walks, boundary, ids)
            estimates = price(frames, n, candidates)
            pair = estimates["pair"]
            assert dict(pair["valid"])[6] == 320 and pair["total"] == 3584
            assert {str(i): j for i, j in pair["valid"]} == ref["reads"]["pairs"]
            assert (
                min(
                    estimates[k]["minima"][0]
                    for k in ("none", "single", "pair")
                    if estimates[k]["minima"][0] is not None
                )
                == ref["minimum"]
            )
            if n == 4:
                assert estimates["single"]["minima"][0] == 1
            answers.append(dict(readings=stats, choices=estimates))
        ends.update(w[-1] for w in words)
        # A nonempty return before a further tight trip is already
        # dearer than an identifying test on every placement.
        cheapest = min(costs(v, w) for w in words for v in frames if w[-1] == w[0])
        assert cheapest > ref["reads"]["identify"][2] == 10
        out.append(
            dict(
                root=frames[0]["root"],
                n=n,
                itineraries=words,
                answers=answers,
                return_floor=cheapest,
            )
        )
        times[f"{side}_{n}"] = perf_counter() - started
    evidence = [
        [
            u,
            sum(map(len, pareto(u))),
            max(map(len, pareto(u))),
            *[len(options(u, n)) for n in (2, 4, 5)],
        ]
        for u in sorted(ends)
    ]
    return dict(records=out, fronts=evidence, mirror=perm)
