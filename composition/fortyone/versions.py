from ..thirtythree.versions import one, old, product
from concurrent.futures import ProcessPoolExecutor


def one_case(job):
    i, n, law, rows = one(job)
    results = []
    from itertools import combinations

    for first in [0, 1, 16, 64]:
        dp = {(frozenset(), 0, False): (0, [])}
        for step, (k, prices, info) in enumerate(rows):
            future = {v[0] for v in rows[step + 1 :]}
            values = {frozenset(t): v for t, v in info[-1][0]}
            nxt = {}
            for (saved, b, used), (bill, moves) in dp.items():
                usable = frozenset(h for a, h in saved if a == k)
                cost = bill + prices[0][1] - values[usable]
                stay = frozenset(t for t in saved if t[0] in future)
                pool = (
                    sorted(set(info[1] + list(info[2])) - usable) if k in future else []
                )
                # One consecutive pair of updates may share three
                # writes in either order. Negative date reserves a second write.
                if used < 0:
                    options = [(2, -used)]
                else:
                    options = [(0, used), (1, used)]
                    if not used and step + 1 < len(rows):
                        options.extend([(1, -step - 1), (2, step + 1)])
                for width, date in options:
                    if used > 0 and used == step and width != 1:
                        continue
                    for writes in combinations(pool, width):
                        for drop in combinations(
                            sorted(stay), max(0, len(stay) + width - 4)
                        ):
                            after = stay - set(drop) | {(k, x) for x in writes}
                            key = after, b + width, date
                            fee = first * len(drop) + sum(
                                16 + (x.bit_count() + 1) // 2 for x in writes
                            )
                            if key not in nxt or cost + fee < nxt[key][0]:
                                nxt[key] = (
                                    cost + fee,
                                    [*moves, [writes, drop, fee, values[usable]]],
                                )
            dp = nxt
        results.append(
            sorted([b, z, int(date), m] for (_, b, date), (z, m) in dp.items())
        )
    return [i, n, law, results]


def run(times, inputs):
    jobs = [
        (i, n, law, q["script"], q["rows"][8 * j : 8 * j + 8], 3)
        for i, q in enumerate(old("comparisons")["runs"])
        for j, (n, law) in enumerate(product((1, 2, 4, 6), (2, 3)))
    ]
    with ProcessPoolExecutor(2) as pool:
        rows = list(pool.map(one_case, jobs))
    tables = []
    for n, law in product((1, 2, 4, 6), (2, 3)):
        for t, fee in enumerate([0, 1, 16, 64]):
            data = [x[t] for _, a, b, x in rows if (a, b) == (n, law)]
            for cap in range(1, 1 + max(u[0] for g in data for u in g)):
                schedules = []
                for date in range(-1, 9):
                    use = [
                        min(
                            (bill, w, d)
                            for w, bill, d, m in g
                            if w <= cap and (not d or date in (-1, d))
                        )
                        for g in data
                    ]
                    schedules.append([sum(z[0] for z in use), date, use])
                tables.append(
                    [n, law, fee, cap, schedules[0], min(schedules[1:]), schedules[1]]
                )
    return dict(
        rows=rows,
        prices=tables,
        scripts=[q["script"] for q in old("comparisons")["runs"]],
    )
