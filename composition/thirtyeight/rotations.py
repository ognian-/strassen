"""One reversible change of a spare within a cold-started period."""

from itertools import combinations
from ..thirtyseven import rotations as r
from .common import get


def variants(parents, possible):
    for n in range(3):
        for seed in combinations(possible, n):
            base = set(seed)
            yield [base] * 4, [list(seed)]
            for x in seed:
                for y in sorted(parents - base):
                    alt = (base - {x}) | {y}
                    for a, b in combinations(range(1, 5), 2):
                        yield (
                            [base if i < a or i >= b else alt for i in range(4)],
                            [list(seed), x, y, a, b],
                        )


def run(times, inputs):
    result = []
    hard = (0, 1, 2, 3)
    for (j, records), f, g in zip(
        get("rotations"), r.get("rotations", r.XXIII), r.get("rotations"), strict=True
    ):
        paths, _ = r.menu(f, g)
        found = []
        for ids, prior in records:
            sets, tags = zip(*(r.keys(paths[i]) for i in ids))
            parents = {h[1] for t in tags for h in t} - {0}
            counts = [0] * 4
            best = [None, None]
            for slots, recipe in variants(parents, sorted(parents - sets[0])):
                cc = [s | t for s, t in zip(sets, slots)]
                load = sum(len(s - cc[i - 1]) for i, s in enumerate(cc))
                counts[0] += 1
                if load > 10:
                    continue
                counts[1] += 1
                _, _, seed = r.test(tags, cc, hard, None, {})
                miss, _, after = r.test(tags, cc, hard, None, seed)
                assert seed == after
                if miss + load > 10:
                    continue
                idx = int(len(recipe) > 1)
                counts[2 + idx] += 1
                score = [max(map(len, cc)), miss + load, load, recipe]
                if not best[idx] or score < best[idx][:4]:
                    cold, log = r.test(tags, cc, hard)
                    best[idx] = score + [cold, log, sorted(seed)]
            found.append([ids, counts, best])
        result.append([j, found])
    return result
