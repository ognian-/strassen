"""One protected extra product until the first absent read."""

from collections import Counter

from ..fortythree import stock


def run(times, inputs):
    s = stock.s
    p = s.prior
    trials = Counter()
    examples = []

    def visit(seq, k, bank, near):
        live = set(bank.live)
        for a, b in seq[:k]:
            live.difference_update(a)
            live.update(b)
        collision = set(map(s.column, seq[k][1]))
        available = sorted(live - set(seq[k][0]) - bank.sealed - {bank.G, bank.Z})
        for h in available:
            if s.column(h) not in collision:
                continue
            for g in available:
                if h == g:
                    continue
                for join in s.joins(h, g):
                    mid = join[1][0]
                    rest = live - set(join[0])
                    if any(s.column(t) == s.column(mid) for t in rest):
                        continue
                    trials["joins"] += 1
                    for i in range(3):
                        for y in near[mid[i]]:
                            z = p.old.sub(mid[i], y)
                            if y >= z:
                                continue
                            split = p.split(
                                (
                                    mid,
                                    p.old.replace(mid, i, y),
                                    p.old.replace(mid, i, z),
                                )
                            )

                            # Preserve a second copy in a dedicated overflow
                            # slot until the first absent read. The exact
                            # complement is mid minus this retained product.
                            if not set(split[1]) & set(join[0]):
                                continue
                            state = rest | {mid}
                            at = None
                            for j, (a, b) in enumerate(seq[k:]):
                                if set(a) - state and at is None and mid in state:
                                    at = k + j
                                    state.remove(mid)
                                    if (
                                        len(set(map(s.column, state.union(split[1]))))
                                        != len(state) + 2
                                    ):
                                        extra = set(split[1]) & set(join[0])
                                        if not any(
                                            len(
                                                set(
                                                    map(
                                                        s.column,
                                                        state.union(
                                                            set(split[1]) - {old}
                                                        ),
                                                    )
                                                )
                                            )
                                            == len(state) + 1
                                            and old in a
                                            for old in extra
                                        ):
                                            trials["split collision"] += 1
                                            break
                                        trials["extra slot"] += 1
                                    state.update(split[1])
                                if set(a) - state:
                                    trials["missing"] += 1
                                    break
                                state -= set(a)
                                if len(set(map(s.column, state.union(b)))) != len(
                                    state
                                ) + len(b):
                                    trials["collision"] += 1
                                    break
                                state.update(b)
                            else:
                                if at is None:
                                    continue
                                steps = (
                                    seq[:k] + [join] + seq[k:at] + [split] + seq[at:]
                                )
                                proof = {"steps": steps}
                                trials["completed"] += 1
                                if not examples:
                                    examples.append(proof["steps"])

    stock.run(times, inputs, visit)
    return {"counts": dict(trials), "examples": examples}
