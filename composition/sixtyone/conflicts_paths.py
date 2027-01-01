"""LXI. Deletion prices on actual signed paths and the first seating calendars."""

from collections import Counter
from itertools import combinations, permutations, product

from ..fiftyseven.choicesbase import past
from .conflicts import table
from .observations import emit


def inversion(order):
    return sum(i > j for i, j in combinations(order, 2))


def exercises(row):
    labels = row["release"]
    t = row["profiles"]
    flips = [i for i, f in enumerate(t) if f[1] != t[0][1]]
    degree = sum((-1) ** i.bit_count() for i in flips)
    orders = []
    depths = set()
    for order in permutations(range(6)):
        masks = []
        v = 0
        for j in order:
            v |= 1 << j
            masks.append(v)
        bit = sum(1 << j for j, v in enumerate(masks) if v in flips)
        depths.add(bit)
        orders.append((list(order), masks, bit))
    live = [j for j in range(6) if {b >> j & 1 for b in depths} == {0, 1}]
    return labels, flips, degree, orders, live


def analyse(addresses, orders):
    """Wholly deterministic menu of sign outcomes. Retain all legal orders."""
    groups = {}
    for i, c in enumerate(orders):
        groups.setdefault(c, []).append(i)
    width = len(addresses)
    minima = []
    histogram = Counter()
    for setting in product((0, 1, 2), repeat=width):
        mask = sum(1 << j for j, v in enumerate(setting) if v)
        goal = sum(1 << j for j, v in enumerate(setting) if v == 2)
        bills = [(goal ^ c) & mask for c in groups]
        bill = min(b.bit_count() for b in bills)
        histogram[bill] += 1
        if not bill:
            continue
        required = [1 << j for j in range(width) if mask >> j & 1]
        if all(r in bills for r in required):
            minima.append(
                [mask, goal, [list(groups)[bills.index(r)] for r in required]]
            )
    return {
        "addresses": addresses,
        "orders": sorted([o, v] for o, v in groups.items()),
        "failures": sorted(minima),
        "prices": sorted(histogram.items()),
    }


def signed():
    result = {}
    library = {}
    for name, row in past(57, "freezepath").items():
        labels, flips, degree, orders, live = exercises(row)
        signatures = [
            sum(((x >> j) & 1) << i for i, j in enumerate(live)) for a, m, x in orders
        ]
        answer = analyse([j + 1 for j in live], signatures)
        if name == "3.11.shuffle.2":
            tied = sum(
                (-1) ** (x.bit_count() - (x & 1) + 1) for x in flips if x & 3 in [0, 3]
            )
            # 5-dimensional sign (-1)^(5-|S|).
            assert tied == -2
            answer["tied"] = tied
        categories = Counter()
        examples = {}
        width = len(live)
        for t in range(5):
            for j in range(6):
                b = [
                    q | (((m[t] >> j) & 1) << width)
                    for q, (order, m, x) in zip(signatures, orders, strict=True)
                ]
                data = analyse([i + 1 for i in live] + [[labels[j], t + 1]], b)
                for mask, goal, private in data["failures"]:
                    if mask >> width & 1:
                        h = mask.bit_count()
                        categories[h] += 1
                        if str(h) not in examples:
                            paths = []
                            for v in private:
                                idx = b.index(v)
                                order, m, x = orders[idx]
                                paths.append(
                                    [v, [labels[i] for i in order], m, x, b.count(v)]
                                )
                            examples[str(h)] = [data["addresses"], mask, goal, paths]
        answer.update(
            flips=flips,
            contrast=degree,
            extra=sorted(categories.items()),
            examples=examples,
        )
        result[name] = answer
        library[name] = (labels, signatures, live)
    a, b = [library["3.10.original." + j] for j in "12"]
    assert a[0] == b[0]
    result["shared"] = analyse(
        [[j + 1, t + 1] for j, c in enumerate((a, b)) for t in c[2]],
        [x | (y << len(a[2])) for x, y in zip(a[1], b[1], strict=True)],
    )
    return result


