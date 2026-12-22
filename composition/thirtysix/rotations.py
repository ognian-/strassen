"""Two named spare parents on a cyclic calendar. Pay every ancestor load."""

from ..thirtythree.rotations import test, keys, r
from itertools import product, combinations
from .common import get


def run(times, inputs):
    out = []
    singles = get("rotations")
    for j, f in enumerate(r.get("rotations", r.XXVI)):
        for i, j2 in product(range(len(f["witnesses"])), repeat=2):
            w = f["witnesses"][i][:2] + f["witnesses"][j2][2:]
            for shift in range(4):
                sets, menu = zip(*(keys(p) for p in w[shift:] + w[:shift]))
                alltags = {h for g in menu for h in g}
                parents = sorted(({h[1] for h in alltags} - {0}) - sets[0])
                for pair in combinations(parents, 2):
                    for tags in product(
                        *(
                            sorted((h for h in alltags if h[2] == x), key=str)
                            for x in pair
                        )
                    ):
                        seed = {h[2]: h for h in menu[0]}

                        def install(h):
                            if not h:
                                return True
                            x = h[2]
                            if x in seed:
                                return seed[x] == h
                            if not install(h[0]):
                                return False
                            seed[x] = h
                            return True

                        if not all(map(install, tags)):
                            continue
                        add = set(seed) - sets[0]
                        cc = [s | add for s in sets]
                        cold, log = test(menu, cc, (0, 1, 2, 3))
                        full = [s | set(seed) for s in sets]
                        warm, log2, after = test(menu, full, (0, 1, 2, 3), None, seed)

                        def bill(s):
                            return [
                                max(map(len, s)),
                                sum(len(u - s[k - 1]) for k, u in enumerate(s)),
                                len(s[0]),
                            ]

                        out.append(
                            [
                                j,
                                i,
                                j2,
                                shift,
                                pair,
                                sorted(add),
                                bill(sets),
                                bill(cc),
                                cold,
                                bill(full),
                                warm,
                                after == seed,
                                tags,
                                log,
                                log2,
                            ]
                        )
    return dict(singles=len(singles), **compact(out))


def compact(out):
    from collections import Counter

    tally = Counter()
    examples = {}
    for row in out:
        f, i, j, shift, pair, add, base, cc, cold, full, warm, valid, *_ = row
        setup = len(add)
        a = cc[1] + cold
        b = full[1] + warm + setup
        delta = a - b
        category = (i == j, valid, delta, full[0] - cc[0], setup)
        tally[category] += 1
        examples.setdefault((valid, (delta > 0) - (delta < 0)), row)
    return dict(
        total=len(out),
        counts=[[list(k), v] for k, v in sorted(tally.items())],
        examples=[r for k, r in sorted(examples.items())],
    )
