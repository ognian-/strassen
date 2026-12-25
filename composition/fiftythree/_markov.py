"""Based meridians and the distinguished longitude after killing its own meridians.

Positive crossing sends the two words at the top to (l r l^-1, l).
The next link of the distinguished component is read at the bottom permutation.
"""

from ..route_words import inverse, reduce_word


def point(w, r, last):
    # Strand zero in the color tuple is distinguished. Keep it over
    # every strand on the outward and return legs of each band.
    colors = tuple(range(1, r + 1))
    top = (*colors, 0) if last else (0, *colors)
    braid = []
    for a in reversed(w):
        i = abs(a)
        assert 1 <= i <= r
        go = tuple(-k for k in range(r, i, -1)) if last else tuple(range(1, i))
        h = i if a > 0 else -i
        braid.extend((*go, h, h, *inverse(go)))
    return top, tuple(braid)


def stabilize(top, word, sign):
    assert sign in (-1, 1)
    return (*top, top[-1]), (*word, sign * len(top))


def move(top, word, beta):
    # New word beta^{-1} word beta. Color the new top by the permutation
    # of beta so the original word still sees its original colors.
    t = list(top)
    for k in beta:
        i = abs(k) - 1
        t[i], t[i + 1] = t[i + 1], t[i]
    return tuple(t), (*inverse(beta), *word, *beta)


def cyclic_reduce(w):
    w = reduce_word(w)
    while w and w[0] == -w[-1]:
        w = w[1:-1]
    return w


def replace(w, j, v):
    out = []
    for x in w:
        if abs(x) != j:
            out.append(x)
        else:
            out.extend(v if x > 0 else inverse(v))
    return reduce_word(out)


def close(top, word):
    r = len(top)
    order = list(range(r))
    meridian = [(i + 1,) if k else () for i, k in enumerate(top)]
    traveler = {i: () for i, c in enumerate(top) if not c}
    for k in word:
        i = abs(k) - 1
        assert 0 <= i < r - 1
        over = i + (k < 0)
        under = i + (k > 0)
        x = meridian[over] if k > 0 else inverse(meridian[over])
        j = order[under]
        if j in traveler:
            traveler[j] = reduce_word(x + traveler[j])
        else:
            meridian[under] = reduce_word(x + meridian[under] + inverse(x))
        meridian[i], meridian[i + 1] = meridian[i + 1], meridian[i]
        order[i], order[i + 1] = order[i + 1], order[i]
    perm = tuple(order.index(j) for j in range(r))
    assert all(top[j] == top[k] for j, k in enumerate(perm))
    cycles = {}
    for i, c in enumerate(top):
        if c in cycles:
            continue
        L = [i]
        j = perm[i]
        while j != i:
            L.append(j)
            j = perm[j]
        cycles[c] = L
    assert sum(map(len, cycles.values())) == r
    turns = cycles[0]

    # The moving component is a loop in the complement of the remaining
    # components. After closure use a product around its entire cycle.
    def around(k):
        q = ()
        for i in turns[k:] + turns[:k]:
            q = reduce_word(traveler[i] + q)
        return q

    values = [around(i) for i in range(len(turns))]
    letters = {j + 1 for j, c in enumerate(top) if c}
    rel = [cyclic_reduce((-(i + 1),) + meridian[i]) for i, c in enumerate(top) if c]
    steps = []
    while any(rel):
        # Tietze elimination of a letter occurring once in a relator.
        i, j = min(
            (i, j)
            for i, u in enumerate(rel)
            for j in sorted(letters)
            if sum(abs(x) == j for x in u) == 1
        )
        w = rel.pop(i)
        p = next(t for t, x in enumerate(w) if abs(x) == j)
        v = w[p + 1 :] + w[:p]
        if w[p] > 0:
            v = inverse(v)
        assert not replace(w, j, v)
        letters.remove(j)
        steps.append([j, v])
        rel = [cyclic_reduce(replace(u, j, v)) for u in rel]
        values = [replace(u, j, v) for u in values]
    assert sorted(top[j - 1] for j in letters) == list(range(1, len(cycles)))

    def named(u):
        assert all(abs(j) in letters for j in u)
        return reduce_word(tuple(top[abs(j) - 1] * (1 if j > 0 else -1) for j in u))

    return [named(w) for w in values], perm, steps
