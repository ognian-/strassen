"""When can the consecutive three-write reservation actually be completed?"""

from ..fortyfive.versions import old, one_case


def possible(keys, date, cap):
    # Every acquired catalogue has at least three fragments. No earlier
    # write is needed. Either service order fits once both keys recur.
    j = date - 1
    return (
        cap >= 3
        and j + 1 < len(keys)
        and all(keys[t] in keys[t + 1 :] for t in (j, j + 1))
    )


def run(times, inputs):
    log = []
    for i, q in enumerate(old("comparisons")["runs"]):
        script = q["script"]
        indexes = [0, 1, 2, 3, 4, 7, 5, 6]
        changes = [script[k] for k in indexes]
        ref = q["rows"][8:16]
        seen = {}
        control = []
        for k in indexes:
            row = ref[k][:]
            label = k if row[3] < 0 else row[3]
            row[3] = seen.get(label, -1)
            seen.setdefault(label, len(control))
            control.append(row)
        keys = [j if t[3] < 0 else t[3] for j, t in enumerate(control)]
        values = one_case((i, 1, 3, changes, control, 3))[-1]

        for cap in (3, 4):
            good = [d for d in range(1, 9) if possible(keys, d, cap)]
            for fee, rows in zip((0, 1, 16, 64), values):
                prices = [
                    min(b for w, b, t, m in rows if w <= cap and t == d) for d in good
                ]
                log.append(
                    [
                        i,
                        cap,
                        fee,
                        keys,
                        good,
                        prices,
                        [d for d, b in zip(good, prices) if b == min(prices)],
                    ]
                )
    from itertools import combinations

    out = []
    for cap in (3, 4):
        for fee in (0, 1, 16, 64):
            rows = [r for r in log if r[1:3] == [cap, fee]]
            bits = list(combinations(range(8), 2))

            def mark(r, F):
                return [r[3][a] == r[3][b] for a, b in F]

            def first(field):
                pairs = [
                    (x, y) for x, y in combinations(rows, 2) if field(x) != field(y)
                ]
                if any(mark(x, bits) == mark(y, bits) for x, y in pairs):
                    return None
                return next(
                    F
                    for h in range(7)
                    for F in combinations(bits, h)
                    if all(mark(x, F) != mark(y, F) for x, y in pairs)
                )

            out.append(
                [cap, fee, first(lambda x: x[-1]), first(lambda x: (min(x[-2]), x[-1]))]
            )
    return [log, out]
