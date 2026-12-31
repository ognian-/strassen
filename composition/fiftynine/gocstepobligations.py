"""Common priorities over alternative products at all eight deadlines."""

from itertools import product

from ..fiftyseven.choicesbase import normalized, past


def feasible(count, banks):
    kinds = tuple(dict.fromkeys(banks))
    offers = sorted({x for t in kinds for x in t})
    winners = []
    population = []

    def acyclic(E):
        remaining = set(offers)
        while remaining:
            heads = remaining - {b for a, b in E if a in remaining}
            if not heads:
                return False
            remaining -= heads
        return True

    inclusions = {(x, y) for x in offers for y in offers if x != y and y & x == y}
    for V in product(*kinds):
        row = [V[kinds.index(t)] for t in banks]
        E = sorted({(x, y) for x, t in zip(V, kinds, strict=True) for y in t if x != y})
        # Lexicographic elimination with one class of surviving obligations.
        actions = []
        for p in sorted(range(1, 1 << count), key=lambda p: p.bit_count()):
            pro = sum(1 << j for j, (x, y) in enumerate(E) if x & p and not y & p)
            con = sum(1 << j for j, (x, y) in enumerate(E) if y & p and not x & p)
            if pro:
                actions.append((p, pro, con))
        debt = (1 << len(E)) - 1
        word = []
        barriers = []
        for k in range(1, count + 1):
            while debt:
                action = next(
                    (
                        (p, r)
                        for p, r, s in actions
                        if p.bit_count() <= k and debt & r and not debt & s
                    ),
                    None,
                )
                if action is None:
                    break
                p, r = action
                word.append(p)
                debt &= ~r
            if not debt:
                assert all(
                    x == max(t, key=lambda z: tuple(bool(p & z) for p in word))
                    for x, t in zip(V, kinds, strict=True)
                )
                winners.append([k, row, word, barriers])
                break
            barriers.append([E[j] for j in range(len(E)) if debt >> j & 1])
        assert acyclic(inclusions | set(E)) == (debt == 0)
        population.append(row)
    return [
        [sum(v[0] <= k for v in winners) for k in range(1, count + 1)],
        len(population),
        winners,
    ]


def run(times=None, inputs=None):
    rows = {}
    for i, board in enumerate(past(58, "choicesgates")["priority"], 1):
        keys = []
        for _, _, _, _, F, _ in board["panels"]:
            keys.append(
                tuple(j for j in F if not any(j != z and j & z == j for z in F))
            )
        rows.setdefault((len(board["actions"]), tuple(keys)), []).append(i)
    output = []
    for (count, banks), ids in rows.items():
        ans = feasible(count, banks)
        assert ans[0][0] == (19 if ids[0] in (24, 27) else 3 if ids[0] == 28 else 4)
        output.append([ids, banks, *ans])
    return normalized(output)
