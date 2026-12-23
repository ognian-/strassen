from ..fortytwo.common import get


def run(times, inputs):
    z = get("versions")
    out = []
    for n, law, fee, cap, best, fixed, ordinary in z["prices"]:
        if best[0] == fixed[0]:
            continue
        groups = [
            v[[0, 1, 16, 64].index(fee)]
            for _, a, b, v in z["rows"]
            if (a, b) == (n, law)
        ]
        rules = []
        for j in range(7):
            for threshold in sorted(
                {sum(x >= 48 for x, y in t[j]) for t in z["scripts"]}
            ):
                use = []
                for yes in (True, False):
                    ids = [
                        i
                        for i, t in enumerate(z["scripts"])
                        if (sum(x >= 48 for x, y in t[j]) <= threshold) == yes
                    ]
                    if not ids:
                        break
                    choices = []
                    for date in range(j + 1, 9):
                        opts = [
                            min(
                                (bill, w, d, sum(len(t[1]) for t in m))
                                for w, bill, d, m in groups[i]
                                if w <= cap and d in (0, date)
                            )
                            for i in ids
                        ]
                        choices.append([sum(t[0] for t in opts), date, opts])
                    use.append(min(choices))
                if len(use) == 2:
                    rules.append(
                        [sum(z[0] for z in use) + len(groups), j, threshold, use]
                    )
        costs = [
            [
                min(bill for w, bill, d, m in G if w <= cap and d in (0, date))
                for date in range(1, 9)
            ]
            for G in groups
        ]
        prefixes = []
        for j in range(8):
            cells = {}
            for i, t in enumerate(z["scripts"]):
                cells.setdefault(str(t[:j]), []).append(i)
            total = 0
            dates = []
            for ids in cells.values():
                v, d = min((sum(costs[i][d] for i in ids), d + 1) for d in range(j, 8))
                dates.append([ids, d, v])
                total += v
            prefixes.append([total + len(groups) * int(j > 0), j, dates])
        out.append(
            [
                n,
                law,
                fee,
                cap,
                best[0],
                fixed[0],
                min(rules, default=None),
                prefixes,
                min(prefixes),
            ]
        )
    return out
