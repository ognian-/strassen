"""Physical schedules, decision messages and late receipt of the actual deadline."""

from collections import Counter
from functools import cache
from itertools import combinations, combinations_with_replacement, permutations

from ..fiftyeight.choicesgates import synchronous
from ..fortyseven.common import past


def greedy(prio, feasible):
    d = 0
    for i in prio:
        if any(m & (d | 1 << i) == d | 1 << i for m in feasible):
            d |= 1 << i
    return d


@cache
def orders(n):
    rows = list(permutations(range(n)))
    asks = {
        (a, b): sum(1 << j for j, p in enumerate(rows) if p.index(a) < p.index(b))
        for a, b in combinations(range(n), 2)
    }
    return rows, asks


@cache
def information(n, answers):
    order, asks = orders(n)
    groups = {}
    for j, t in enumerate(answers):
        groups[t] = groups.get(t, 0) | (1 << j)
    index = {p: j for j, p in enumerate(order)}
    must = {}
    for i, p in enumerate(order):
        for j in range(n - 1):
            u, v = p[j : j + 2]
            if u < v:
                q = p[:j] + (v, u) + p[j + 2 :]
                if answers[i] != answers[index[q]]:
                    must.setdefault((u, v), p)
    words = {}
    for i, p in enumerate(order):
        w = sum(1 << a for a, t in enumerate(must) if asks[t] >> i & 1)
        assert words.setdefault(w, answers[i]) == answers[i]
    classes = list(groups.values())

    @cache
    def value(options):
        return sum(bool(m & options) for m in classes)

    @cache
    def search(options, depth):
        count = value(options)
        if count <= 1:
            return ()
        if count > 2**depth:
            return None
        cand = []
        for t, mask in asks.items():
            r = mask & options
            if r and r != options:
                x, y = value(r), value(options ^ r)
                if max(x, y) <= 2 ** (depth - 1):
                    cand.append(
                        (
                            max(x, y),
                            x + y,
                            abs(options.bit_count() - 2 * r.bit_count()),
                            t,
                            r,
                        )
                    )
        for _, _, _, t, r in sorted(cand):
            left = search(r, depth - 1)
            if left is not None:
                right = search(options ^ r, depth - 1)
                if right is not None:
                    return t, left, right
        return None

    d = (len(groups) - 1).bit_length()
    best = d
    proof = search((1 << len(order)) - 1, best)
    while proof is None:
        best += 1
        proof = search((1 << len(order)) - 1, best)
    search.cache_clear()
    value.cache_clear()
    return {
        "outputs": len(groups),
        "bits": d,
        "comparisons": len(must),
        "adapt": best,
        "tree": proof,
        "witnesses": [[k, p] for k, p in sorted(must.items())],
    }


def purchase(A, stop=False):
    logs = synchronous(A)
    acts = sorted({i for run in logs for _, _, g in run for i in g})
    n = len(acts)
    rate = {}
    for live in (False, True):
        for depth in (1, 2):
            for limit in (1, 2):
                paths = {}
                for run in logs:
                    seen = 0
                    batches = []
                    for state, _, now in run:
                        if stop and batches:
                            paths[tuple(batches)] = (
                                sum(1 << acts.index(i) for i, _ in state if i in acts)
                                if live
                                else seen
                            )
                        if (
                            not now
                            or len(batches) == depth
                            or len(state) + len(now) > len(A) + limit
                        ):
                            break
                        batches.append(tuple(sorted(now)))
                        seen |= sum(1 << acts.index(i) for i in now)
                    if live:
                        seen = sum(1 << acts.index(i) for i, _ in state if i in acts)
                    if batches:
                        paths[tuple(batches)] = seen
                assert paths
                top = sorted(
                    {
                        v
                        for v in paths.values()
                        if not any(v != w and v & ~w == 0 for w in paths.values())
                    }
                )
                possible = {t: {u[0] for u, x in paths.items() if x == t} for t in top}
                choices = [greedy(p, top) for p in orders(n)[0]]
                assert set(choices) == set(top)
                rate[len(rate)] = (live, depth, limit, paths, possible, choices)
    return acts, rate


def subsets(k):
    for i in range(1, len(k) + 1):
        yield from combinations(k, i)


def menu(rate, queries):
    labels = list(zip(*(rate[j][5] for j in queries), strict=True))
    possible = {}
    for t in sorted(set(labels)):
        opt = set.intersection(
            *(rate[j][4][k] for j, k in zip(queries, t, strict=True))
        )
        if not opt:
            return None, [labels.index(t), t]
        possible[t] = opt
    bank = sorted(set.union(*possible.values()))
    first = next(
        p for p in subsets(bank) if all(not s.isdisjoint(p) for s in possible.values())
    )
    plans = []
    for t, s in possible.items():
        a = min(s.intersection(first))
        b = [
            min(path for path, y in rate[j][3].items() if path[0] == a and y == d)
            for j, d in zip(queries, t, strict=True)
        ]
        plans.append([t, b])
    return {"first": first, "contingent": plans}, None


