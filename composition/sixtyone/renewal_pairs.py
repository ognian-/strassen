"""LXI. Broadcast of one actual length pair to two Pascal readers."""

import json
from fractions import Fraction as Q
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path

from ..sixty.drift import emit
from ..sixty.renewdates import fit, menu, meter, prices, resources, supported
from .renewal_labels import COUNTS

MODELS = ("none", "one", "both", "named")
U = range(3)


def read(y, k):
    return json.loads(Path(f"artifacts/campaign{y}/{k}.json").read_text())


def labels(p):
    a = menu(p)
    return tuple((a[i - 1] & a[(i + 1) % 3]) - a[i] for i in U)


def desc(row):
    k, *_, a, b, c = row
    peak = max(a, b, c)
    return k, peak - k, (a, b, c).count(peak)


def active(p):
    v = labels(p)
    return [s for s in v if len(s) == max(map(len, v))]


def actual(p, q):
    k, u, _ = desc(resources(p))
    j, v, _ = desc(resources(q))
    both = k + j + max(u - 1, 0) + max(v - 1, 0)
    full = k + j + u + v
    cross = all(x & y for x, y in product(active(p), active(q)))
    return full, max(k + j, full - 1), both, both + int(u and v and not cross)


def comparison(c, left, right, charge):
    k, u, a = left
    j, v, b = right
    full = k + j + u + v
    both = k + j + max(u - 1, 0) + max(v - 1, 0)
    yield 0, k + j, full, charge
    yield 1, k + j, max(k + j, full - 1), charge
    yield 2, k + j, both, charge
    if not u or not v:
        yield 3, k + j, both, charge
    else:
        yield 3, k + j, both + 1, charge
        if u >= b and v >= a:
            # At equal heights use the singled-out label proof for the five
            # cases whose cheaper formal partitions omit its identity.
            key = (c, k, u, j, v)
            rev = (c, j, v, k, u)
            floor = 0
            if a == b == 1:
                floor = max(COUNTS.get(key, 0), COUNTS.get(rev, 0))
            yield 3, k + j, both, max(charge, floor)


def keep(table, key, value):
    if key not in table or value < table[key]:
        table[key] = value


def front(table):
    # The cheapest bill at any two caps occurs on this list.
    retained = {}
    for (stock, load), row in sorted(table.items()):
        if not any(
            j <= stock and v <= load and p[0] <= row[0]
            for (j, v), p in retained.items()
        ):
            retained[stock, load] = row
    return retained


def one(c, proposals, feasible, grid, index):
    groups = {}
    plans = {}
    for t, z, p in proposals:
        if max(t[1:4]) <= c:
            keep(groups, desc(t), z)
    for p in feasible:
        r = resources(p)
        if max(r[1:4]) <= c:
            keep(plans, desc(r), (sum(grid[j][f] for f, j in enumerate(p)), p))
    lower = [{} for _ in MODELS]
    upper = [{} for _ in MODELS]
    for (a, x), (b, y) in combinations_with_replacement(groups.items(), 2):
        for mode, stock, load, z in comparison(c, a, b, x + y):
            keep(lower[mode], (stock, load), (z,))
    options = {p for _, p in plans.values()}
    if c >= 2:
        for last in ((327, 327, 692), (417, 189, 692)):
            options.add((124, 124, 77) * 3 + last)
    for p, q in combinations_with_replacement(sorted(options), 2):
        stock = len(set(p)) + len(set(q))
        z = sum(grid[j][f] for r in (p, q) for f, j in enumerate(r))
        assert all(grid[j][f] >= 0 for r in (p, q) for f, j in enumerate(r))
        for mode, load in enumerate(actual(p, q)):
            keep(upper[mode], (stock, load), (z, p, q))
    tables = {}
    for name, l, u in zip(MODELS, lower, upper, strict=True):
        expected = {k: v[0] for k, v in front(l).items()}
        got = front(u)
        assert expected == {k: v[0] for k, v in got.items()}, (
            c,
            name,
            expected,
            {k: v[0] for k, v in got.items()},
        )
        rows = [
            [stock, load, z, index(p), index(q)]
            for (stock, load), (z, p, q) in got.items()
        ]
        costs = [
            min(z for s, l, z, *_ in rows if l <= limit)
            for limit in range(2, 6 * c + 1)
        ]
        tables[name] = {
            "front": rows,
            "load": costs,
            "linear": [[n + 1, *v] for n, *v in supported(costs)],
            "at78": min((z + 78 * l, l) for s, l, z, *_ in rows),
        }
    return tables


def receipt(i, p, q, k, mode):
    a, b = labels(p), labels(q)
    base = len(set(p)) + len(set(q))
    rows = []
    for u, v in product(U, repeat=2):
        x, y = a[u], b[v]
        first = base + len(x) + len(y)
        name = min(x & y or x | y, default=None)
        charged = first - int(name in x) - int(name in y)
        rows.append([u, v, name, charged])
    assert max(r[3] for r in rows) == k and actual(p, q)[mode] == k
    return [i, rows]


def run():
    data = read(59, "sharedlengths")
    grid = data["grid"]
    pairs = list(combinations(data["widths"], 2))
    proposals, stats = fit(prices(grid))
    assert stats == read(60, "renewdates")["stats"]
    feasible = sorted({p for _, _, p in proposals})
    refs = {}

    def index(p):
        return refs.setdefault(p, len(refs))

    out = [one(c, proposals, feasible, grid, index) for c in range(1, 5)]
    bank = list(refs)
    archive = {(f, j): b for f, j, _, _, b, *_ in read(60, "renewphysical")["body"]}
    missing = set()
    receipts = []
    for p in bank:
        info = meter(p, pairs)
        z = sum(grid[j][f] for f, j in enumerate(p))
        for f, j in enumerate(p):
            if (f, j) in archive:
                assert archive[f, j] == grid[j][f]
            else:
                missing.add((f, j))
        receipts.append(
            [p, z, [[r[0], sum(r[2]), sum(r[3]), sum(r[4])] for r in info["orders"]]]
        )
    cards = {}
    for group in out:
        for stock, load, price, i, j in group["named"]["front"]:
            cards[(i, j)] = receipt([i, j], bank[i], bank[j], load, 3)
            assert receipts[i][1] + receipts[j][1] == price
    assert not missing
    extensions = []
    for c, group in enumerate(out, 1):
        supports = group["named"]["linear"]
        witnesses = []
        for n, t, lo, hi, valid in supports:
            if valid and lo != hi:
                i = next(
                    i
                    for _, l, z, i, j in group["named"]["front"]
                    if z == t and l == n and i == j
                )
                _, u, b = desc(resources(bank[i]))
                assert not u or b == 1
                witnesses.append([n, t, i])
        points = {Q(0), Q(40), Q(44), Q(48), Q(1000)}
        for model in ("both", "named"):
            for _, _, lo, hi, ok in group[model]["linear"]:
                if ok:
                    points.add(Q(lo))
                    if hi is not None:
                        points.add(Q(hi))
        for f in points:
            private, named = (
                min(z + l * f for _, l, z, *_ in group[model]["front"])
                for model in ("both", "named")
            )
            gap = max(0, min(f - 40, 48 - f)) if c == 4 else 0
            assert named - private == 2 * gap
        extensions.append(witnesses)
    return {
        "tables": out,
        "repeat": extensions,
        "orders": receipts,
        "names": list(cards.values()),
        "outside": sorted(missing),
        "stats": stats,
    }


if __name__ == "__main__":
    emit(run())
