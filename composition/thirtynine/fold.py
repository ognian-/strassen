"""Read the order once, or close the first three free insertions forever."""

from collections import Counter
from itertools import combinations
from ..shared_fold import BITS, intersections, ORDERS, groups, image
from .common import get, past


def join(cells):
    A, B = [
        list(map(frozenset, t["maximal"])) + [frozenset()] for t in past(37, "fold")
    ]
    same = set(A) & set(B)
    idx = {B.index(g): A.index(g) for g in same}
    for i, g in enumerate(A):
        if g in same:
            continue
        for j, h in enumerate(B):
            if h in same:
                continue
            if h == image(g, 2) or g == image(h, 256):
                idx[j] = i
    assert [A[i] for i in range(229) if i not in idx.values()] == [{252}]
    idx[B.index({221})] = A.index({252})
    assert A[71] == B[71] == {121}
    idx[71], idx[228] = 228, 71
    assert set(idx.values()) == set(range(229))
    U, V = get("fold")
    H = [r[:] for r in U["table"]]
    for j, i in idx.items():
        if i != 71:
            H[i][8] = idx[V["table"][j][8]]
    seen = [set() for _ in H]
    inputs = []
    for (x, y), q, where in zip(ORDERS, [U, V], [range(229), idx], strict=True):
        state = {(where[i], v) for i, v in q["layers"][0]}
        initial = [min(i for i, w in state if w == v) for v in range(512)]
        inputs.append(initial)
        for letters in ([x], [y], BITS, BITS, []):
            for i, v in state:
                seen[i].add(v)
            state = {(H[i][BITS.index(e)], v | e) for i, v in state for e in letters}
    assert all(g and all(intersections(g, cells)) for g in seen)
    return dict(
        size=len(H),
        table=H,
        second=[idx[i] for i in range(229)],
        initial=inputs,
        changed=[v for v in range(512) if inputs[0][v] != inputs[1][v]],
        outputs=list(map(sorted, seen)),
    )


def close(blocks, cells, order):
    masks = sorted({258 | a | b | c for a in BITS for b in BITS for c in BITS})

    def compatible(q):
        return all(all(intersections(image(q, m), cells)) for m in masks)

    pack = set()
    bad = []
    for g in blocks:
        if compatible(g):
            pack.add(g)
            continue
        bad.append(
            [
                sorted(g),
                next(m for m in masks if not all(intersections(image(g, m), cells))),
            ]
        )
        local = set()
        for r in range(len(g) - 1, 0, -1):
            for u in combinations(g, r):
                q = frozenset(u)
                if not any(q < h for h in local) and compatible(q):
                    local.add(q)
        pack |= local
    G = sorted((g for g in pack if not any(g < h for h in pack)), key=sorted)
    cnt = Counter(x for g in G for x in g)
    assert len(cnt) == 512 and all(all(intersections(g, cells)) for g in G)
    private = [min(x for x in g if cnt[x] == 1) for g in G]
    hist = Counter()
    for a, b in combinations(private, 2):
        m = next(
            m
            for m in [0, *order, *masks]
            if any(not (r[a | m] & r[b | m]) for r in cells)
        )
        hist[m] += 1
    H = []
    for g in G:
        row = []
        for e in BITS:
            q = image(g, e if e in order else 258 | e)
            # When order is fixed the second letter can only be
            # reached with the first bit set.
            if len(order) == 1 and e == (258 ^ order[0]):
                q = image(g, 258)
            row.append(next((i for i, h in enumerate(G) if q <= h), None))
        H.append(row)
    return dict(
        size=len(G),
        private=private,
        separators=sorted(hist.items()),
        groups=list(map(sorted, G)),
        table=H,
        third=bad,
    )


def run(times, inputs):
    cells = past(24, "dispatch")["cells"]
    joint = close(groups(), cells, [2, 256])
    assert all(None not in row for row in joint["table"])
    return dict(
        join=join(cells),
        common=joint,
        oriented=[
            close(list(map(frozenset, q["maximal"])), cells, [q["order"][0]])
            for q in past(37, "fold")
        ],
    )
