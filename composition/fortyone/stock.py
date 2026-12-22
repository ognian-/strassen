"""Repair four-event permutations with a shared external conversion."""

from ..thirtythree.stock import s, earlier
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
                return ["missing", k, sorted(set(take) - live)]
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
        if depth == limit or status != "missing":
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
                            openings = [k]
                            if depth:
                                openings.extend(range(min(k, history[0][0] + 1)))
                            for u in openings:
                                plan = seq[:u] + [z] + seq[u:d] + [z + 1] + seq[d:]
                                res = visit(
                                    plan, depth + 1, history + [[u, d, D, B, E]]
                                )
                                if res:
                                    return res
                    finally:
                        del ops[z:]

    from .common import get

    old = get("stock")["repairs"]
    test = next(row for row in old if row[2] == 2 and not row[4])
    for row in old:
        start, order, inv, n, sol = row
        if not sol and row != test:
            continue
        seq = list(range(len(ops)))
        seq[start : start + 4] = order
        limit = 1
        z = visit(seq, 0, [])
        if not z and sol:
            assert len(sol[0]) == 2, (start, order, n, sol[0][0][:2], check(seq)[:2])
            z = sol
        if not sol:
            limit = 2
            z = visit(seq, 0, [])
        out.append([start, order, inv, n, z])
    return dict(counts=sorted(counts.items()), repairs=out)
