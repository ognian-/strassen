"""One and two exact ancestry checkpoints on a periodic value calendar."""

from functools import cache
from itertools import combinations, product
from ..thirty.returns import keys, loads, r
from ..thirtytwo.rotations import calendars
from .common import get

SLOTS = [(i,) for i in range(4)] + list(combinations(range(4), 2))


def test(menu, cache, checkpoints, drop=None, warm=None):
    slot = checkpoints[0]
    paid = 0
    # Checkpoint certifies its requested values. Unrequested spare
    # entries start untagged. Fresh loads inherit valid local parents.
    tags = {h[2]: h for h in menu[slot]}
    if warm is not None:
        tags.update(warm)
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
            if j in checkpoints and tags.get(y) != h:
                assert not x or tags[x] == a
                missed.append(y)
                tags[y] = h
        paid += len(missed)
        discarded = []
        if warm is None and j == slot:
            # Close the period at the original checkpoint, where
            # unrequested spare entries begin untagged.
            demanded = {h[2] for h in menu[j]}
            discarded = sorted(set(tags) - demanded)
            tags = {x: tags[x] for x in demanded}
        log.append([sorted(tags), missed, discarded])
    assert all(tags.get(h[2]) == h for h in menu[slot])
    if warm is not None:
        return paid, log, tags
    return paid, log


def run(times, inputs, periodic=False):
    slots = list(combinations(range(4), 3)) + [tuple(range(4))] if periodic else SLOTS
    result = []
    control = iter([] if periodic else get("rotations"))
    replay = []
    for f in r.get("rotations", r.XXVI):

        @cache
        def optimize(i, spare):
            demand = [keys(p) for p in f["witnesses"][i]]
            sets, menu = map(list, zip(*demand))
            cap = f["k"] + (spare or 1)
            if max(map(len, sets)) > cap:
                return None
            pay = loads(sets, cap, True)[int(not spare)]
            best = {t: [None, None] for t in slots}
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
                    for slot in slots:
                        if best[slot][d] and best[slot][d][0] == 0:
                            continue
                        if d and best[slot][0] and best[slot][0][0] <= 1:
                            continue
                        if periodic:
                            warm = {}
                            for _ in range(6):
                                miss, log, after = test(
                                    menu, cache_, slot, change, warm
                                )
                                if warm == after:
                                    break
                                warm = after
                            assert warm == after
                        else:
                            miss, log = test(menu, cache_, slot, change)
                        if not best[slot][d] or miss < best[slot][d][0]:
                            best[slot][d] = [
                                miss,
                                change,
                                list(map(sorted, cache_)),
                                log,
                            ]
            return pay, sum(len(v) - f["k"] for v in sets), best

        for slot, spare, fee in product(slots, range(3), (1, 2)):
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
            if len(slot) == 1:
                row = next(control)
                assert [*slot, spare, fee] == row[0][:3]
                assert (original[0], min(options)[0]) == (row[1][0], row[2][0])
                replay.append([original[0], min(options)[0]])
            else:
                result.append([[slot, spare, fee], original[:5], min(options)])
    assert next(control, None) is None
    return dict(control=replay, pairs=result)
