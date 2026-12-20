"""Cyclic and cold tours through the subset witnesses, with optional retention."""

from collections import Counter
from functools import cache
from itertools import product
from ..twentythree.targets import compile_path
from .common import get, XXIII


@cache
def save(spare, gaps):
    # Retain an item between consecutive requests or pay for a fresh load.
    if not gaps:
        return 0
    (mask, n), *rest = gaps
    room = min(s for i, s in enumerate(spare) if mask >> i & 1)
    return max(
        j
        + save(tuple(s - j * (mask >> i & 1) for i, s in enumerate(spare)), tuple(rest))
        for j in range(min(n, room) + 1)
    )


def loads(demand, cap, cyclic):
    counts = Counter(
        sum(1 << j for j, v in enumerate(demand) if x in v) for x in set.union(*demand)
    )
    return solve(tuple(sorted(counts.items())), cap, cyclic)


@cache
def solve(counts, cap, cyclic):
    gaps = Counter()
    pay = 0
    spare = [cap] * 4
    for m, n in counts:
        hits = [i for i in range(4) if m >> i & 1]
        for j in hits:
            spare[j] -= n
        if cyclic:
            hits.append(4 + hits[0])
        else:
            pay += n
        for a, b in zip(hits, hits[1:]):
            if b > a + 1:
                pay += n
                gaps[sum(1 << (j % 4) for j in range(a + 1, b))] += n
    assert min(spare) >= 0
    retain = save(tuple(spare), tuple(sorted(gaps.items())))
    return pay - retain, pay


def keys(path):
    anc = {0: ()}
    for x, y, m in path:
        anc[y] = (anc[x], x, y, m)
    del anc[0]
    return set(anc), set(anc.values())


def menu(face, old):
    paths = {}

    def add(t):
        # Ordered operation lists are physical programs.
        paths.setdefault(tuple(map(tuple, t)), len(paths))

    for _, _, t in face["subsets"]:
        add(t)
    for i, programs in enumerate(old["programs"]):
        k = old["wire"]["example"][i]
        _, _, y, x, m = next(z for z in programs if z[0] == k)
        add(zip(x, y, m))
    menu = []
    for graph in face["graphs"]:
        v = []
        for path, j in paths.items():
            if all(m in graph for x, y, m in path):
                _, _, a = compile_path(graph, path)
                assert {face["p"], face["q"], face["z"]} <= a.keys()
                v.append(j)
        menu.append(v)
    return list(paths), menu


def run(times, inputs):
    result = []
    for face, old in zip(get("rotations", XXIII), get("rotations"), strict=True):
        k = old["k"]
        paths, options = menu(face, old)
        obs = list(map(keys, paths))
        costs = {}
        for ids in product(*options):
            add = sum(len(paths[i]) - k for i in ids)
            for mode, name in enumerate(("values", "wire")):
                vs = [obs[i][mode] for i in ids]
                for cycle in (False, True):
                    for cap in (k + 1, k + 2):
                        v, u = loads(vs, cap, cycle)
                        if cap == k + 1:
                            assert u == sum(
                                len(s - vs[i - 1]) if i or cycle else len(s)
                                for i, s in enumerate(vs)
                            )
                        for keep, n in ((0, u), (cap - k, v)):
                            if not keep and cap > k + 1:
                                continue
                            for fee in (1, 2):
                                key = f"{name}/{int(cycle)}/{keep}/{fee}"
                                score = fee * n + add
                                if key not in costs or costs[key][0] > score:
                                    costs[key] = [score, []]
                                if costs[key][0] == score:
                                    costs[key][1].append([ids, add, n])
        assert costs["wire/1/0/1"][0] <= min(4, old["wire"]["cost"])
        result.append(
            dict(
                z=face["z"],
                k=k,
                paths=paths,
                options=options,
                costs=costs,
                baseline={
                    name: [old[name]["cost"], old[name]["total"]]
                    for name in ("wire", "values")
                },
            )
        )
    return result
