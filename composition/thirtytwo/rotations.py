"""Periodic value caches with a single exact ancestry checkpoint."""

from functools import cache
from itertools import product

from ..thirty.returns import keys, loads, r
from .common import old


def calendars(sets, cap, spare):
    gaps = []
    for x in sorted(set.union(*sets)):
        hit = [i for i in range(4) if x in sets[i]]
        for a, b in zip(hit, hit[1:] + [hit[0] + 4]):
            if b > a + 1:
                gaps.append((x, tuple(j % 4 for j in range(a + 1, b))))
    room = tuple((cap - len(v)) * bool(spare) for v in sets)

    @cache
    def best(i, free):
        if i == len(gaps):
            return 0
        new = tuple(h - (j in gaps[i][1]) for j, h in enumerate(free))
        return max(best(i + 1, free), 1 + best(i + 1, new) if min(new) >= 0 else -1)

    def visit(i, free, cache, need):
        if best(i, free) < need:
            return
        if i == len(gaps):
            yield cache
            return
        if best(i + 1, free) >= need:
            yield from visit(i + 1, free, cache, need)
        x, wait = gaps[i]
        new = tuple(h - (j in wait) for j, h in enumerate(free))
        if min(new) >= 0 and best(i + 1, new) >= need - 1:
            yield from visit(
                i + 1,
                new,
                [s | {x} if j in wait else s for j, s in enumerate(cache)],
                need - 1,
            )

    yield from visit(0, room, sets, best(0, room) - 1)


def test(menu, cache, slot, drop=None):
    # Checkpoint certifies its requested values. Unrequested spare
    # entries start untagged. Fresh loads inherit valid local parents.
    tags = {h[2]: h for h in menu[slot]}
    log = []
    for t in range(slot + 1, slot + 5):
        j = t % 4
        keep = cache[j - 1] & cache[j]

        if drop and drop[0] == j:
            keep.remove(drop[1])

        def valid(h):
            return not h or h[2] in keep and tags.get(h[2]) == h and valid(h[0])

        tags = {x: h for x, h in tags.items() if valid(h)}
        missed = []
        for h in sorted(menu[j], key=lambda h: len(str(h))):
            a, x, y, m = h
            if y not in keep and (not x or tags.get(x) == a):
                tags[y] = h
            if j == slot and tags.get(y) != h:
                assert not x or tags[x] == a
                missed.append(y)
                tags[y] = h
        log.append([sorted(tags), missed])
    assert all(tags.get(h[2]) == h for h in menu[slot])
    return len(missed), log


def run(times, inputs):
    result = []
    control = iter(old("returns")["rotations"])
    for f in r.get("rotations", r.XXVI):

        @cache
        def optimize(i, spare):
            demand = [keys(p) for p in f["witnesses"][i]]
            sets, menu = map(list, zip(*demand))
            cap = f["k"] + (spare or 1)
            if max(map(len, sets)) > cap:
                return None
            pay = loads(sets, cap, True)[int(not spare)]
            best = [[None, None] for j in range(4)]
            for cache_ in calendars(sets, cap, spare):
                diff = sum(len(s - cache_[j - 1]) for j, s in enumerate(cache_)) - pay
                assert diff in (0, 1)
                changes = [None]
                if not diff:
                    changes.extend(
                        (j, x)
                        for j in range(4)
                        for x in sorted(sets[j] & cache_[j - 1])
                    )
                for change in changes:
                    d = diff + bool(change)
                    for slot in range(4):
                        if best[slot][d] and best[slot][d][0] == 0:
                            continue
                        if d and best[slot][0] and best[slot][0][0] <= 1:
                            continue
                        miss, log = test(menu, cache_, slot, change)
                        if not best[slot][d] or miss < best[slot][d][0]:
                            best[slot][d] = [
                                miss,
                                change,
                                list(map(sorted, cache_)),
                                log,
                            ]
            return pay, sum(len(v) - f["k"] for v in sets), best

        for slot, spare, fee in product(range(4), range(3), (1, 2)):
            row = next(control)
            assert row[:3] == [slot, spare, fee]
            options = []
            for i in range(len(f["witnesses"])):
                opt = optimize(i, spare)
                if opt:
                    pay, base, best = opt
                    for d, t in enumerate(best[slot]):
                        if t is not None:
                            options.append(
                                [(pay + d) * fee + base + t[0], d, i, pay, base, t]
                            )
            original = min(r for r in options if not r[1])
            result.append([row[:4], original[:5], min(options)])
    from .common import prev

    assert [r[1][0] for r in result] == [r[1][0] for r in prev("rotations")]
    return result
