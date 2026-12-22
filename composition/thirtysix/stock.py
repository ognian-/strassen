"""One three-event permutation with one charged external value."""

from ..thirtythree.stock import s, earlier
from itertools import permutations, combinations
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

    counts = Counter()
    out = []
    for j in range(len(ops) - 2):
        for order in permutations(range(j, j + 3)):
            seq = list(range(len(ops)))
            seq[j : j + 3] = order
            status, k, need = check(seq)
            if status != "missing":
                continue
            trials = []
            for m in range(k + 1, len(seq)):
                if not set(need) & set(ops[seq[m]][1]):
                    continue
                for pos in range(k + 1):
                    alt = seq[:]
                    alt.insert(pos, alt.pop(m))
                    # Keep at least one original inversion of the failed triple.
                    producer = seq[m]
                    for cons in range(len(ops)):
                        if cons == producer or not set(ops[cons][0]) & set(
                            ops[producer][1]
                        ):
                            continue
                        for later in range(pos + 1, len(alt)):
                            ids = alt[:]
                            at = ids.index(cons)
                            if at == later:
                                continue
                            ids.insert(later, ids.pop(at))
                            if not any(
                                a > b and ids.index(a) < ids.index(b)
                                for a, b in combinations(order, 2)
                            ):
                                continue
                            z = check(ids)
                            counts[z[0]] += 1
                            if z[0] == "sealed":
                                trials.append([z[1], producer, cons, pos, later, z[2]])
            out.append([seq, k, need, len(trials), min(trials, default=None)])
    return dict(counts=counts, repairs=out)
