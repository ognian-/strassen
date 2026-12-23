from ..thirtythree.versions import old, one


def one_case(job, *, prepared=None):
    i, n, law, rows = one(job) if prepared is None else prepared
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


def run(times, inputs, permutation=None, guard=False):
    from .common import get

    records = []
    for i, q in enumerate(old("comparisons")["runs"]):
        # Reverse the two independent closed excursions. Each returns to the initial 48-vector.
        script = q["script"]
        indexes = permutation or [0, 5, 6, 1, 2, 3, 4, 7]
        changes = [script[k] for k in indexes]
        active = list(range(48))
        for t in changes:
            for x, y in t:
                active[active.index(x)] = y
        assert active == list(range(48))
        ref = q["rows"][8:16]
        seen = {}
        control = []
        for k in indexes:
            row = ref[k][:]
            label = k if row[3] < 0 else row[3]
            row[3] = seen.get(label, -1)
            seen.setdefault(label, len(control))
            control.append(row)
        records.append([changes, one_case((i, 1, 3, changes, control, 3))[-1]])
    out = []
    for n, law, fee, cap, best, fixed, learned, opening in get("learning")[
        "comparisons"
    ]:
        assert learned[1:3] == [2, 2]
        dates = [r[1] for r in learned[3]]

        def quote(r, d):
            return min(
                bill
                for w, bill, date, m in r[[0, 1, 16, 64].index(fee)]
                if w <= cap and date in (0, d)
            )

        rows = []
        for script, r in records:

            def pick(j):
                return dates[int(sum(x >= 48 for x, y in script[j]) <= 2)]

            rows.append(
                [
                    *(
                        [
                            quote(
                                r,
                                pick(0)
                                if any(
                                    w <= cap and d == pick(0)
                                    for w, bill, d, m in r[[0, 1, 16, 64].index(fee)]
                                )
                                else pick(1),
                            )
                            + len(script[1])
                        ]
                        if guard
                        else []
                    ),
                    quote(r, pick(2)) + len(script[2]),
                    *([quote(r, pick(1)) + len(script[1])] if permutation else []),
                    quote(r, pick(0)),
                    quote(r, opening[3][0][1]),
                    min(quote(r, j) for j in range(1, 9)),
                ]
            )
        out.append([fee, cap, dates, rows, list(map(sum, zip(*rows)))])
    return out
