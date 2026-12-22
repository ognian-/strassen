"""Cover least-slack prefixes by fixed orders with separate sign prices."""

from ..thirtytwo.walsh import w, union
from ..thirtyfour.common import past
from .common import get
from functools import cache


def run(times, inputs):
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

        def common(H, g):
            args = [list(row[0]) + [a for i, a in extra] for row in H]
            requires = [union(z) for z in zip(*args)]

            @cache
            def walk(rem):
                if not rem:
                    return ()
                avail = [k for k, i in enumerate(ids) if rem >> i & 1]
                pos = radix - len(avail)
                for k in avail:
                    i = ids[k]
                    if requires[k] & rem or not (
                        eligible[pos, i, int(bool(rem >> gate & 1))] & g
                    ):
                        continue
                    nxt = walk(rem ^ (1 << i))
                    if nxt is not None:
                        if any(
                            ((need | union(u[t] for t in avail)) & ~rem).bit_count()
                            > 21
                            for u in args
                        ):
                            return None
                        return (i, *nxt)

            return walk(full)

        rows = []
        for flag in range(4):
            allowed = sum(1 << index for index, v in enumerate(goals) if v[0] == flag)
            groups = [r for r in data["patterns"] if r[1] & allowed]
            forced = sorted(
                {m & allowed for _, m, _ in groups if (m & allowed).bit_count() == 1}
            )
            assert all(m & sum(forced) for _, m, _ in groups)

            def signs(p):
                return sum((((p >> (6 * i)) & 63) < 24) << i for i in range(12))

            coverage = []
            remaining = groups[:]
            for g in reversed(forced):
                H = [r for r in remaining if r[1] & g]
                remaining = [r for r in remaining if not r[1] & g]
                order = common(H, g)
                if not order:
                    blocks = []
                    for z in sorted(H, key=lambda z: (z[1] & allowed).bit_count()):
                        for h in blocks:
                            if common(h + [z], g):
                                h.append(z)
                                break
                        else:
                            blocks.append([z])
                    order = [[common(h, g), len(h)] for h in blocks]
                    assert all(u for u, n in order)

                    # Pairwise exclusion at *any* shared date.
                    def incompatible(x, y):
                        bits = x[1] & y[1] & allowed
                        while bits:
                            if common([x, y], bits & -bits):
                                return False
                            bits &= bits - 1
                        return True

                    anchors = sorted(H, key=lambda z: (z[1] & allowed).bit_count())
                    from itertools import combinations

                    proof = next(
                        (
                            [v[0] for v in t]
                            for t in combinations(anchors, len(order))
                            if all(incompatible(x, y) for x, y in combinations(t, 2))
                        ),
                        None,
                    )
                    assert proof
                    order = [order, proof]
                patterns = [signs(p) for _, _, z in H for p in z]
                ones = [sum(x >> j & 1 for x in patterns) for j in range(12)]
                price = min(
                    (
                        sum(
                            len(patterns) - q if b >> j & 1 else q
                            for j, q in enumerate(ones)
                        ),
                        b,
                    )
                    for b in sorted(set(patterns))
                )
                coverage.append(
                    [
                        goals[g.bit_length() - 1],
                        len(H),
                        order,
                        len(patterns),
                        len(set(patterns)),
                        price,
                    ]
                )
            rows.append([flag, len(groups), coverage])
        result.append(rows)
    return result
