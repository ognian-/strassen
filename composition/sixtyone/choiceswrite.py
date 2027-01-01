"""Optimal six-write instructions at a fixed public price table."""

from functools import cache
from itertools import combinations, permutations
from math import factorial, perm, prod

from ..fortyseven.common import past
from ..sixty.choicesbase import emit


def fork(z, m):
    return prod(z - m + i // 2 for i in range(1, m + 1))


def roof(z, m, u):
    """u marks have no neighboring ordinary. Send half of those explicitly."""
    h = (u + 1) // 2
    r = m - u
    return fork(z, r) * perm(z - r, u - h) * 2**h * factorial(h)


def interval(z, m):
    if z == m:
        return (1, factorial(m))
    lower = max(fork(z, m), 2**m * factorial(m) if z >= 2 * m else 0)
    upper = min(max(roof(z, m, u) for u in range(m + 1)), perm(z, m))
    if m == 3 and z == 6:
        # The two unpinned marks face at most one mutual adjacency.
        upper = max(roof(z, m, 0), roof(z, m, 1), fork(z, 1) * 8, roof(z, m, 3))
    assert upper >= lower
    if z >= 2 * m:
        assert lower == upper
    return (lower, upper)


def blocks(m, z, assignment):
    """Calendar with 0..m-1 as marks, m..z-1 as pairs, -2,-1 as longs."""
    pos = [None] * z
    for v, j in enumerate(assignment):
        pos[j] = v
    pairs = iter(range(m, z))
    pos = [next(pairs) if v is None else v for v in pos]
    order = []
    targets = []
    for i in range(0, m, 2):
        targets.append((len(order), 0))
        order.extend((i, pos[i // 2]))
        if i + 1 < m:
            targets.append((len(order) - 1, 1))
            order.append(i + 1)
    for j in range((m + 1) // 2, z):
        order.extend((pos[j - (m + 1) // 2], pos[j]))
    order.extend(pos[z - (m + 1) // 2 :])
    order.extend([-1, -2] * 4)
    return order, targets


def tariff():
    prices = {tuple(l): v for l, v in past(56, "firstfour")["prices"]}
    prices[1, 1, 1, 0] = past(59, "ballotfive")["calendar"]["three"]

    @cache
    def best(sizes, a, b):
        slots = [
            (g, j)
            for g, s in enumerate(sizes)
            for j in range(s - 1)
            if (g, j) not in [a, b]
        ]
        mx = 0
        win = []
        for d in [a, b]:
            for n in range(4):
                for f in combinations(slots, n):
                    rows = {}
                    for g, h in [a, b, *f]:
                        rows.setdefault(g, [0] * sizes[g])[h] = 2 if (g, h) == d else 1
                    bill = sum(prices[tuple(r)] for r in rows.values())
                    if bill > mx:
                        win = []
                        mx = bill
                    if bill == mx:
                        win.append((d, *f))
        return mx, win

    return best


def local(best):
    # Every compulsory pair, six different name/date types, plus unused substitutes.
    sizes = (4, 4, 3, 3, 3, 3, 3, 2, 2)
    slots = [(g, i) for g, s in enumerate(sizes) for i in range(s - 1)]

    def mark(a):
        return sizes[a[0]] == 3 and a[1] == 0

    def middle(a):
        return sizes[a[0]] == 3 and a[1] == 1

    def long(a):
        return sizes[a[0]] == 4

    catalog = {}
    for i, a in enumerate(slots):
        for b in slots[i + 1 :]:
            g, h = a[0], b[0]
            if g == h and a[1] + 1 != b[1]:
                continue
            cost, opt = best(sizes, a, b)
            assert all(len(p) == 4 for p in opt)
            if long(a):
                assert any(all(long(r) for r in f) for d, *f in opt)
                case = "long"
            elif mark(a) and h == g:
                assert any(all(long(r) for r in f) for d, *f in opt)
                case = "known"
            elif mark(a) or mark(b):
                demanded = {x for x in [a, b] if mark(x)}
                assert set(opt) == {(x, (0, 0), (1, 0), (x[0], 1)) for x in demanded}
                case = "two marks" if len(demanded) == 2 else "address"
            elif middle(a) or middle(b):
                demanded = {x for x in [a, b] if middle(x)}
                assert set(opt) == {(x, (0, 0), (1, 0), (x[0], 0)) for x in demanded}
                case = "premium"
            else:
                assert any(all(long(r) for r in f) for d, *f in opt)
                case = "ordinary"
            key = tuple(sorted((sizes[x[0]], x[1]) for x in (a, b)))
            catalog.setdefault((case, g == h, key), set()).add(cost)
    return [[*k, sorted(v)] for k, v in sorted(catalog.items())]


def literal(m, z, best):
    old = set()
    bills = set()
    outputs = set()
    example = []
    for assign in permutations(range(z), m):
        if any(v <= i // 2 for i, v in enumerate(assign)):
            continue
        order, targets = blocks(m, z, assign)
        slots = [[] for _ in range(z + 2)]
        for t, k in enumerate(order):
            slots[k].append(t)
        sizes = tuple(map(len, slots))
        assert sizes == (3,) * m + (2,) * (z - m) + (4, 4)
        eligible = {
            t: (g, i) for g, l in enumerate(slots) for i, t in enumerate(l[:-1])
        }
        assert all(p[0] + 1 < p[1] for p in slots[:m])
        old.add(
            (
                tuple(sorted(eligible)),
                tuple(p[0] for p in slots[:m]),
                tuple(slots[-2]),
                tuple(slots[-1]),
            )
        )
        output = []
        prices = []
        witness = []
        for t in sorted(eligible):
            if t + 1 not in eligible:
                continue
            bill, opt = best(sizes, eligible[t], eligible[t + 1])
            prices.append(bill)
            d, *f = opt[0]
            action = [slots[d[0]][d[1]], *sorted(slots[g][i] for g, i in f)]
            if t in dict(targets):
                assert (
                    len(opt) == 1 and bill == 2654 and action[0] == t + dict(targets)[t]
                )
                output.append(tuple(action))
            witness.append([t, bill, action])
        bills.add(tuple(prices))
        outputs.add(tuple(output))
        if not example:
            example = [order, witness]
    assert len(old) == len(bills) == 1 and len(outputs) == fork(z, m)
    return [m, z, len(outputs), example]


def run():
    best = tariff()
    data = local(best)
    counts = []
    for m in range(1, 51):
        compare = [interval(z, m) for z in range(m, 3 * m + 1)]
        assert compare[m][0] == max(2**m * factorial(m), fork(2 * m, m))
        counts.append(
            [
                m,
                (m + 1) * factorial(m),
                2**m * factorial(m),
                fork(2 * m, m),
                compare[m][0],
                min(
                    z
                    for z in range(m, 2 * m + 1)
                    if all(l == h for l, h in compare[z - m :])
                ),
            ]
        )
    return {
        "types": data,
        "full": [literal(m, 2 * m, best) for m in range(1, 5)],
        "balanced": counts,
        "dense": [
            [m, z, *interval(z, m)] for m in range(2, 13) for z in range(m + 1, 2 * m)
        ],
    }


if __name__ == "__main__":
    emit(run)
