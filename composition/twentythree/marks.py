"""One tree for the price and compatible signed answers after protection edits."""

import json
from collections import Counter
from functools import cache
from time import perf_counter

from ..campaign22 import ARCHIVE as PRIOR
from ..geometry import evaluate, indices
from ..lift import coefficients, lift
from ..panels import bits


def outcomes(panel, record):
    """For every mandatory mask and every hidden recipe, admissible outputs."""
    costs, labels, masks = record["cost"], panel["labels"], panel["masks"]
    valid = sum(1 << i for i, v in enumerate(record["valid"]) if v)
    must = sum(1 << j for j, v in enumerate(labels) if v.bit_count() % 2)
    edits = [must] + [must ^ (1 << j) for j in range(len(labels))]
    fail = 1 << len(masks)
    by_label = [sum(1 << i for i, v in enumerate(masks) if v >> j & 1) for j in range(len(labels))]

    @cache
    def answer(required):
        choices = valid
        for j in indices(required):
            choices &= by_label[j]
        if not choices:
            return (1, fail, fail)
        price = min(costs[i] for i in indices(choices))
        return 1 << (price + 1), choices, sum(1 << i for i in indices(choices) if costs[i] == price)

    return [[answer(required & state) for state in masks] for required in edits]


def optimize(ids, masks, asks, tasks):
    """Minimax depth and simultaneous stopping times. Tasks may span many edits."""

    @cache
    def stop(states):
        p = a = opt = True
        first, *rest = states
        for t in tasks:
            price, feasible, best = t[first]
            for i in rest:
                price &= t[i][0]
                feasible &= t[i][1]
                best &= t[i][2]
            p &= bool(price)
            a &= bool(feasible)
            opt &= bool(best)
            if not (p or a or opt):
                break
        return p, a, p and a, opt

    @cache
    def split(states):
        options = {}
        for j in asks:
            left = tuple(i for i in states if not masks[i] >> j & 1)
            if not left or len(left) == len(states):
                continue
            right = tuple(i for i in states if masks[i] >> j & 1)
            options.setdefault((left, right), j)
        return tuple((j, l, r) for (l, r), j in options.items())

    @cache
    def best(states, goal):
        if stop(states)[goal]:
            return 0, -1
        return min((1 + max(best(x, goal)[0], best(y, goal)[0]), j) for j, x, y in split(states))

    @cache
    def deadlines(states, p, a):
        x, y, *_ = stop(states)
        if x and y:
            return -1
        if best(states, 0)[0] > max(0, p) or best(states, 1)[0] > max(0, a):
            return None
        for j, l, r in split(states):
            if all(deadlines(t, p - 1, a - 1) is not None for t in (l, r)):
                return j
        return None

    depths = tuple(best(ids, k)[0] for k in range(4))
    p, a, joint, opt = depths
    assert max(p, a) <= joint <= opt
    compatible = deadlines(ids, p, a) is not None
    if compatible:
        assert joint == max(p, a)

    def verify(states, k, depth, track):
        if k == 4:
            j = deadlines(states, p - depth, a - depth)
            assert j is not None
            if depth >= p:
                assert stop(states)[0]
            if depth >= a:
                assert stop(states)[1]
        else:
            assert depth <= depths[k]
            j = best(states, k)[1]
        if j == -1:
            for task in tasks:
                for g in ((0,), (1,), (0, 1), (2,), (0, 1))[k]:
                    v = task[states[0]][g]
                    for i in states[1:]:
                        v &= task[i][g]
                    assert v and all(v & task[i][g] for i in states)
            return [-1, len(states)] if track else None
        _, left, right = next(row for row in split(states) if row[0] == j)
        l = verify(left, k, depth + 1, track)
        r = verify(right, k, depth + 1, track)
        return [j, l, r] if track else None

    trees = [verify(ids, k, 0, True) for k in range(4 + int(compatible))]
    return (*depths, int(compatible)), trees


def run(times, inputs):
    begin = perf_counter()
    data = json.loads((PRIOR / "marks.json").read_text())
    logs = []
    summaries = Counter()
    direct = Counter()
    for r in data["cases"]:
        shape, target = tuple(r["shape"]), bits(tuple(r["shape"]), r["t"])
        for i, recipe in enumerate(r["recipes"]):
            solution = lift(shape, recipe, target)
            assert evaluate(shape, recipe) == r["t"] and bool(solution) == r["valid"][i]
            if solution:
                assert coefficients(shape, solution) == target
            assert (
                sum(x.bit_count() for term in recipe for x in term)
                - 2 * r["rank"]
                - len({k for a, b, q in recipe for k in indices(q)})
                == r["cost"][i]
            )
        for j, panel in enumerate(r["panels"]):
            tasks = outcomes(panel, r)
            masks = panel["masks"]
            asks = [panel["labels"].index(x) for x in panel["order"]]
            known = sum(1 << b for b in asks)
            results = []
            examples = {}
            for side, n, control in panel["rows"]:
                ids = tuple(i for i, m in enumerate(masks) if m & ~known == side)
                assert len(ids) == n
                joint, trees = optimize(ids, masks, asks, tasks)
                modes = [optimize(ids, masks, asks, [t])[0] for t in tasks]
                assert [modes[0][q] for q in (0, 1, 3)] == [control[q] for q in (2, 3, 4)]
                upper = tuple(max(row[i] for row in modes) for i in range(4))
                assert all(joint[i] >= upper[i] for i in range(4))
                summaries[joint] += 1
                direct.update(modes)
                profile = [joint, upper]
                results.append([side, n, *profile])
                key = "clock" if not joint[4] else "gap" if joint[2] > upper[2] else "control"
                if key not in examples or n > examples[key][1]:
                    examples[key] = [side, n, *profile, trees, modes]
            logs.append(
                dict(
                    shape=shape,
                    t=r["t"],
                    recipes=r["count"],
                    menu=j,
                    rows=results,
                    examples=examples,
                )
            )
    times["search"] = perf_counter() - begin
    return dict(
        precommitted=sorted(summaries.items()), revealed=sorted(direct.items()), records=logs
    )
