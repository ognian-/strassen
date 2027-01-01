"""Small graph certificate excluding nine arbitrary linear observations."""

from itertools import combinations, product
from math import lcm

from ._write import emit

EDGES = tuple(combinations(range(8), 2))
DEN = lcm(*range(1, 10))
LOSS = (0, 19, 35, 45, 52, 55, 55, 55, 55)
AV = [sum(LOSS[: k + 1]) * DEN // (k + 1) for k in range(9)]


def relabel(g):
    # Sort by degree and neighbor data. Deduplication only uses equality
    # of the resulting tuples. Isomorphic copies may remain.
    a = [[0] * 8 for _ in range(8)]
    for i, j in g:
        a[i][j] += 1
        a[j][i] += 1
    d = [sum(l) for l in a]
    c = [
        (d[i], tuple(sorted((b, d[j]) for j, b in enumerate(l) if b)))
        for i, l in enumerate(a)
    ]
    lab = tuple(sorted(range(8), key=c.__getitem__, reverse=True))
    nc = [0] * 8
    for i, j in enumerate(lab):
        nc[j] = i
    return tuple(sorted((min(nc[i], nc[j]), max(nc[i], nc[j])) for i, j in g))


def loss(g):
    deg = [0] * 8
    for i, j in g:
        deg[i] += 1
        deg[j] += 1
    return sum(AV[len(g) - deg[i] - deg[j] + g.count((i, j))] for i, j in g)


def eight_left(unseen):
    # The all-zero word is always hit. A missing word and its negative
    # are available tests on the quotient.
    if not unseen:
        return True
    for t, r in enumerate((0, 0, 0, 51, 38, 21, 18, 11, 23)):
        if r >= 2 * len(unseen):
            for a in combinations(range(8), t):
                if all(
                    not sum(v[i] for i in a)
                    and any(v[i] for i in range(8) if i not in a)
                    for v in unseen
                ):
                    return True
    return False


def run():
    words = [
        v
        for v in product((-1, 0, 1), repeat=8)
        if sum(v) == 0 and v < tuple(-x for x in v)
    ]
    avoid = {
        e: sum(1 << j for j, v in enumerate(words) if v[e[0]] + v[e[1]] != 0)
        for e in EDGES
    }
    gs = {()}
    sizes = []
    for _ in range(8):
        gs = {relabel(g + (e,)) for g in gs for e in EDGES if g.count(e) < 3}
        sizes.append(len(gs))
    nine = set()
    eight = []
    left8 = 0
    for g in gs:
        m = (1 << len(words)) - 1
        for e in g:
            m &= avoid[e]
        if loss(g) <= 72 * DEN:
            left8 += 1
            if eight_left([v for i, v in enumerate(words) if (m >> i) & 1]):
                eight.append(g)
        for e in EDGES:
            if not (m & avoid[e]) and g.count(e) < 3 and loss(g + (e,)) <= 162 * DEN:
                nine.add(relabel(g + (e,)))
    assert (
        len(eight) == 1 and all(i == 0 for i, j in eight[0]) and len(set(eight[0])) == 7
    )
    for g in nine:
        assert all((0, j) in g for j in range(1, 8))
        marked = {j for j in range(1, 8) if g.count((0, j)) > 1}
        for i, j in g:
            if i:
                marked.update((i, j))
        assert len(marked) <= 3
    return {
        "sizes": sizes,
        "loss_survivors_eight": left8,
        "eight": sorted(eight),
        "nine": sorted(nine),
        "average_numerators": AV,
        "denominator": DEN,
    }


if __name__ == "__main__":
    emit(run)
