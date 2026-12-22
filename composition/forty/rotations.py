"""Spare substitutions at both boundaries of an eight-step calendar."""

from ..thirtyeight.rotations import r
from itertools import combinations
from ..thirtynine.common import get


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
            for n in range(3 if max(map(len, sets)) <= 11 else 0):
                for seed in combinations(sorted(parents - sets[0]), n):
                    base = set(seed)

                    # Keep at most two spares. Enumerate both middle
                    # and wrap intervals, with a base slot between.
                    options = [(x, y) for x in seed for y in sorted(parents - base)]

                    def recipes():
                        yield [], [base] * 9
                        for x, y in options:
                            mid = base - {x} | {y}
                            for a in range(1, 5):
                                for b in range(5, 9):
                                    yield (
                                        [x, y, a, b],
                                        [mid if a <= i < b else base for i in range(9)],
                                    )
                                    for u, v in options:
                                        wrap = base - {u} | {v}
                                        for c in range(b + 1, 9):
                                            for d in range(1, a):
                                                yield (
                                                    [x, y, a, b, u, v, c, d],
                                                    [
                                                        mid
                                                        if a <= i < b
                                                        else wrap
                                                        if i >= c or i < d
                                                        else base
                                                        for i in range(9)
                                                    ],
                                                )

                    for change, spares in recipes():
                        idx = int(len(change) > 4)
                        cc = [sets[i % 4] | q for i, q in enumerate(spares)]
                        if max(map(len, cc)) > 11:
                            continue
                        load = [
                            sum(len(cc[t] - cc[t - 1]) for t in range(k + 1, k + 5))
                            for k in (0, 4)
                        ]
                        if sum(load) > 20:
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
                        if sum(warm) > 20:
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
