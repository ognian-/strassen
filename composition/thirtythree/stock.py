"""One merge and a different split strictly before final delivery."""

from collections import Counter
from itertools import combinations

from ..thirty.common import earlier
from ..twentynine.ownership import s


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
    delivery = []
    adjacent = []
    failures = []
    # Send a live, nonprotected output to the exterior. Read it directly
    # at its consuming step and keep charging for the outside slot.
    for j, (_, give) in enumerate(ops):
        for x in give:
            if x in bank.sealed | {bank.G, bank.Z}:
                continue
            for k in range(j + 1, len(ops)):
                if x in ops[k][0]:
                    heights = before["heights"][:]
                    assert len(heights) == len(ops)
                    for a in range(j, k):
                        heights[a] -= 1
                    assert all(
                        a + (j <= i < k) == b
                        for i, (a, b) in enumerate(zip(heights, before["heights"]))
                    )
                    for ret in range(j + 1, k + 1):
                        trace = [
                            h - (j <= i < ret) for i, h in enumerate(before["heights"])
                        ]
                        delivery.append(
                            [j, k, ret, x, trace, 1 + int(ret < k), max(trace[:-1])]
                        )
                    break
    for j, (take, give) in enumerate(ops):
        exposed = live - bank.sealed - {bank.G, bank.Z}
        needed = set(x for a, b in ops[j:] for x in a)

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
            produced = (set(first[1]) - set(second[0])) | set(second[1])
            if not produced & needed:
                continue
            counts["feeding"] += 1
            for pos in range(j, len(ops)):
                tail = ops[j:pos] + ops[pos + 1 :]
                for which, order in enumerate(
                    [(ops[pos], first, second), (first, ops[pos], second)]
                ):
                    counts["retimed"] += 1
                    seq = ops[:j] + list(order) + tail
                    for a in range(len(seq) - 1):
                        for b in range(max(a - 1, 0), min(a + 2, len(seq) - 1)):
                            if a == b:
                                continue
                            copy = seq[:]
                            for u in (a, b):
                                copy[u], copy[u + 1] = copy[u + 1], copy[u]
                            act = set(bank.live)
                            for i, (ins, outs) in enumerate(copy):
                                if not set(ins) <= act:
                                    reason = "missing"
                                    break
                                act.difference_update(ins)
                                if len(set(map(s.column, act.union(outs)))) != len(
                                    act
                                ) + len(outs):
                                    reason = "collision"
                                    break
                                act.update(outs)
                                if len(act) > 30 and i + 1 < len(copy):
                                    reason = "overflow"
                                    break
                            else:
                                reason = "live"
                            adjacent.append([j, pos, which, a, b, i, reason])
                    active = set(bank.live)
                    for step, (u, v) in enumerate(seq):
                        if not set(u) <= active:
                            failures.append(
                                [
                                    j,
                                    pos,
                                    which,
                                    step,
                                    "missing",
                                    sorted(set(u) - active),
                                ]
                            )
                            break
                        active.difference_update(u)
                        if len(set(map(s.column, active.union(v)))) != len(
                            active
                        ) + len(v):
                            failures.append([j, pos, which, step, "collision", v])
                            break
                        active.update(v)
                        if len(active) > 30 and step + 1 < len(seq):
                            failures.append(
                                [j, pos, which, step, "overflow", len(active)]
                            )
                            break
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
                        assert (
                            max(proof["heights"][:-1]) <= 30
                            and proof["heights"][-1] == 31
                        )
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
    return dict(
        counts=counts,
        adjacent=adjacent,
        failures=failures,
        example=example,
        delivery=delivery,
        heights=before["heights"],
    )
