"""Prefixes needed to repair the exposed integral square at its own best price."""

from collections import defaultdict
from functools import cache
from itertools import combinations

from ..fiftyfive.oddmotion import mask, rows
from ..fiftyseven._defect import Dual, Repairs
from ..fortyseven.common import past


def table(rows, dual, entry):
    bills = [len(q[1]) for q in entry["costs"]]
    assert [q[0] for q in entry["costs"]] == list(range(-1, 30))
    system = Repairs(dual, rows)
    size = max(bills)
    layers = [defaultdict(int) for _ in range(size)]
    count = [0] * size

    def visit(p, h, path, live):
        t = len(path)
        for t0, v, h2, r in system.children(p, h):
            new = (*path, t0)
            count[t] += 1
            keep = []
            for j, state in live:
                nextstate = dual.advance(j - 1, state, r)
                if nextstate is None:
                    assert bills[j] == t + 1
                    full = (*new, *([-1] * (size - len(new))))
                    for k, L in enumerate(layers, 1):
                        L[full[:k]] |= 1 << j
                elif bills[j] > t + 1:
                    keep.append((j, nextstate))
            if keep:
                visit(v, h2, new, keep)

    visit(
        tuple(entry["order"]),
        entry["height"],
        (),
        [(j, (0, 0)) for j in range(len(bills))],
    )
    for j, item in enumerate(entry["costs"]):
        assert sorted(p[0] for p, s in layers[0].items() if s >> j & 1) == item[2]
    return layers, count


def private(masks, universe):
    forbidden = [0] * 31
    for m in set(masks):
        for j in range(31):
            if m >> j & 1:
                forbidden[j] |= m

    @cache
    def packing(v):
        if not v:
            return ()
        j = max(
            [i for i in range(31) if v >> i & 1],
            key=lambda i: (forbidden[i] & v).bit_count(),
        )
        return max((j - 1, *packing(v & ~forbidden[j])), packing(v ^ (1 << j)), key=len)

    return packing(universe)


def menu(layer, U):
    @cache
    def best(V):
        if not V:
            return ()
        cand = min(
            ([p for p in paths if layer[p] >> i & 1] for i in range(31) if V >> i & 1),
            key=len,
        )
        return min(((p, *best(V & ~layer[p])) for p in cand), key=len)

    paths = []
    for p, m in sorted(layer.items(), key=lambda z: -z[1].bit_count()):
        if not any((layer[q] & m) == m for q in paths):
            paths.append(p)
    bank = best(U)
    witness = private([layer[p] for p in paths], U)
    return len(paths), bank, witness


def equal(layers, minimum, U):
    # Every active selected prefix must have at least one selected child.
    # A child dominated by a sibling with a different future is not pruned.
    calls = [0] * len(layers)

    def search(i, admissible):
        calls[i] += 1
        L = layers[i]
        old = len(next(iter(admissible)))
        options = [p for p in L if p[:old] in admissible]
        if i + 1 == len(layers):
            groups = {}
            for p in options:
                groups[p[:old], L[p]] = p
            options = list(groups.values())
        by_bit = [[p for p in options if L[p] >> j & 1] for j in range(31)]
        seen = set()

        def banks(start, v):
            if start in seen:
                return
            seen.add(start)
            if not v:
                yield tuple(sorted(start))
            elif len(start) < minimum[i]:
                candidates = min((by_bit[j] for j in range(31) if v >> j & 1), key=len)
                for p in candidates:
                    yield from banks(start | {p}, v & ~L[p])

        for bank in banks(frozenset(), U):
            if {p[:old] for p in bank} != admissible:
                continue
            cover = 0
            for p in bank:
                cover |= L[p]
            if cover != U:
                continue
            if i + 1 == len(layers):
                return bank
            x = search(i + 1, set(bank))
            if x:
                return x
        return None

    return search(0, {()}), calls


def run(times, inputs):
    data = past(57, "erased")
    dual = Dual(map(tuple, data["B"]))
    sites, X, _, _ = rows(8)
    R = {mask(t): tuple(map(int, v)) for t, v in zip(sites, X, strict=True)}
    U = (1 << 31) - 1
    out = []
    for k in (1, 3):
        prefix = data["ends"][k - 1]
        layers, c = table(R, dual, prefix)
        levels = []
        for L in layers:
            n, bank, witness = menu(L, U)
            levels.append([len(L), n, bank, witness])
        best = [len(x[2]) for x in levels]
        # All available parents in any optimum pair. A product cover of
        # minimum size restricts to an optimum pair on every private slice.
        P = layers[1]
        pairs = [[p, q] for p, q in combinations(P, 2) if P[p] | P[q] == U]
        permitted = {p for z in pairs for p in z}
        narrowed = []
        for L in layers[2:]:
            keep = {p: m for p, m in L.items() if p[:2] in permitted}
            n, bank, witness = menu(keep, U)
            narrowed.append([n, bank, witness])
        by_step = []
        for L in layers:
            short = sum(
                1 << j
                for j, (_, route, *_) in enumerate(prefix["costs"])
                if len(route) == 2
            )
            by_step.append(
                [private([m & u for m in L.values()], u) for u in (short, U ^ short)]
            )
        result, calls = equal(layers, best, U)
        answer = (
            []
            if result is None
            else [
                [p, [j - 1 for j in range(31) if layers[-1][p] >> j & 1]]
                for p in result
            ]
        )
        experiments = []
        if not answer:
            for dates in ((1, 2, 3, 4, 5), (1, 2, 4, 5), (1, 2, 5), (1, 4, 5)):
                visited = []
                prices = []
                chosen = [layers[t - 1] for t in dates]
                for i, t in enumerate(dates):
                    budget = max(prices[-1] if prices else 0, best[t - 1])
                    while True:
                        plan, counts = equal(chosen[: i + 1], [*prices, budget], U)
                        visited.append([t, budget, counts])
                        if plan:
                            break
                        budget += 1
                        assert budget <= 31
                    prices.append(budget)
                assignment = [
                    [p, [j - 1 for j in range(31) if layers[-1][p] >> j & 1]]
                    for p in plan
                ]
                experiments.append([dates, prices, visited, assignment])
        out.append(
            {
                "other_dates": experiments,
                "pairs": pairs,
                "conditional": narrowed,
                "length_split": by_step,
                "order": k,
                "visited": c,
                "levels": levels,
                "minima": best,
                "joint": answer,
                "calls": calls,
            }
        )
    return out
