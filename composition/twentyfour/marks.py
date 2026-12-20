"""Two consecutive changes of protected marks, with early and late disclosure."""

import json
from collections import Counter
from functools import cache
from itertools import product
from time import perf_counter

from ..campaign22 import ARCHIVE
from ..geometry import evaluate, indices
from ..lift import coefficients, lift
from ..panels import bits
from .jets import smith


def divisors(terms):
    """Same signed rectangular factor matrices over both local rings."""
    out = []
    for columns in zip(*terms):
        axes = []
        for p in (2, 3):
            profile = smith(columns, p, 8)
            # At most 4 by 4, every nonzero minor has magnitude <=16.
            assert all(v == 8 or p**v <= 16 for v in profile)
            axes.append(profile)
        assert axes[0].count(8) == axes[1].count(8)
        out.append(axes)
    return out


def local_signs(r):
    shape = tuple(r["shape"])
    target = bits(shape, r["t"])
    stats = Counter()
    examples = []
    valid3 = []
    profiles = []
    for i, recipe in enumerate(r["recipes"]):
        assert evaluate(shape, recipe) == r["t"]
        weight = Counter(
            (a * shape[1] + b) * shape[2] + c
            for atom in recipe
            for a, b, c in product(*map(indices, atom))
        )
        # Every signing is congruent mod two. Mod three thus means mod six.
        changes = [j for j, n in weight.items() if n == 5 and target[j]]
        assert max(weight.values()) <= 5
        choices = []
        unsigned = [
            tuple(tuple((m >> j) & 1 for j in range(d)) for m, d in zip(t, shape)) for t in recipe
        ]
        before = divisors(unsigned)
        signed = None
        for s in range(1 << len(changes)):
            goal = list(target)
            for k in indices(s):
                goal[changes[k]] -= 6
            answer = lift(shape, recipe, tuple(goal))
            if answer is not None:
                exact = coefficients(shape, answer)
                assert exact == tuple(goal) and all((x - y) % 6 == 0 for x, y in zip(exact, target))
                choices.append(s)
                if s and not examples:
                    examples.append([i, s, changes, answer])
            if s == 0:
                assert bool(answer) == r["valid"][i]
                if answer:
                    signed = divisors(answer)
                    assert [x[0].count(0) for x in before] == [x[0].count(0) for x in signed]
        profiles.append([before, signed])
        stats["binary"] += 1
        stats["three_and_six"] += bool(choices)
        stats["exact"] += 0 in choices
        stats["changed"] += any(choices)
        valid3.append(bool(choices))
    return valid3, stats, examples, profiles


def options(panel, r, valid3):
    masks = panel["masks"]
    all_good = sum(1 << i for i, v in enumerate(r["valid"]) if v)
    good3 = sum(1 << i for i, v in enumerate(valid3) if v)
    full = (1 << len(masks)) - 1
    price = dict()
    for i, c in enumerate(r["cost"]):
        price[c] = price.get(c, 0) | (1 << i)
    labels = panel["labels"]
    rows = [sum(1 << i for i, v in enumerate(masks) if v >> j & 1) for j in range(len(labels))]
    fail = 1 << len(masks)

    @cache
    def optimum(v):
        if not v:
            return -1, fail
        for c in sorted(price):
            if v & price[c]:
                return c, v & price[c]
        raise AssertionError

    @cache
    def one(mask):
        pool = full
        for i in indices(mask):
            pool &= rows[i]
        p2, x = optimum(pool)
        p3, y = optimum(pool & good3)
        p, z = optimum(pool & all_good)
        assert p2 >= 0
        return (p, (pool & all_good) or fail, z), (p2, p3, p, int(not x & y), int(not y & z))

    base = sum(1 << i for i, x in enumerate(labels) if x.bit_count() % 2)
    return base, one


