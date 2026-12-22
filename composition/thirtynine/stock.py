"""Repair four-event permutations with a shared external conversion."""

from ..thirtythree.stock import s, earlier
from itertools import permutations
from collections import Counter


def run(times, inputs):
    from plan29_input import hydrate_bridge_node

    p = s.prior
    binding, interfaces, t, nodes, initial, _, _, interface = p.old.prior.setup()
    bank = p.prior.Search(nodes, initial, interface)
    before = earlier("stock")["result"]["examples"]["two/2"][0]
    ops = [p.prior.fixed(hydrate_bridge_node(v)) for v in before["steps"]]

    def check(ids):
        live = set(bank.live)
        trace = []
        for k, i in enumerate(ids):
            take, give = ops[i]
            if set(take) - live:
                return ["missing", k, list(set(take) - live)]
            live.difference_update(take)
            if len({s.column(v) for v in live.union(give)}) != len(live) + len(give):
                return ["duplicate", k, []]
            live.update(give)
            trace.append(len(live))
        assert len(live) == 31
        proof = bank.hydrate([ops[i] for i in ids])
        steps = [hydrate_bridge_node(v) for v in proof["steps"]]
        assert p.old.prior.selector(binding, interfaces, t, steps)
        return ["sealed", max(trace[:-1]), trace]

    near = p.old.graph()[1]
    counts = Counter()
    out = []
    for j in range(len(ops) - 3):
        for order in permutations(range(j, j + 4)):
            seq = list(range(len(ops)))
            seq[j : j + 4] = order
            status, k, need = check(seq)
            if status != "missing":
                continue
            inversions = sum(a > b for h, a in enumerate(order) for b in order[h + 1 :])
            trials = []
            for m in range(k + 1, len(seq)):
                if not set(need) & set(ops[seq[m]][1]):
                    continue
                live = set(bank.live)
                for i in seq[:k]:
                    live.difference_update(ops[i][0])
                    live.update(ops[i][1])
                for B in need:
                    for D in sorted(live - bank.sealed - {bank.G, bank.Z}):
                        dif = [j for j in range(3) if B[j] != D[j]]
                        if len(dif) != 1:
                            continue
                        j = dif[0]
                        E = p.old.replace(D, j, p.old.sub(D[j], B[j]))
                        if E[j] not in near.get(D[j], ()):
                            continue
                        split = p.split((D, B, E))
                        for restore in s.joins(B, E):
                            if restore[1][0] != D:
                                continue
                            copy = ops[:]
                            ops.extend([split, restore])
                            try:
                                for delay in range(m + 1, len(seq) + 1):
                                    plan = (
                                        seq[:k]
                                        + [len(copy)]
                                        + seq[k:delay]
                                        + [len(copy) + 1]
                                        + seq[delay:]
                                    )
                                    z = check(plan)
                                    counts[z[0]] += 1
                                    if z[0] == "sealed":
                                        trials.append([z[1], m, delay, D, B, E, z[2]])
                                    if z[0] == "missing" and z[1] < delay + 1:
                                        break
                            finally:
                                ops[:] = copy
            out.append([seq, k, inversions, len(trials), min(trials, default=None)])
    return dict(counts=counts, repairs=out)
