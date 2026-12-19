"""One value per non-tree edge of the prefix graph suffices to compare all orders."""

import json
from time import perf_counter
from . import schedules as j


def encode(prices):
    """Fix the potential at each prefix by the path adding tests in increasing order."""
    potential = [0]
    values = []
    for v in range(1, 1 << len(prices)):
        h = v.bit_length() - 1
        u = v ^ (1 << h)
        p = potential[u] + prices[h][u]
        potential.append(p)
        for i in j.indices(u):
            s = v ^ (1 << i)
            values.append(potential[s] + prices[i][s] - p)
    return potential[-1], values


def solve(m, values):
    """Recover the optimal order, the excess over the reference and the tie count."""
    stream = iter(values)
    dp = [(0, (), 1)]
    for v in range(1, 1 << m):
        best = None
        count = 0
        for i in j.indices(v):
            s = v ^ (1 << i)
            a, order, n = dp[s]
            value = a + (0 if s < 1 << i else next(stream))
            if best is None or value < best[0]:
                best = value, order + (i,)
                count = n
            elif value == best[0]:
                best = min(best, (value, order + (i,)))
                count += n
        dp.append((*best, count))
    if next(stream, None) is not None:
        raise ValueError("trailing data")
    return dp[-1]


def prices_from_groups(batch):
    masks, work, charges = batch
    m = len(masks)
    f = j.failures(masks, len(charges))
    prices = [[0] * (1 << m) for _ in range(m)]
    for u, nodes in j.grouped(work).items():
        ids = list(j.indices(((1 << m) - 1) ^ u))
        table = [0] * (1 << len(ids))
        for mask, row in zip(f, charges, strict=True):
            table[sum(((mask >> i) & 1) << k for k, i in enumerate(ids))] += sum(
                row[q] for q in nodes
            )
        sums = j.e.zeta(table)
        keys = j.unions([1 << i for i in ids])
        for i in j.indices(u):
            for s, x in zip(keys, reversed(sums), strict=True):
                prices[i][s] += x
    return prices


def run(times, inputs):
    panel = json.loads((inputs / "schedules.json").read_text())
    g, roots, _ = j.p.graph()
    cal = j.calibration()
    results = []
    for i, (name, record) in enumerate(panel["fresh"].items()):
        start = perf_counter()
        rows = j.fresh_batch(i, name)
        if j.record(g, roots, rows) != record["reference"]:
            raise ArithmeticError("trace")
        masks, work, width = j.t.compile_batch(g, roots, rows)
        cost, _ = j.e.charge(g, [dict(zip(j.ascii_lowercase, q)) for q in rows], cal)
        times[name] = dict(acquire=perf_counter() - start)
        for mode, charges in (("width", width), ("calibrated", cost)):
            start = perf_counter()
            batch = masks, work, charges
            prices = prices_from_groups(batch)
            a = perf_counter()
            base, values = encode(prices)
            b = perf_counter()
            delta, order, ties = solve(len(work), values)
            c = perf_counter()
            times[name][mode] = [a - start, b - a, c - b]
            r = record[mode]
            if (base + delta, list(order), ties) != (
                r["exact"]["cost"],
                r["exact"]["order"],
                r["ties"],
            ):
                raise ArithmeticError("price or ties")
            if base != j.e.price_order(batch, range(len(work))):
                raise ArithmeticError("baseline")
            results.append(
                dict(
                    batch=name,
                    mode=mode,
                    base=base,
                    delta=delta,
                    ties=ties,
                    length=len(values),
                    nonzero=sum(x != 0 for x in values),
                    bits=max(abs(x).bit_length() for x in values),
                )
            )
    return results
