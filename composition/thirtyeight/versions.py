from ..thirtythree.versions import one, old, product
from concurrent.futures import ProcessPoolExecutor


def one_case(job):
    i, n, law, rows = one(job)
    results = []
    from itertools import combinations

    for first in [2, 4, 5]:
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
                for width in range(
                    (
                        2
                        if (step == 0 or first == 5 or (first == 4 and used == 1))
                        and used < (1 if first == 2 else 2)
                        else 1
                    )
                    + 1
                ):
                    for writes in combinations(pool, width):
                        for drop in combinations(
                            sorted(stay), max(0, len(stay) + width - 4)
                        ):
                            after = stay - set(drop) | {(k, x) for x in writes}
                            key = after, b + width, used + int(width == 2)
                            fee = sum(16 + (x.bit_count() + 1) // 2 for x in writes)
                            if key not in nxt or cost + fee < nxt[key][0]:
                                nxt[key] = (
                                    cost + fee,
                                    [*moves, [writes, drop, fee, values[usable]]],
                                )
            dp = nxt
        results.append(sorted([b, z, m] for (_, b, _), (z, m) in dp.items()))
    return [i, n, law, results]


def run(times, inputs):
    jobs = [
        (i, n, law, q["script"], q["rows"][8 * j : 8 * j + 8], 3)
        for i, q in enumerate(old("comparisons")["runs"])
        for j, (n, law) in enumerate(product((1, 2, 4, 6), (2, 3)))
    ]
    with ProcessPoolExecutor(3) as pool:
        return list(pool.map(one_case, jobs))
