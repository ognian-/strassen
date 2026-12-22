"""Keep all signed prefixes with a legal least-slack date vector."""

from ..thirtytwo import walsh
from ..thirtyfour.common import get, past


def dates(times, inputs, fourth=2):
    from .common import get as control

    inherited = control("walsh")
    side = iter(range(2))
    panel = iter(
        zip(
            get("links")["walsh"],
            past(32, "walsh"),
            get("links", inputs)["result"],
            strict=True,
        )
    )

    def all_dates(record, ctrl, groups, early):
        old, ref, new = next(panel)
        assert len(groups) == ref["graphs"]
        free = old["free"] + [new["third"]]
        if fourth:
            extra_label = next(j for j, q in new["choices"] if q and j not in free)
            free.append(extra_label)
            if fourth == 2:
                free.append(
                    next(
                        j
                        for j, (a, b, _) in enumerate(record["ops"], 17)
                        if extra_label in (abs(a), abs(b))
                        and {abs(a), abs(b)} <= set(range(25)) | set(free)
                    )
                )
        gate = free[-1]
        free.extend([27 if gate == 59 else 28, 54])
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

        j = next(side)
        goals = []
        for mask in range(4):
            q = inherited[mask][j]
            assert q["free"] == free
            goals.extend(
                (mask, *v)
                for v in q["dates"]
                if max(a - b for a, b in zip(v, early)) == q["slack"]
            )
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
        patterns = []
        fullset = (1 << len(goals)) - 1
        for deps, keys in groups.items():
            items = [(1 << i, x, i) for i, x in [*enumerate(deps, 17), *extra]]
            layer = {full: fullset}
            for position in range(1, radix):
                step = {}
                for rem, dates in layer.items():
                    live = need
                    for bit, args, _ in items:
                        if rem & bit:
                            live |= args
                    if (live & ~rem).bit_count() > 21:
                        continue
                    for bit, args, i in items:
                        if rem & bit and not rem & args:
                            m = (
                                dates
                                & eligible[position, i, int(bool(rem & (1 << gate)))]
                            )
                            if m:
                                step[rem ^ bit] = step.get(rem ^ bit, 0) | m
                layer = step
                if not layer:
                    break
            if layer:
                packed = []
                for key in keys:
                    assert all(
                        ((1 << abs(x)) | (1 << abs(y))) == d
                        for (x, y, _), d in zip(key, deps[2:], strict=True)
                    )
                    packed.append(
                        sum(
                            (v + 24) << (6 * i)
                            for i, v in enumerate(x for t in key for x in t[:2])
                        )
                    )
                patterns.append([deps, layer[0], packed])
        assert walsh.union(t[1] for t in patterns) == fullset
        return dict(goals=goals, patterns=patterns, live=sum(map(len, groups.values())))

    all_dates.signed = True
    return walsh.run(times, inputs, all_dates)


def run(times, inputs):
    from ..campaign34 import ARCHIVE

    return dates(times, ARCHIVE)
