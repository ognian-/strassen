"""Cover every physical slot by a mandatory visit. Propagate its next images."""

from collections import Counter

from ..thirty.fold import BITS, P, U, good, initial


def prove(b, x, flags):
    G = initial(b, candidates=True)
    counts = Counter(v for g in G for v in g)
    assert len(counts) == 512 and len(G) == (314 if b == 4 else 308)
    A = set(U) | {x}
    L = [
        g[0]
        for g in G
        if not A.intersection(g) and all(t & b for t in g) and good(g + (x,))
    ]
    assert len(L) == 9

    def image(v, e):
        return [
            (j + 1, tuple(y | e for y in g))
            for j, g in v
            if j < 4 and (j >= 2 or e == b)
        ]

    def check(row):
        if not good(tuple(v for j, g in row for v in g)):
            return False
        for e in BITS:
            w = image(row, e)
            if w and not good(tuple(x for j, g in w for x in g)):
                return False
            for f in BITS:
                u = tuple(
                    v | e | f
                    for j, g in row
                    if j == 2 or j == 1 and e == b or j == 0 and e == f == b
                    for v in g
                )
                if u and not good(u):
                    return False
        return True

    B = [[(2, (v,))] for v in U if v != 422] + [[(2, (z,))] for z in L]
    B[1] = [(2, (391, 422))]
    for f, p in zip(flags, P):
        if not f:
            B.append([(3, p)])
        else:
            B[[z for z in U if z != 422].index(p[0])].append((3, p))
            B.append([(3, (p[0] | 8,)), (4, tuple(z | 8 for z in p))])
    # Exactly the coincidences excluded by the current branch.
    assert [
        (i, j) for j, v in enumerate(B) for i, u in enumerate(B[:j]) if check(v + u)
    ] == [(i, 22 + k) for k, i in enumerate((5, 12)) if not flags[k]]
    outs = []
    for g in G:
        left = tuple(
            v
            for v in g
            if counts[v] == 1 and not any(check(a + [(0, (v,))]) for a in B)
        )
        if left:
            outs.append([(0, left)])
    T = B + outs
    if b != 4 and len(T) == 308:
        slots = [h for h in B if check(h + [(0, (121,))])]
        assert len(slots) == 1
        assert all(
            not any(121 in g and set(g) & set(w) for g in G) for [(i, w)] in outs
        )
        slots[0].append((0, (121,)))

    def extend(u, h):
        if not check(u):
            return False
        if not h:
            return True
        for e in dict.fromkeys((b, 2, 128, 256, *BITS)):
            w = image(u, e)
            if w and not any(extend(v + w, h - 1) for v in T):
                return False
        return True

    targets = [[v for v in T if extend(v + [(2, (x,))], h)] for h in range(4)]
    prev = [
        w
        for w in T
        if check(w + [(1, (x,))])
        and any(check(v + image(w + [(1, (x,))], b)) for v in targets[-1])
    ]
    other = [(3, (399, 430))]
    om = [[v for v in T if extend(v + other, h)] for h in range(2)]
    return dict(
        other=om,
        flags=flags,
        L=L,
        forced=len(T),
        targets=targets,
        prev=prev,
        lower=len(T) + int(not prev),
    )
