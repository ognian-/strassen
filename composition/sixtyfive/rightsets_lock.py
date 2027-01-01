"""When assigning on first use binds a surviving product forever."""

from collections import defaultdict
from functools import cache
from itertools import combinations, product

from ..sixty import rightsets_rank as lx
from ._write import emit


def materials():
    D = lx.read("rightsets_basis", 64)
    C = [[tuple(v) for v in group] for group in D["components"]]
    image = {lx.FIX[1:]: (0, 0)}
    for j, S in enumerate(
        [
            (3,),
            (4, 5, 6, 8, 29),
            (13, 14),
            (11, 24, 23, 9, 10),
            (18, 15, 16, 12),
            (25, 17, 20, 19),
            (27, 26, 21, 22),
        ],
        1,
    ):
        for i in S:
            image[C[i][0]] = (0, j)
    for x in C[0]:
        image[x] = (1, 0 if x[0] == 1 else 1 + (x[0] & 1))
    for j, x in enumerate(C[1]):
        image[x] = (2, j)
    for a, L in enumerate(((0, 1, 5), (2,), (3, 4), (7, 9), (6, 8, 10))):
        for j in L:
            image[C[2][j]] = (3, a)
    for j, c in ((7, 2), (28, 4)):
        image[C[j][0]] = (3, c)
    L = [lx.decode(v[1:]) for v in lx.read("sevenlabels")["packed"]]
    L += [lx.decode(v[3]) for v in lx.read("rightsets_rank", 58)["flips"]]
    return image, L


VECTORS = ((1, 2, 4, 8, 16, 32, 64, 128), (1, 2, 3), (1, 2, 3), (1, 2, 3, 4, 5))


@cache
def dual(j, B, x):
    V = VECTORS[j]
    return next(
        v
        for v in range(1, 1 << len(B))
        if all((v & V[y]).bit_count() % 2 == (x == y) for y in B)
    )


def bases(j):
    if j in (1, 2):
        return list(combinations(range(3), 2))
    return [t for t in combinations(range(5), 3) if t not in ((0, 1, 2), (0, 3, 4))]


def strike(j, B, m, free=0):
    # m[d] = k + offset (except at the centre, where it is a constant)
    for act in product(range(3), repeat=len(m)):
        if any(s == 1 and d not in B for d, s in enumerate(act)):
            continue
        slope = offset = 0
        for d, s in enumerate(act):
            if s:
                slope += int(j != 3 or d > 0)
                offset += m[d] - int(s == 1)
        if slope > 2 or slope + offset > 1:
            continue
        for U in bases(j):
            if any(act[x] == 2 for x in U):
                continue
            if sum(act[x] == 1 and dual(j, B, x) != dual(j, U, x) for x in U) <= free:
                break
        else:
            return act, slope, offset


def retraction():
    image, L = materials()
    cards = lx.read("rightsets_basis", 64)["components"]
    P = {tuple(v) for row in cards for v in row}
    representatives = {tuple(v) for v in cards[0][:3] + cards[1]}
    representatives.update(tuple(cards[2][i]) for i in [0, 2, 3, 7, 6])
    representatives.update(tuple(cards[j][0]) for j in [3, 4, 13, 11, 18, 25, 27])
    representatives.add(lx.FIX[1:])
    assert len(P) == 50 and len(representatives) == 19
    component = {}
    lift = {}
    allrows = set()
    for W in L:
        core = all(t[1:] in representatives for t in W)
        J = defaultdict(list)
        for t in W:
            a, b = image[t[1:]]
            J[a].append(b)
        R = tuple(tuple(sorted(J[a])) for a in range(4))
        assert R[0] == tuple(range(8))
        assert all(R[j] in bases(j) for j in (1, 2, 3))
        if core:
            allrows.add(R)
        for t in W:
            a, b = image[t[1:]]
            key = (a, b, dual(a, R[a], b))
            assert component.setdefault(t, key) == key
            if core:
                assert lift.setdefault(key, t) == t
    assert len(allrows) == 72 and set(lift) == set(component.values())
    for W in L:
        assert tuple(sorted(lift[component[t]] for t in W)) in L
    return {
        "terms": [[t, s, lift[s]] for t, s in sorted(component.items())],
        "target": len(lift),
    }


def run():
    out = retraction()
    cases = []
    for j, m in [
        (1, (0, 0, 0)),
        (3, (0, 0, 0, 0, 0)),
        (3, (0, 0, 0, 1, 0)),
        (3, (1, 0, 0, 0, 0)),
        (3, (1, -1, 1, 0, 0)),
    ]:
        for B in bases(j):
            if j == 3 and 0 in B and not m[0]:
                continue
            bad = strike(j, B, m)
            assert bad
            cases.append([j, m, B, bad])
    return {
        **out,
        "obstructions": cases,
        "schedule": [
            [
                t,
                15 * t,
                13 * t + 2 * (t % 2),
                13 * t + 4 - 2 * (t % 2),
                13 * t + 2 * (t % 2) + int(t == 2),
            ]
            for t in range(1, 13)
        ],
    }


if __name__ == "__main__":
    emit(run)
