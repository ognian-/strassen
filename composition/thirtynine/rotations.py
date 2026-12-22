"""One contiguous spare substitution crossing the middle of an eight-step calendar."""

from ..thirtyeight.rotations import r
from itertools import combinations
from .common import get


def carry(menu, cache, warm):
    checkpoints = range(4)
    drop = None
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
        keep = cache[t - 1] & cache[t]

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


def run(times, inputs):
    result = []
    for (j, records), f, g in zip(
        get("rotations"), r.get("rotations", r.XXIII), r.get("rotations"), strict=True
    ):
        paths, _ = r.menu(f, g)
        found = []
        for ids, counts, best in records:
            sets, tags = zip(*(r.keys(paths[i]) for i in ids))
            parents = {h[1] for t in tags for h in t} - {0}
            wins = [None, None]
            counts = [0] * 4
            for n in range(
                min(3, 12 - len(sets[0])) if max(map(len, sets)) <= 11 else 0
            ):
                for seed in combinations(sorted(parents - sets[0]), n):
                    base = set(seed)
                    recipes = [(base, [])]
                    for x in seed:
                        for y in sorted(parents - base):
                            for a, b in [
                                (a, b) for a in range(1, 5) for b in range(5, 9)
                            ]:
                                recipes.append((base - {x} | {y}, [x, y, a, b]))
                    for alt, change in recipes:
                        idx = int(bool(change))
                        cc = [
                            sets[i % 4] | (alt if change and a0(change, i) else base)
                            for i in range(9)
                        ]
                        if max(map(len, cc)) > 11:
                            continue
                        load = [
                            sum(len(cc[t] - cc[t - 1]) for t in range(k + 1, k + 5))
                            for k in (0, 4)
                        ]
                        if max(load) > 10:
                            continue
                        counts[idx] += 1
                        c0, _, s1 = carry(tags, cc, {})
                        c1, _, s0 = carry(tags, cc[4:], {})
                        for _ in range(8):
                            m0, _, u = carry(tags, cc, s0)
                            m1, _, v = carry(tags, cc[4:], u)
                            if s0 == v:
                                break
                            s0 = v
                        else:
                            raise ArithmeticError("unexpected tag cycle")
                        warm = [load[0] + m0, load[1] + m1]
                        if max(warm) > 10:
                            continue
                        counts[2 + idx] += 1
                        cold = [load[0] + c0, load[1] + c1]
                        score = [
                            max(cold),
                            sum(cold),
                            max(warm),
                            cold,
                            warm,
                            list(seed),
                            change,
                            sorted(v),
                            sorted(u),
                        ]
                        if not wins[idx] or score < wins[idx]:
                            wins[idx] = score
            found.append([ids, counts, wins])
        result.append([j, found])
    return result


def a0(change, i):
    return change[2] <= i < change[3]