def same_first(rate):
    # Sender knows order and query. Receiver sees the query after the batch.
    banks = [v[4] for v in rate.values()]
    batches = sorted(set.union(*(s for group in banks for s in group.values())))
    demands = [s for group in banks for s in group.values()]
    options = list(subsets(batches))

    def hit(cases):
        return next(v for v in options if all(not A.isdisjoint(v) for A in cases))

    first = hit(demands)
    by_order = Counter()
    for word in zip(*(v[5] for v in rate.values()), strict=True):
        by_order[len(hit([bank[x] for bank, x in zip(banks, word, strict=True)]))] += 1
    # Hall inequalities with repeated first actions. They are simultaneous
    # only in the capacities. The receiver can use a separate matching per query.
    need = {}
    for bank in banks:
        for nodes in subsets(sorted(bank)):
            options = tuple(sorted(set.union(*(bank[y] for y in nodes))))
            need[options] = max(need.get(options, 0), len(nodes))
    for k in range(len(first), sum(map(len, banks)) + 1):
        for slots in combinations_with_replacement(batches, k):
            if all(
                sum(x in options for x in slots) >= t for options, t in need.items()
            ):
                break
        else:
            continue
        break
    plans = []
    for i, bank in enumerate(banks):
        target = sorted(bank)
        chosen = next(
            pos
            for pos in permutations(range(k), len(target))
            if all(slots[j] in bank[x] for x, j in zip(target, pos, strict=True))
        )
        plans.append(
            [
                [
                    x,
                    j,
                    min(
                        path
                        for path, y in rate[i][3].items()
                        if y == x and path[0] == slots[j]
                    ),
                ]
                for x, j in zip(target, chosen, strict=True)
            ]
        )
    return {
        "first": first,
        "given_order": sorted(by_order.items()),
        "slots": slots,
        "plans": plans,
        "hall": sorted(need.items()),
    }


def pricing(n, rate):
    allq = list(rate)
    classes = {}
    profiles = []
    for k, item in rate.items():
        live, depth, limit, _, _, orders = item
        V = information(n, tuple(orders))
        choices, _ = menu(rate, (k,))
        profiles.append([live, depth, limit, V, choices])
    good = {}
    bad = {}
    for q in subsets(allq):
        pick, w = menu(rate, q)
        if w is not None:
            bad[q] = w
        else:
            good[q] = pick
    impossible = [
        [q, v]
        for q, v in bad.items()
        if all(q[:j] + q[j + 1 :] not in bad for j in range(len(q)))
    ]
    masks = {q: sum(1 << i for i in q) for q in good}
    selected = next(
        seq
        for size in range(1, 9)
        for seq in combinations(good, size)
        if sum(masks[q].bit_count() for q in seq) == 8
        and sum(masks[q] for q in seq) == 255
        and len(set.union(*(set(q) for q in seq))) == 8
    )
    for subset in (
        [0, 4],
        [1, 5],
        [2, 6],
        [3, 7],
        [0, 2],
        [4, 6],
        [1, 3],
        [5, 7],
        allq,
    ):
        q = tuple(subset)
        ans = tuple(zip(*(rate[j][5] for j in q), strict=True))
        classes[str(q)] = [information(n, ans), good.get(q)]
    return {
        "panels": profiles,
        "early": same_first(rate),
        "combined": classes,
        "feasible": len(good),
        "obstructions": impossible,
        "contracts": [[q, good[q]] for q in selected],
    }


def run(times, inputs):
    result = []
    terms = past(49, "obstructions")
    old = past(58, "choicesgates")["priority"]
    census = Counter()
    for j, ((_, r), control) in enumerate(zip(terms, old, strict=True), 1):
        acts, rate = purchase(r[-1])
        assert acts == control["actions"]
        doc = pricing(len(acts), rate)
        signature = []
        for row, prior in zip(doc["panels"], control["panels"], strict=True):
            obs, plan = row[-2:]
            assert obs["comparisons"] == len(prior[-1][-1])
            signature.append(
                (
                    len(plan["first"]),
                    obs["outputs"],
                    obs["bits"],
                    obs["adapt"],
                    obs["comparisons"],
                )
            )
        census[tuple(signature)] += 1
        acts2, flex = purchase(r[-1], stop=True)
        assert acts2 == acts
        doc["stop"] = pricing(len(acts), flex)
        result.append([j, acts, doc])
    return {"types": sorted((q, c) for q, c in census.items()), "rows": result}
