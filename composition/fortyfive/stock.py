"""Split a competing live term just before the collision and restore it later."""

from collections import Counter

from ..fortythree import stock


def run(times, inputs):
    s = stock.s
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
            # Replace adjacent partner pair h,k by a join and a re-split.
            # Conservation demands the signed complement of the new partner.
            for k0 in sorted(live - set(a) - bank.sealed - {bank.G, bank.Z, h}):
                for join in s.joins(h, k0):
                    trials["joins"] += 1
                    mid = join[1][0]
                    if s.column(mid) in other:
                        continue
                    remaining = live - set(join[0])
                    if any(s.column(x) == s.column(mid) for x in remaining):
                        continue
                    trials["legal"] += 1
                    state = remaining | {mid}
                    undo = (join[1], join[0])
                    for j, (take, give) in enumerate(seq[k:], k):
                        if set(take) - state:
                            break
                        state = state - set(take)
                        if len({s.column(v) for v in state.union(give)}) != len(
                            state
                        ) + len(give):
                            break
                        state.update(give)
                        if mid not in state:
                            continue
                        trials["attempts"] += 1
                        rest = state.copy()
                        for t, g in [undo, *seq[j + 1 :]]:
                            if set(t) - rest:
                                break
                            rest.difference_update(t)
                            if len({s.column(v) for v in rest.union(g)}) != len(
                                rest
                            ) + len(g):
                                break
                            rest.update(g)
                        else:
                            steps = [
                                *seq[:k],
                                join,
                                *seq[k : j + 1],
                                undo,
                                *seq[j + 1 :],
                            ]
                            bank.hydrate(steps)
                            solutions.append([k, j, steps])

    stock.run(times, inputs, duplicate)
    return dict(trials=trials, solutions=solutions)
