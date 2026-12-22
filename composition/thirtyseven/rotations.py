"""One calendar certified against each of its four own graphs."""

from ..twentyfive.rotations import get, XXIII, menu
from ..thirtythree.rotations import keys, test, r
from itertools import product, combinations


def run(times, inputs):
    result = []
    for j, (f, g, prior) in enumerate(
        zip(
            get("rotations", XXIII),
            get("rotations"),
            r.get("rotations", r.XXVI),
            strict=True,
        )
    ):
        paths, M = menu(f, g)
        records = []
        old = {tuple(tuple(map(tuple, p)) for p in w) for w in prior["witnesses"]}
        for ids in product(*M):
            if tuple(paths[i] for i in ids) in old:
                continue
            sets, tags = zip(*(keys(paths[i]) for i in ids))
            alltags = set().union(*tags)
            parents = sorted(({h[1] for h in alltags} - {0}) - sets[0])
            prices = []
            for n in range(3):
                offers = []
                for chosen in combinations(parents, n):
                    for requests in product(
                        *(
                            sorted([h for h in alltags if h[2] == x], key=str)
                            for x in chosen
                        )
                    ):
                        seed = {h[2]: h for h in tags[0]}

                        def install(t):
                            if not t:
                                return True
                            if t[2] in seed:
                                return seed[t[2]] == t
                            if not install(t[0]):
                                return False
                            seed[t[2]] = t
                            return True

                        if not all(map(install, requests)):
                            continue
                        spare = set(seed) - sets[0]
                        if len(spare) != n:
                            continue
                        cc = [s | spare for s in sets]
                        miss, _, after = test(tags, cc, (0, 1, 2, 3), None, seed)
                        if after != seed:
                            continue
                        warm = sum(len(u - cc[k - 1]) for k, u in enumerate(cc)) + miss
                        cold = test(tags, cc, (0, 1, 2, 3))[0]
                        offers.append(
                            [warm, max(map(len, cc)), sorted(spare), cold, miss]
                        )
                prices.append(min(offers, default=None))
            if prices[-1]:
                records.append([ids, prices])
        result.append([j, records])
    return result
