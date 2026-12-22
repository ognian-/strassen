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

    def visit(seq, depth, history):
        status, k, need = check(seq)
        counts[depth, status] += 1
        if status == "sealed":
            return [history, k, need]
        if depth == 2 or status != "missing" or len(need) > 2 - depth:
            return
        live = set(bank.live)
        for i in seq[:k]:
            live.difference_update(ops[i][0])
            live.update(ops[i][1])
        for B in sorted(need):
            for D in sorted(live - bank.sealed - {bank.G, bank.Z}):
                dif = [j for j in range(3) if B[j] != D[j]]
                if len(dif) != 1:
                    continue
                q = dif[0]
                E = p.old.replace(D, q, p.old.sub(D[q], B[q]))
                if E[q] not in near.get(D[q], ()):
                    continue
                for restore in s.joins(B, E):
                    if restore[1][0] != D:
                        continue
                    z = len(ops)
                    ops.extend([p.split((D, B, E)), restore])
                    try:
                        for d in range(k + 1, len(seq) + 1):
                            if not any(B in ops[x][1] for x in seq[k + 1 : d]):
                                continue
                            plan = seq[:k] + [z] + seq[k:d] + [z + 1] + seq[d:]
                            res = visit(plan, depth + 1, history + [[k, d, D, B, E]])
                            if res:
                                return res
                    finally:
                        del ops[z:]

    for start in range(len(ops) - 3):
        for order in permutations(range(start, start + 4)):
            seq = list(range(len(ops)))
            seq[start : start + 4] = order
            status, k, need = check(seq)
            if status != "missing":
                continue
            inversions = sum(x > y for i, x in enumerate(order) for y in order[i + 1 :])
            out.append([start, order, inversions, len(need), visit(seq, 0, [])])
    return dict(counts=sorted(counts.items()), repairs=out)
