from ..thirtythree.versions import one, old, product


def run(times, inputs):
    result = []
    for i, series in enumerate(old("comparisons")["runs"]):
        for j, (n, law) in enumerate(product((1, 2, 4, 6), (2, 3))):
            rows = one(
                (i, n, law, series["script"], series["rows"][8 * j : 8 * j + 8], True)
            )[-1]
            bills = []
            for field in [1, 2]:
                dp = {frozenset(): 0}
                for k, prices, info in rows:
                    here = frozenset((k, h) for h in info[field])
                    nxt = {}
                    for saved, cost in dp.items():
                        # One whole bank or no bank. Versions are never
                        # confused. Charge all changed masks on installation.
                        val = cost + prices[field if saved == here else 0][1]
                        for after in (saved, here):
                            update = sum(
                                16 + (h.bit_count() + 1) // 2 for a, h in after - saved
                            )
                            nxt[after] = min(nxt.get(after, 10**18), val + update)
                    dp = nxt
                bills.append(min(dp.values()))
            result.append(
                [
                    i,
                    n,
                    law,
                    bills,
                    [[k, cost[1][1], cost[2][1], info[1:3]] for k, cost, info in rows],
                ]
            )
    return result
