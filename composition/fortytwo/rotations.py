"""Spare substitutions at both boundaries of an eight-step calendar."""

from ..thirtyeight.rotations import r
from itertools import combinations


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
    from ..fortyone.common import get

    result = []
    for (j, records), f, g in zip(
        get("rotations"), r.get("rotations", r.XXIII), r.get("rotations"), strict=True
    ):
        paths, _ = r.menu(f, g)
        for ids, counts, wins in records:
            if not wins[1]:
                continue
            sets, tags = zip(*(r.keys(paths[i]) for i in ids))
            win = wins[1]
            base = set(win[5])
            x, y, a, b, u, v, c, d = win[6]
            mid = base - {x} | {y}
            wrap = base - {u} | {v}
            first = [
                mid if a <= i < b else wrap if i >= c or i < d else base
                for i in range(9)
            ]
            parents = {h[1] for t in tags for h in t} - {0}
            spares = [
                set(t) for k in range(3) for t in combinations(sorted(parents), k)
            ]

            families = [
                list({frozenset(s | extra) for extra in spares if len(s | extra) <= 11})
                for s in sets
            ]
            widths = [len(s | sets[i % 4]) for i, s in enumerate(first)]
            assert all(len(s) == 11 for s in sets)
            assert all(len(f) == 1 for f in families)
            # No room to install an unrequested parent at a full checkpoint.
            cc = list(sets) * 3 + [sets[0]]
            traffic = [len(cc[i + 1] - cc[i]) for i in range(12)]
            price, log, warm = carry(tags, cc, {})
            fixed, detail, next_ = carry(tags, cc, warm)
            assert next_ == warm
            result.append(
                [
                    j,
                    ids,
                    widths,
                    list(map(len, sets)),
                    traffic,
                    price,
                    fixed,
                    detail,
                    3 * fixed + sum(traffic),
                ]
            )
    return result
