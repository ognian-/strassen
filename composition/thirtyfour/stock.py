"""One three-event permutation with one charged external value."""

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
    counts = Counter()
    choices = []
    for j in range(len(ops) - 2):
        for order in permutations(range(j, j + 3)):
            seq = ops[:j] + [ops[i] for i in order] + ops[j + 3 :]
            live = set(bank.live)
            heights = []
            for take, give in seq:
                if not set(take) <= live:
                    counts["missing"] += 1
                    break
                live.difference_update(take)
                if len({s.column(v) for v in live.union(give)}) != len(live) + len(
                    give
                ):
                    counts["duplicate"] += 1
                    break
                live.update(give)
                heights.append(len(live))
            else:
                if len(live) != 31:
                    continue
                proof = bank.hydrate(seq)
                steps = [hydrate_bridge_node(v) for v in proof["steps"]]
                if not p.old.prior.selector(binding, interfaces, t, steps):
                    continue
                counts["sealed"] += 1
                for a, (_, give) in enumerate(seq):
                    for x in give:
                        if x in bank.sealed | {bank.G, bank.Z}:
                            continue
                        b = next(
                            (k for k in range(a + 1, len(seq)) if x in seq[k][0]), None
                        )
                        if b is None:
                            continue
                        for ret in range(a + 1, b + 1):
                            ledger = [h - (a <= i < ret) for i, h in enumerate(heights)]
                            choices.append(
                                [
                                    max(ledger[:-1]),
                                    1 + int(ret < b),
                                    j,
                                    order,
                                    a,
                                    ret,
                                    b,
                                    x,
                                    ledger,
                                ]
                            )
    return dict(
        counts=counts,
        total=len(choices),
        best=min(choices),
        changed=min((q for q in choices if list(q[3]) != sorted(q[3])), default=None),
    )
