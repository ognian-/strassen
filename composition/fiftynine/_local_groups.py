"""One-count obstruction from the fully indexed six-letter groups."""

from collections import Counter
from itertools import permutations


def normal_cells():
    perms = list(permutations(range(6)))
    ids = {x: i for i, x in enumerate(perms)}
    mul = [[ids[tuple(a[i] for i in b)] for b in perms] for a in perms]
    inv = [a.index(0) for a in mul]
    conj = [[mul[mul[g][h]][inv[g]] for h in range(720)] for g in range(720)]
    cls = []
    for a in perms:
        f = 1 + sum({a[i], a[j]} == {i, j} for i in range(6) for j in range(i))
        assert f in (1, 2, 4, 8, 16)
        # Equality forces common f, except possibly 2 versus 4.
        cls.append(2 if f == 4 else f)

    def extend(H, x):
        out = set(H)
        todo = list(H)
        while todo:
            b = mul[x][todo.pop()]
            if b not in out:
                nxt = [mul[h][b] for h in H]
                out.update(nxt)
                todo.extend(nxt)
        return frozenset(out)

    reps = [(frozenset({0}), ())]
    sub = {reps[0][0]}
    for H, gens in reps:
        if len(H) == 720:
            continue
        seen = set(H)
        for g in range(720):
            if g in seen:
                continue
            seen.update(mul[h][g] for h in H)
            K = extend(H, g)
            if K not in sub:
                sub.update(frozenset(c[h] for h in K) for c in conj)
                reps.append((K, gens + (g,)))
    assert len(sub) == 1455 and len(reps) == 56
    rows = []
    for H, gens in reps[1:]:
        profiles = []
        for K in sub:
            if len(K) == 1 or not K <= H:
                continue
            if any(conj[g][s] not in K for g in gens for s in K):
                continue
            seen = set()
            misses = 0
            for y in H:
                if y in seen:
                    continue
                coset = [mul[y][s] for s in K]
                seen.update(coset)
                misses += len(K) - max(Counter(cls[u] for u in coset).values())
            profiles.append((misses, len(K)))
        minimum, size = min(profiles)
        rows.append([len(H), gens, minimum, size, len(profiles)])
    return rows