def family(ids, masks, asks, base, one, L):
    n = len(ids)
    full = (1 << n) - 1
    bits = [sum(1 << i for i, h in enumerate(ids) if masks[h] >> j & 1) for j in asks]
    local = Counter()

    @cache
    def task(tag):
        out = [one((base ^ tag) & masks[i]) for i in ids]
        local.update(z for v, z in out)
        return tuple(v for v, z in out)

    @cache
    def meet(t, S):
        a, b, c = t[(S & -S).bit_length() - 1]
        for j in indices(S & (S - 1)):
            p, g, w = t[j]
            a = a if p == a else -2
            b &= g
            c &= w
        return (a != -2, bool(b), a != -2 and bool(b), bool(c))

    @cache
    def children(S):
        return [(j, S & v, S & ~v) for j, v in zip(asks, bits) if S & v and S & ~v]

    @cache
    def solve(S, T, k):
        active = tuple(t for t in T if not meet(t, S)[k])
        if not active:
            return 0, -1
        best = (100, None)
        for j, left, r in children(S):
            a = solve(left, active, k)[0]
            if a + 1 >= best[0]:
                continue
            val = 1 + max(a, solve(r, active, k)[0])
            if val < best[0]:
                best = (val, j)
        assert best[0] < 100
        return best

    @cache
    def verify(S, T, k):
        cost, j = solve(S, T, k)
        if j == -1:
            for t in T:
                assert meet(t, S)[k]
            return -S
        _, left, right = next(row for row in children(S) if row[0] == j)
        # Re-evaluate the selected children against the full tasks.
        assert cost == 1 + max(solve(left, T, k)[0], solve(right, T, k)[0])
        return [j, verify(left, T, k), verify(right, T, k)]

    def test(T, track):
        row = tuple(solve(full, T, k)[0] for k in range(4))
        assert max(row[:2]) <= row[2] <= row[3]
        tree = verify(full, T, 2)
        return row, tree if track else None

    single = [1 << i for i in range(L)]
    histories = [(x, x ^ y) for x in single for y in single]
    tags = sorted({h for t in histories for h in t})
    all_tasks = tuple(dict.fromkeys(task(t) for t in tags))
    pre, tree = test(all_tasks, True)
    early = Counter()
    mid = []

    @cache
    def evaluate_pair(a, b):
        return test((a, b), False)[0]

    for x in single:
        partial = [x] + [x ^ y for y in single]
        mid.append(test(tuple(dict.fromkeys(task(v) for v in partial)), False)[0])
        for y in single:
            row = evaluate_pair(task(x), task(x ^ y))
            early[row] += 1
    best = tuple(max(r[j] for r in early) for j in range(4))
    middle = tuple(max(r[j] for r in mid) for j in range(4))
    assert all(a <= b <= c for a, b, c in zip(best, middle, pre))
    return (
        dict(
            pre=pre,
            mid=middle,
            early=best,
            unique=len(all_tasks),
            tree=tree,
            states=solve.cache_info().currsize,
        ),
        early,
        local,
    )


def run(times, inputs):
    begin = perf_counter()
    data = json.loads((ARCHIVE / "marks.json").read_text())
    signs = Counter()
    cases = []
    totals = Counter()
    edits, late, costs = Counter(), Counter(), Counter()
    matrices = []
    for r in data["cases"]:
        v3, counts, examples, profiles = local_signs(r)
        matrices.append([r["t"], profiles])
        signs.update(counts)
        for h, p in enumerate(r["panels"]):
            masks = p["masks"]
            L = len(p["labels"])
            asks = [p["labels"].index(x) for x in p["order"]]
            known = sum(1 << b for b in asks)
            base, one = options(p, r, v3)
            rows = []
            largest = {}
            for side, n, _ in p["rows"]:
                ids = tuple(i for i, v in enumerate(masks) if v & ~known == side)
                assert n == len(ids)
                row, e, c = family(ids, masks, asks, base, one, L)
                edits.update(e)
                costs.update(c)
                late[row["pre"]] += 1
                totals["families"] += 1
                totals["histories"] += L**2
                totals["undo"] += L
                totals["dp_states"] += row["states"]
                totals["early_gap"] += row["early"][2] < row["pre"][2]
                totals["partial_gap"] += row["mid"][2] < row["pre"][2]
                totals["early_mid"] += row["early"][2] < row["mid"][2]
                name = "gap" if row["early"][2] < row["pre"][2] else "plain"
                if name not in largest or largest[name][0] < n:
                    largest[name] = [n, side, ids, row["tree"]]
                rows.append([side, n, row["pre"], row["mid"], row["early"], row["unique"]])
            cases.append(
                dict(
                    t=r["t"],
                    menu=h,
                    recipes=r["count"],
                    L=L,
                    rows=rows,
                    examples=largest,
                    sign_controls=examples,
                )
            )
    times["search"] = perf_counter() - begin
    return dict(
        signs=signs,
        totals=totals,
        early=sorted(edits.items()),
        late=sorted(late.items()),
        cost_comparisons=sorted(costs.items()),
        cases=cases,
        matrices=matrices,
    )