def compare_prefix(moves):
    """Project every tight callback of each exhibited path on all candidate groups."""
    requests = moves["maximal"]
    totals = dict(moves["profiles"])
    opening = {s: inds for s, inds, _ in moves["seat"]}
    assert len(requests) == 11 and all(v & 1 for v in requests)
    # Therefore the no-attack terminal never rules out a further group here.
    attainable = {}
    for k, (names, b, history) in enumerate(moves["trail"]):
        valid = opening[history[0][0]]
        lookup = [0]
        requests_or = [0]
        for j in valid:
            lookup += [v | (1 << j) for v in lookup]
            requests_or += [v | requests[j] for v in requests_or]
        target = [1] * len(lookup)
        for c, mask in sorted({(c, h) for z, rs in history for c, num, h, gs in rs}):
            budget = [0]
            for i, v in enumerate(requests_or[1:], 1):
                projection = (v >> (1 + c) & 1) | ((v >> (3 + 4 * c) & 15) << 1)
                if mask >> projection & 1:
                    u = (i - 1) & i
                    cost = 99
                    while u:
                        cost = min(cost, budget[u] + budget[i ^ u])
                        u = (u - 1) & i
                else:
                    cost = 1
                budget.append(cost)
                target[i] = max(target[i], cost)
        assert names in lookup and target[lookup.index(names)] == b
        for subset, bill in zip(lookup[1:], target[1:], strict=True):
            if bill < 99:
                attainable[subset] = min(attainable.get(subset, (99, 0)), (bill, k))
    pricing = []
    for b in (1, 2, 3):
        yes = {s for s, (bill, t) in attainable.items() if bill <= b}
        count = sum(n for h, n in totals.items() if h <= b)
        assert len(yes) <= count
        # A proposed additional subset brings every missing submask with it.
        potential = []
        for inds in opening.values():
            lookup = [0]
            for j in inds:
                lookup += [v | (1 << j) for v in lookup]
            for m in lookup[1:]:
                bill = sum((q & m) == q and q not in yes for q in lookup[1:])
                if bill <= count - len(yes):
                    potential.append(m)
        pricing.append(
            [
                b,
                count,
                len(yes),
                max(map(int.bit_count, yes)),
                max(map(int.bit_count, potential)),
                sorted(potential),
            ]
        )
    return {
        "upper": sorted([s, q, k] for s, (q, k) in attainable.items()),
        "bills": pricing,
    }


def seats():
    old = past(60, "walkcellsseats")
    g = old["tables"]
    prices = []
    for row in g:
        tab = row["compressed"]
        assert len(tab) == 256
        bill = [8 * sum(not v >> j & 1 for v in tab) for j in range(3)]
        counts = Counter(tab)
        triples = 8**3 * counts[3] * counts[5] * counts[6]
        prices.append([bill, triples])
    # Six distinct observations with physical mask repetitions held as data.
    tab = g[0]["compressed"]
    masks = [
        8 * i
        for v, k in ((6, 2), (5, 1), (3, 3))
        for i in [i for i, x in enumerate(tab) if x == v][:k]
    ]
    blocks = [
        sum(1 << j for j, m in enumerate(masks) if not tab[m // 8] >> i & 1)
        for i in range(3)
    ]
    lists = table(blocks)
    # Exact prefix at retirement. Recheck every stored branch charge.
    stock = past(60, "observations_clocks")["records"][0]
    assert stock[0] == 0 and stock[1][0] == "ABABA"
    moves = stock[2][0]
    requests = moves["maximal"]
    traces = []
    for names, b, history in moves["trail"]:
        seen = 0
        for z, replies in history:
            for c, num, mask, groups in replies:
                assert len(groups) <= b and sum(groups) == names
                for group in groups:
                    report = [
                        ((v >> (1 + c)) & 1) | (((v >> (3 + 4 * c)) & 15) << 1)
                        for i, v in enumerate(requests)
                        if group >> i & 1
                    ]
                    x = 0
                    for y in report:
                        x |= y
                    assert not (mask >> x & 1)
                seen += 1
        traces.append([names, b, [z for z, _ in history], seen])
    claims = []
    for b, a, sets, _, _ in moves["late"]:
        # For one common prefix use the frequency profile of attainable
        # subsets. A lower bound by disjoint cover is only a comparison.
        claims.append([b, a, max(q.bit_count() for q in sets)])
    maximal = [
        sum(1 << j for j, v in enumerate(requests) if not tab[v >> 3] >> i & 1)
        for i in range(3)
    ]
    for i, (seat, indices, cost) in enumerate(moves["seat"]):
        assert seat == (0, 8, 64)[i]
        assert maximal[i] == ((1 << len(requests)) - 1) ^ sum(1 << i for i in indices)
    return {
        "prices": prices,
        "preview": compare_prefix(moves),
        "masks": masks,
        "table": lists,
        "maximal": maximal,
        "prefix": traces,
        "groups": claims,
    }


def restrictions():
    row = past(57, "freezepath")["3.10.original.2"]
    lab, _flips, _d, orders, _live = exercises(row)
    paths = [
        [5, 1, 7, 4, 6, 9],
        [1, 6, 7, 5, 4, 9],
        [1, 5, 4, 7, 6, 9],
        [1, 7, 6, 4, 5, 9],
        [1, 5, 7, 4, 6, 9],
    ]
    names = {tuple(lab[i] for i in v): [k, m, u] for k, (v, m, u) in enumerate(orders)}
    receipts = [names[tuple(p)] for p in paths]
    assert [15 ^ u for k, m, u in receipts] == [1, 2, 4, 8, 0]
    # Add one true order to the first three actions. Return to the fourth
    # observation without letting the observer change the admitted action.
    counts = Counter()
    for i, (_, m, u) in enumerate(orders):
        if i not in {k for k, m, u in receipts[:3]}:
            counts[15 ^ u] += 1
    assert sum(counts.values()) == 717
    return {
        "paths": paths,
        "receipts": receipts,
        "extra": sorted(counts.items()),
        "prices": [table([1, 2, 4, 8, 0][:k], 4) for k in (3, 4, 5)],
    }


def run():
    return {"signs": signed(), "seats": seats(), "restricted": restrictions()}


if __name__ == "__main__":
    emit(run)
