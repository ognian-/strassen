"""Protecting branch summaries after the original sources have gone."""

from collections import Counter
from itertools import combinations, product
from time import perf_counter

from ..fiftyfour._branchorder import assignments
from ..liv_pilot.branches import reduce_rows


def circuit(rows):
    n = len(rows)
    return all(len(reduce_rows(rows[:i] + rows[i + 1 :], 7)) == n - 1 for i in range(n))


def sparse(V):
    w = reduce_rows([x[:5] for x in V], 7)
    d = len(w)
    catalogue = []
    for b in product(range(7), repeat=d):
        if next((v for v in b if v), 0) != 1:
            continue
        x = tuple(
            sum(u * v for u, v in zip(b, col, strict=True)) % 7
            for col in zip(*w, strict=True)
        )
        cost = sum(bool(v) for v in x)
        if cost <= 3:
            catalogue.append((cost, x))
    grouped = {k: [x for t, x in catalogue if t == k] for k in (1, 2, 3)}
    counts = [(0, 0, 4)] if d == 3 else [(0, 5, 0), (1, 3, 1)]
    for row in counts:
        for pieces in product(
            *(combinations(grouped[i], n) for i, n in enumerate(row, 1))
        ):
            rows = [v for piece in pieces for v in piece]
            if circuit(rows):
                yield rows


def tree(V):
    ratios = [(v[6] * pow(v[5], -1, 7) % 7, i) for i, v in enumerate(V) if v[5]]
    ratios.sort()
    t = len({x for x, i in ratios})
    C = [[0] * 5 for _ in range(6)]
    for j, (_, i) in enumerate(ratios):
        w = pow(V[i][5], -1, 7)
        C[j][i] = w
        C[j + 1][i] = -w % 7
    external = [i for i, v in enumerate(V) if not v[5] and v[6]]
    next_row = len(ratios) + 1
    if external:
        if t == 1:
            u, value = 0, 1
        else:
            u = next(
                j for j in range(1, len(ratios)) if ratios[j - 1][0] != ratios[j][0]
            )
            value = (ratios[u - 1][0] - ratios[u][0]) % 7
        for i in external:
            w = value * pow(V[i][6], -1, 7) % 7
            C[u][i] = w
            C[next_row][i] = -w % 7
            u = next_row
            next_row += 1
    for i, v in enumerate(V):
        if not v[5] and not v[6]:
            C[0][i] = 1
            C[next_row][i] = 6
            next_row += 1
    return list(map(tuple, C)), t


def lift(V, row):
    v = list(row) + [0] * (7 - len(row))
    y = [0] * 7
    for g in V:
        x = v[next(i for i, c in enumerate(g) if c)]
        v = [(a - x * b) % 7 for a, b in zip(v, g, strict=True)]
        y = [(a + x * b) % 7 for a, b in zip(y, g, strict=True)]
    return tuple(y)


def prices(V, C):
    d = len(V)
    eligible = [(i, lift(V, x)) for i, x in enumerate(C) if lift(V, x)[:6] == x + (0,)]
    eligible.sort(key=lambda t: bool(t[1][6]))
    chosen = eligible[: d - 1]
    k = sum(bool(x[6]) for i, x in chosen)
    steps = [d + 1 - len(chosen), max(2, k)]
    return (sum(steps), steps, C, chosen)


def add(x, y, t):
    return tuple((a + t * b) % 7 for a, b in zip(x, y, strict=True))


def recode(V, chosen):
    d = len(V)
    row = [x for _, x in chosen]
    a, b = next(
        (x, y) for x, y in product(V, repeat=2) if (x[5] * y[6] - x[6] * y[5]) % 7
    )

    def unit(x, y, i):
        j = 11 - i
        t = (x[i] * y[j] - x[j] * y[i]) % 7
        z = pow(t, -1, 7)
        return tuple(z * (u * y[j] - v * x[j]) % 7 for u, v in zip(x, y, strict=True))

    e, f = unit(a, b, 5), unit(a, b, 6)
    for x in V:
        z = add(add(x, e, -x[5]), f, -x[6])
        if len(reduce_rows(row + [z], 7)) > len(row):
            row.append(z)
    if len(row) < d - 1:
        row.append(f)
    assert len(row) == d - 1 and all(not x[5] for x in row)
    nz = [i for i, x in enumerate(row) if x[6]]
    total = (0,) * 7
    for i, x in enumerate(row):
        if i not in nz or len(nz) == 1:
            t = 1
        else:
            t = (1 if i != nz[-1] else 1 - len(nz)) * pow(x[6], -1, 7)
        total = add(total, x, t)
    return row + [e, add(total, e, 1)]


