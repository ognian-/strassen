"""Local placement statistics and certified intervals from two move graphs."""

from collections import Counter

from ..chiral_pilot import rotations
from ..nineteen import trees as a


def jobs():
    for h, x, y, t in a.cases():
        base = set(a.p.clades(t)[:-1])
        for u in rotations(t):
            new = set(a.p.clades(u)[:-1])
            (gone,) = base - new
            (add,) = new - base
            yield h, x, y, base, new, (gone & ~add, gone & add, add & ~gone)


def run(times, inputs):
    work = list(jobs())
    panel = [
        (h, x, y, sorted(g))
        for h, x, y, base, new, _ in work
        for g in (base, new, base | new, base & new)
    ]
    data = a.solve(panel, 1, True)
    fit = Counter()
    logs = []
    example = None
    for i, (h, x, y, _, _, parts) in enumerate(work):
        costs = data[4 * i : 4 * i + 4]
        targets = sorted(
            z for z in range(32768) if (x ^ z).bit_count() == 8 and (y ^ z).bit_count() == 8
        )
        row = Counter()
        for z, (before, after, lo, hi) in zip(targets, zip(*costs, strict=True), strict=True):
            if not lo <= min(before, after) <= max(before, after) <= hi:
                raise ArithmeticError("interval")
            flags = tuple(int((m & w) in (0, m)) for m in parts for w in (x, y, z))
            row["changed"] += before != after
            row["certified"] += lo == hi
            if i < 112:
                fit[flags] += before != after
            elif flags in fit and not fit[flags]:
                row["skips"] += 1
                row["misses"] += before != after
                if before != after and not example:
                    example = [i, h, x, y, z, parts, flags, before, after]
        logs.append([row[k] for k in ("changed", "certified", "skips", "misses")])
    return dict(
        records=logs,
        fit=list(map(sum, zip(*logs[:112]))),
        test=list(map(sum, zip(*logs[112:]))),
        example=example,
    )
