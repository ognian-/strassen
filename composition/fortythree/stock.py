"""Repair four-event permutations with a shared external conversion."""

from collections import Counter

from ..thirtythree.stock import earlier, s


def run(times, inputs, duplicate=None, *, normalize=False, audit=None):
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
        if status == "duplicate" and duplicate is not None:
            duplicate([ops[i] for i in seq], k, bank, near)
        if status == "sealed":
            return [history, k, need]
        if depth == limit or status != "missing":
            return
        live = set(bank.live)
        for i in seq[:k]:
            live.difference_update(ops[i][0])
            live.update(ops[i][1])
        # Include every earlier live set, even values no longer live at k.
        donors = set(bank.live)
        for i in seq[:k]:
            donors.update(ops[i][1])
        partners = donors | {v for i in seq for v in ops[i][1]}
        for B in sorted(need):
            for D in sorted(donors - bank.sealed - {bank.G, bank.Z}):
                dif = [j for j in range(3) if B[j] != D[j]]
                if len(dif) != 1:
                    continue
                q = dif[0]
                E = p.old.replace(D, q, p.old.sub(D[q], B[q]))
                if E[q] not in near.get(D[q], ()):
                    continue
                if normalize:
                    # The split normalizes this complement. LII also gives
                    # the restore and its inventory test the same coordinates.
                    E = p.signed(E)
                for restore in sorted(
                    set(s.joins(B, E))
                    | {
                        z
                        for x in [B, E]
                        for y in partners
                        if x != y
                        for z in s.joins(x, y)
                    }
                ):
                    if restore[1][0] != D:
                        extra.add((D, B, E, restore))

                    if restore[1][0] != D or history:
                        # The net signed multiplicity vector of the two edits
                        # must vanish for a single exact restore.
                        if limit == 1:
                            continue
                        if depth and history:
                            delta = Counter()
                            for _, _, d0, b0, e0, join in history + [
                                [0, 0, D, B, E, restore]
                            ]:
                                delta.update([b0, e0, *join[1]])
                                delta.subtract([d0, *join[0]])
                            if any(delta.values()):
                                continue
                    z = len(ops)
                    ops.extend([p.split((D, B, E)), restore])
                    try:
                        for d in range(k + 1, len(seq) + 1):
                            if not any(B in ops[x][1] for x in seq[k + 1 : d]):
                                continue
                            openings = range(k + 1)
                            for u in openings:
                                plan = seq[:u] + [z] + seq[u:d] + [z + 1] + seq[d:]
                                res = visit(
                                    plan,
                                    depth + 1,
                                    history + [[u, d, D, B, E, restore]],
                                )
                                if res:
                                    return res
                    finally:
                        del ops[z:]

    from ..fortytwo.common import get

    start, order, _inv, _n, _ = next(
        row for row in get("stock")["repairs"] if not row[-1]
    )
    seq = list(range(len(ops)))
    seq[start : start + 4] = order
    trace = []
    live = set(bank.live)
    for i in seq:
        take, give = ops[i]
        trace.append([i, sorted(live), sorted(set(take) - live), sorted(give)])
        if set(take) - live:
            break
        live.difference_update(take)
        live.update(give)
    extra = set()
    for limit in [1, 2]:
        counts.clear()
        sol = visit(seq, 0, [])
        out.append([limit, sorted(counts.items()), sol])
    if audit is not None:
        audit(
            bank, near, lambda word: p.old.prior.selector(binding, interfaces, t, word)
        )
    return {"order": seq, "trace": trace, "results": out, "alternatives": sorted(extra)}