def cheap_four(V, lower):
    old = reduce_rows([x[:5] for x in V], 7)
    d = len(V)
    extras = d == len(old)
    spare = []
    locked = [[], []]
    for b in product(range(7), repeat=len(old)):
        if next((x for x in b if x), 0) != 1:
            continue
        row = tuple(
            sum(a * x for a, x in zip(b, c, strict=True)) % 7
            for c in zip(*old, strict=True)
        )
        cost = sum(bool(x) for x in row)
        m = lift(V, row)
        if not m[5]:
            locked[bool(m[6])].append((cost, row))
        if not extras or m[5]:
            spare.append((cost, row))
    spare.sort()
    for g in locked:
        g.sort()

    def choose(group, count, budget, start):
        if not count:
            yield [], budget
            return
        for j in range(start, len(group) - count + 1):
            c, x = group[j]
            if c * count > budget:
                break
            for other, rest in choose(group, count - 1, budget - c, j + 1):
                yield [x, *other], rest

    need = 1 + int(extras)
    for cost in range(lower, 5 * (len(old) + 1) + 1):
        for active in (2, 1):
            fixed = d - 1 - active

            def price(A, k):
                return sum(x[0] for x in A[:k])

            h = price(locked[1], active)
            tail = price(spare, need)
            for a, x in choose(locked[0], fixed, cost - h - tail, 0):
                for b, y in choose(locked[1], active, x + h, 0):
                    if len(reduce_rows(a + b, 7)) != d - 1:
                        continue
                    for rest, v in choose(spare, need, y + tail, 0):
                        if not v and circuit(a + b + rest):
                            return a + b + rest
    raise AssertionError


def midpoint(V, C):
    for i, x in enumerate(C):
        for j, y in enumerate(C):
            if i == j:
                continue
            for z in range(1, 7):
                D = C.copy()
                D[i] = add(x, y, z)
                if sum(bool(t) for t in D[i]) != sum(bool(t) for t in x) - 1:
                    continue
                if circuit(D) and prices(V, D)[0] == 5:
                    return [i, j, z]
    raise AssertionError


def schedule(order):
    V = reduce_rows(
        [tuple(pow(x, j, 7) for x in a) for j in range(3) for a in (range(7), order)], 7
    )
    assert len(reduce_rows([x[:6] for x in V], 7)) == len(V)
    old = len(reduce_rows([x[:5] for x in V], 7))
    if old == 5:
        C, t = tree(V)
        q = prices(V, C)
        assert q[1] == [2, max(2, t - 1)]
    else:
        t = None
        q = min(prices(V, rows) for rows in sparse(V))
    total, (l, r), C, chosen = q
    D = recode(V, chosen)
    for columns, rows in [(5, C), (6, [x[:6] for x in D]), (7, D)]:
        assert reduce_rows(rows, 7) == reduce_rows([x[:columns] for x in V], 7)
        assert circuit(rows)
    assert all(x[:6] == C[i] + (0,) for (i, _), x in zip(chosen, D))
    assert len(D) - len(chosen) == l
    assert sum(bool(x[6]) for x in D) == r
    extra = None
    if total > 4:
        extra = cheap_four(V, sum(bool(v) for x in C for v in x) + 1)
        assert prices(V, extra)[0] == 4
    return {
        "tight_writes_basis": extra,
        "intermediate": midpoint(V, extra) if total == 6 else None,
        "ranks": [old, len(V)],
        "taps": sum(bool(v) for x in C for v in x),
        "writes": [l, r],
        "ratios": t,
        "basis": C,
        "retained": [i for i, _ in chosen],
        "updated": D,
    }


def run(times, inputs):
    t = perf_counter()
    entries = [schedule(b) for b in assignments(7)]
    stats = Counter((*k["ranks"], *k["writes"]) for k in entries)
    comparison = Counter()
    for e in entries:
        x = e["tight_writes_basis"] or e["basis"]
        comparison[e["taps"], sum(e["writes"]), sum(bool(y) for u in x for y in u)] += 1
    times["search"] = perf_counter() - t
    return {
        "new_taps": sorted([*k, v] for k, v in comparison.items()),
        "sizes": sorted([*k, v] for k, v in stats.items()),
        "all": entries,
    }
