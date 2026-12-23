"""Cover least-slack prefixes by fixed orders with separate sign prices."""

from ..thirtytwo.walsh import w, union
from ..thirtyfour.common import past
from ..thirtynine.common import get


def run(times, inputs, step=1):
    result = []
    samples = [x for i, x in enumerate(w.examples()) if i in (1, 3)]
    for j, (record, ref, data) in enumerate(
        zip(samples, past(32, "walsh"), get("walsh"), strict=True)
    ):
        free = past(37, "walsh")[0][j]["free"]
        gate = free[-3]
        radix = 9 + len(free)
        root, _, _, t, _, last = record["mixed"]
        assert (root, t, last) == (19, 22, 24)
        tail = record["ops"][8:]
        suffix = [j for j in ref["suffix"] if j not in free]

        def mask(row):
            a, b, _ = row
            return ((1 << abs(a)) | (1 << abs(b))) & ~1

        extra = [(j, mask(tail[j - 25])) for j in free]
        ends = sum(1 << abs(i) for i in record["outputs"])
        need = ends
        for j in reversed(suffix):
            assert need >> j & 1 and need.bit_count() <= 21
            need = (need ^ (1 << j)) | mask(tail[j - 25])
        full = (255 << 17) | sum(1 << j for j in free)
        assert not need & ~(full | 131070)

        goals = data["goals"]
        eligible = {}
        for pos in range(1, radix):
            for i in [*range(17, 25), *free]:
                for late in [0, 1]:
                    eligible[pos, i, late] = sum(
                        1 << index
                        for index, (mask, *d) in enumerate(goals)
                        if (
                            (i in (22, 23, 24) and d[i - 22] == pos)
                            or (i not in (22, 23, 24) and pos not in d)
                        )
                        and not (
                            late
                            and any(i == free[-2 + k] and mask >> k & 1 for k in (0, 1))
                        )
                    )

        ids = list(range(17, 25)) + free

        from ..forty.common import get as control

        out = []
        for flag, count, table in control("walsh")[len(result)][:1]:
            orders = []
            masks = []
            for g, _, o, *_ in table:
                for order in [o] if isinstance(o[0], int) else [p for p, n in o[0]]:
                    orders.append(order)
                    masks.append(1 << goals.index(g))

            def admits(row, order, g):
                req = list(row[0]) + [a for i, a in extra]
                rem = full
                for pos, i in enumerate(order, 1):
                    g &= eligible[pos, i, int(bool(rem >> gate & 1))]
                    if (
                        req[ids.index(i)] & rem
                        or not eligible[pos, i, int(bool(rem >> gate & 1))] & g
                    ):
                        return False
                    if (
                        (need | union(x for x, k in zip(req, ids) if rem >> k & 1))
                        & ~rem
                    ).bit_count() > 21:
                        return False
                    rem ^= 1 << i
                return True

            from ..fortyone.common import get as prior

            bank = prior("walsh")[len(result)][0]
            assert orders == bank[0]
            taken = {}
            for o in orders:
                for i, j in [
                    (a, b)
                    for a in range(len(o) - step)
                    for b in range(len(o) - step)
                    if abs(a - b) == step
                ]:
                    q = list(o)
                    q[i], q[i + step] = q[i + step], q[i]
                    q[j], q[j + step] = q[j + step], q[j]
                    if q in orders:
                        continue
                    target = sum(
                        1 << idx
                        for idx, (mask, *d) in enumerate(goals)
                        if d == [q.index(x) + 1 for x in (22, 23, 24)]
                    )
                    keep = tuple(
                        i
                        for i, row in enumerate(data["patterns"])
                        if row[1] & target and admits(row, q, row[1] & target)
                    )
                    if keep:
                        taken.setdefault(keep, q)
            out = [
                [o, g]
                for g, o in sorted(taken.items(), key=lambda z: (-len(z[0]), z[1]))
            ]
        result.append(out)
    return result
