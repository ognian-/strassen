from ..thirtythree.versions import one, old, product
from concurrent.futures import ProcessPoolExecutor


def one_case(job):
    i, n, law, rows = one(job)
    results = []
    for field in [1, 2]:
        dp = {(frozenset(), 0): (0, [])}
        for step, (k, prices, info) in enumerate(rows):
            future = {v[0] for v in rows[step + 1 :]}
            values = {frozenset(t): v for t, v in info[-1][field - 1]}
            nxt = {}
            for (saved, b), (bill, moves) in dp.items():
                usable = frozenset(h for a, h in saved if a == k)
                cost = bill + prices[0][1] - values[usable]
                stay = frozenset(t for t in saved if t[0] in future)
                install = [None] + (
                    [(k, h) for h in info[field] if h not in usable]
                    if k in future
                    else []
                )
                for x in install:
                    for y in sorted(stay) if x and len(stay) == 4 else [None]:
                        after = stay - {y}
                        if x:
                            after = after | {x}
                        key = after, b + bool(x)
                        fee = 16 + (x[1].bit_count() + 1) // 2 if x else 0
                        if key not in nxt or cost + fee < nxt[key][0]:
                            nxt[key] = (
                                cost + fee,
                                [*moves, [x, y, fee, values[usable]]],
                            )
            dp = nxt
        results.append(sorted([b, z, m] for (_, b), (z, m) in dp.items()))
    return [i, n, law, results]


def run(times, inputs):
    jobs = [
        (i, n, law, q["script"], q["rows"][8 * j : 8 * j + 8], 2)
        for i, q in enumerate(old("comparisons")["runs"])
        for j, (n, law) in enumerate(product((1, 2, 4, 6), (2, 3)))
    ]
    with ProcessPoolExecutor(3) as pool:
        return list(pool.map(one_case, jobs))
