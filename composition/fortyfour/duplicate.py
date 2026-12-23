"""Split a competing live term just before the collision and restore it later."""

from collections import Counter

from ..fortythree import stock
from .common import get


def run(times, inputs):
    s = stock.s
    p = s.prior
    trials = Counter()
    solutions = []

    def duplicate(seq, k, bank, near):
        trials["collisions"] += 1
        live = set(bank.live)
        for a, b in seq[:k]:
            live.difference_update(a)
            live.update(b)
        a, b = seq[k]
        other = {s.column(t) for t in b}
        for h in sorted(live - set(a) - bank.sealed - {bank.G, bank.Z}):
            if s.column(h) not in other:
                continue
            trials["donors"] += 1
            for i in range(3):
                for y in near.get(h[i], ()):
                    z = p.old.sub(h[i], y)
                    if y >= z:
                        continue
                    edit = p.split((h, p.old.replace(h, i, y), p.old.replace(h, i, z)))
                    undo = (edit[1], edit[0])
                    trials["splits"] += 1
                    state = live.copy()
                    for j, (take, give) in enumerate([edit, *seq[k:]], k):
                        if set(take) - state:
                            break
                        state.difference_update(take)
                        if len({s.column(v) for v in state.union(give)}) != len(
                            state
                        ) + len(give):
                            break
                        state.update(give)
                        if j == k or set(undo[0]) - state:
                            continue
                        trials["restores"] += 1
                        rest = state.copy()
                        for take, give in [undo, *seq[j:]]:
                            if set(take) - rest:
                                break
                            rest.difference_update(take)
                            if len({s.column(v) for v in rest.union(give)}) != len(
                                rest
                            ) + len(give):
                                break
                            rest.update(give)
                        else:
                            steps = [*seq[:k], edit, *seq[k:j], undo, *seq[j:]]
                            bank.hydrate(steps)
                            solutions.append([k, j, steps])

    stock.run(times, inputs, duplicate)
    assert trials["collisions"] == next(
        n for (d, k), n in get("stock")["results"][-1][1] if k == "duplicate"
    )
    return dict(trials=trials, solutions=solutions)
