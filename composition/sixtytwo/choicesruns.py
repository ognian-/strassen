"""Minimum paid replies on even ordinary runs with one surplus mark."""

from itertools import permutations, product
from math import comb, prod

from ._write import emit


def classify(h, mask, labelled=False):
    runs = []
    t = 1
    for i in range(h - 1):
        if mask >> i & 1:
            t += 1
        else:
            runs.append(t)
            t = 1
    runs.append(t)
    demand = [
        (i, i + 1) for i in range(2 * h - 1) if i % 2 == 0 or mask >> (i // 2) & 1
    ]
    compulsory = set()
    pairs = set()
    impossible = 0
    legal = 0
    for double in range(h):
        for rest in product(range(2), repeat=h - 1):
            selected = [
                2 * i + v for i, v in enumerate((*rest[:double], 0, *rest[double:]))
            ] + [2 * double + 1]
            if any(i not in selected and j not in selected for i, j in demand):
                continue
            for names in (
                permutations(range(h + 1)) if labelled else [tuple([0] * (h + 1))]
            ):
                legal += 1
                choices = []
                for drop in (double, h):
                    response = tuple(
                        sorted(
                            (v, a)
                            for k, (v, a) in enumerate(zip(selected, names))
                            if k != drop
                        )
                    )
                    if all(any(v in (i, j) for v, a in response) for i, j in demand):
                        choices.append(response)
                if not choices:
                    impossible += 1
                elif len(choices) == 1:
                    compulsory.update(choices)
                else:
                    pairs.add(tuple(sorted(choices)))
    # Residual choices are bipartite by the parity of the selected addresses.
    G = {}
    for x, y in sorted(pairs):
        if x in compulsory or y in compulsory:
            continue
        if sum(v for v, a in x) % 2:
            x, y = y, x
        assert sum(v for v, a in y) % 2
        G.setdefault(x, []).append(y)
    matched = {}

    def augment(x, marked):
        for y in G[x]:
            if y not in marked:
                marked.add(y)
                if y not in matched or augment(matched[y], marked):
                    matched[y] = x
                    return True
        return False

    for x in G:
        augment(x, set())
    cost = impossible + len(compulsory) + len(matched)
    if not labelled:
        size = prod(t + 1 for t in runs)
        a = runs.count(1)
        if max(runs) >= 3:
            assert impossible == sum(comb(t, 3) * (size // (t + 1)) for t in runs)
            assert cost == impossible + size
        else:
            assert cost == size - 2 ** max(a - 1, 0)
    return [h, mask, runs, legal, impossible, len(compulsory), len(matched), cost]


def run():
    data = []
    for h in range(1, 7):
        rows = [classify(h, j) for j in range(1 << (h - 1))]
        assert max(r[-1] for r in rows) == (
            5 * 2 ** (h - 3) if h >= 3 else 2 ** (h - 1)
        )
        data.extend(rows)
    complete = [classify(3, j, True) for j in range(4)]
    assert [r[-1] for r in complete] == [96, 120, 120, 120]
    return {"runs": data, "full": complete}


if __name__ == "__main__":
    emit(run)
