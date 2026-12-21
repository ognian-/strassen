"""One merge and a different split strictly before final delivery."""

from collections import Counter
from itertools import combinations

from ..twentynine.ownership import s
from .common import earlier


def run(times, inputs):
    from plan29_input import hydrate_bridge_node

    p = s.prior
    binding, interfaces, t, nodes, initial, _, _, interface = p.old.prior.setup()
    bank = p.prior.Search(nodes, initial, interface)
    before = earlier("stock")["result"]["examples"]["two/2"][0]
    ops = [p.prior.fixed(hydrate_bridge_node(v)) for v in before["steps"]]
    near = p.old.graph()[1]
    forbidden = set(map(s.rule, ops))
    live = set(bank.live)
    counts = Counter()
    example = None
    for j, (take, give) in enumerate(ops):
        exposed = live - bank.sealed - {bank.G, bank.Z}
        # Only use surplus outputs, preserving both original consumptions.
        exposed -= set(x for a, b in ops[j:] for x in a)

        def candidates():
            def splits(h):
                for i in range(3):
                    for y in near[h[i]]:
                        z = p.old.sub(h[i], y)
                        if y < z:
                            yield p.split(
                                (h, p.old.replace(h, i, y), p.old.replace(h, i, z))
                            )

            for a, b in combinations(sorted(exposed), 2):
                counts["pairs"] += 1
                for join in s.joins(a, b):
                    for split in splits(join[1][0]):
                        yield join, split
            if len(live) >= 30:
                return
            for a in sorted(exposed):
                for split in splits(a):
                    counts["splits"] += 1
                    for y in split[1]:
                        for b in sorted(exposed - {a}):
                            for join in s.joins(y, b):
                                counts["cross"] += 1
                                yield split, join

        for first, second in candidates():
            if s.rule(first) in forbidden or s.rule(second) in forbidden | {
                s.rule(first)
            }:
                continue
            counts["revision"] += 1
            seq = ops[:j] + [first, second] + ops[j:]
            active = set(bank.live)
            for u, v in seq:
                if not set(u) <= active:
                    break
                active.difference_update(u)
                if len(set(map(s.column, active.union(v)))) != len(active) + len(v):
                    break
                active.update(v)
            else:
                counts["inventory"] += 1
                proof = bank.hydrate(seq)
                steps = [hydrate_bridge_node(v) for v in proof["steps"]]
                if not p.old.prior.selector(binding, interfaces, t, steps):
                    continue
                available = [
                    i
                    for i, x in enumerate(seq[-1][1])
                    if x not in bank.sealed | {bank.G, bank.Z}
                ]
                if not available:
                    continue
                counts["selected"] += 1
                assert max(proof["heights"][:-1]) <= 30 and proof["heights"][-1] == 31
                if not example:
                    example = [
                        j,
                        first,
                        second,
                        available,
                        proof["heights"],
                        proof["guards"],
                    ]
        live.difference_update(take)
        live.update(give)
    return dict(counts=counts, example=example)
