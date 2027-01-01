"""Common lifts before testing a parity. The six overlapping early neighbourhoods."""

from collections import Counter
from functools import cache
from itertools import combinations as choose
from itertools import permutations

from ..sixtytwo.observations_boards import C, M
from ._write import emit


def boards():
    for A in choose(C[1:], 10):
        X = {0, *A}
        D = {x: {i for i in M[x] if set(M[x][i]) <= X} for x in X}
        if all(D.values()) and len(set.union(*D.values())) == 7:
            yield tuple(sorted(X))


def eta(x):
    return (x ^ (x >> 4)) & 1


@cache
def imagewords(p, twist):
    def f(i):
        if i == 4:
            return i
        j = i & 3
        return p[j - 1] + 4 * ((i >> 2) ^ ((j & twist).bit_count() % 2))

    return {x: sum(((x >> (i - 1) & 1) << (f(i) - 1)) for i in range(1, 8)) for x in C}


def remap(X, p=(1, 2, 3), twist=0, z=0):
    F = imagewords(p, twist)
    return tuple(sorted(F[x ^ z] for x in X))


def orbits():
    B = list(boards())
    A = {min(remap(X, twist=t) for t in range(4)) for X in B}
    image = {
        (X, k, p): {remap(X, p, t, z) for z in X if eta(z) == k for t in range(4)}
        for X in A
        for k in (0, 1)
        for p in permutations((1, 2, 3))
    }
    T = {(X, Y) for X in A for Y in A}
    while T:
        X, Y = min(T)
        O = {
            (x, y)
            for k in (0, 1)
            for p in permutations((1, 2, 3))
            for x in image[X, k, p]
            for y in image[Y, k, p]
        }
        T -= O
        yield X, Y, len(O)


def proj(i):
    x = i & 7
    y = i & 3 | ((i & 8) >> 1)
    return (1 << (x - 1) if x else 0) + 128 * (1 << (y - 1) if y else 0)


def moves(r):
    return [proj(r) ^ proj(k) ^ proj(r ^ k) for k in range(1, 16) if k < k ^ r]


def core(X, Y):
    labels = [i for i in range(1, 16) if i not in (4, 8)]
    L = {r: moves(r) for r in labels}
    T = {x + 128 * y: labels for x in X for y in Y if eta(x) == eta(y)}
    while True:
        V = {
            a: R
            for a, A in T.items()
            if (R := [r for r in A if all((a ^ b) in T for b in L[r])])
        }
        if V.keys() == T.keys():
            break
        T = V
    if (
        {a & 127 for a in V} != set(X)
        or {a >> 7 for a in V} != set(Y)
        or set.union(*(set(A) for A in V.values())) != set(labels)
    ):
        return {}
    return V


def linear(V, mod=1009):
    I = {(a, r): i for i, (a, r) in enumerate((a, r) for a in V for r in V[a])}
    B = {}
    for a in V:
        for j in range(1, 16):
            row = dict.fromkeys((I[a, r] for r in V[a] if r != j), 1)
            for r in range(1, 16):
                if r != j:
                    b = a ^ proj(r) ^ proj(j) ^ proj(r ^ j)
                    if (b, r) in I:
                        u = I[b, r]
                        if u in row:
                            del row[u]
                        else:
                            row[u] = mod - 1
            while row:
                h = min(row)
                if h not in B:
                    t = pow(row[h], -1, mod)
                    B[h] = {k: v * t % mod for k, v in row.items()}
                    break
                t = row[h]
                for k, v in B[h].items():
                    r = (row.get(k, 0) - v * t) % mod
                    if r:
                        row[k] = r
                    else:
                        row.pop(k, None)
    return [len(I), len(B)]


def lifts(x):
    v = 0
    for i in range(1, 16):
        if x >> (i - 1) & 1:
            v ^= proj(i)
    return v


def H():
    def syndrome(x):
        m = 0
        while x:
            t = x & -x
            m ^= t.bit_length()
            x -= t
        return m

    return [x for x in range(1 << 15) if not syndrome(x)]


def triples(r):
    return [
        (1 << (r - 1)) | (1 << (k - 1)) | (1 << ((k ^ r) - 1))
        for k in range(1, 16)
        if k < k ^ r
    ]


def cells(V, U):
    W = {x: V[lifts(x)] for x in U if lifts(x) in V}
    return {x: {r: [x ^ t for t in triples(r)] for r in X} for x, X in W.items()}


def forces(W):
    L = {x: 1 << i for i, x in enumerate(W)}
    changed = True
    while changed:
        changed = False
        for x, D in W.items():
            T = None
            for P in D.values():
                k = L[x]
                for y in P:
                    k |= L[y]
                T = k if T is None else T & k
            if T != L[x]:
                L[x] = T
                changed = True
    return L


def peel(W):
    steps = []
    while W:
        L = forces(W)
        steps.append(sorted(Counter(v.bit_count() for v in L.values()).items()))
        if max(v.bit_count() for v in L.values()) <= 128:
            break
        W = {x: D for x, D in W.items() if L[x].bit_count() <= 128}
        while True:
            T = {
                x: R
                for x, D in W.items()
                if (R := {r: P for r, P in D.items() if all(y in W for y in P)})
            }
            if len(T) == len(W):
                W = T
                break
            W = T
    return steps, W


def paths():
    U = H()
    order = Counter(lifts(x) for x in U)
    assert (
        len(order) == 128
        and set(order.values()) == {16}
        and all(eta(a & 127) == eta(a >> 7) for a in order)
    )
    T = list(orbits())
    assert sum(m for _, _, m in T) == 539**2
    P = []
    for X, Y, m in T:
        V = core(X, Y)
        if V:
            steps, W = peel(cells(V, U))
            RR = sorted({lifts(x) & 127 for x in W})
            assert len(RR) < 11
            P.append([X, Y, m, len(V), linear(V), steps, RR])
    assert len(P) == 2
    # Return to one success and one failed matching of size 128.
    star = triples(1)
    A = {0}
    for t in star:
        A |= {x ^ t for x in A}
    even = [i for i in range(1, 16) if i % 2 == 0]
    [i for i in range(1, 16) if i % 2]
    # Use a fixed even profile on the complementary half when collapsing.
    B = set()
    for z in range(128):
        x = sum((z >> k & 1) << (i - 1) for k, i in enumerate(even))
        d = 1
        for k, i in enumerate(even):
            if z >> k & 1:
                d ^= i
        B.add((x ^ (1 << (d - 1))) ^ 1)
    past = []
    for V in [A, B]:
        assert len(V) == 128 and V <= set(U)
        new = []
        for x in V:
            (r,) = [i for i in range(1, 16) if all((t ^ x) in V for t in triples(i))]
            new.append(x ^ (1 << (r - 1)))
        seen = {x ^ d for x in new for d in [0, *[1 << k for k in range(15)]]}
        assert len(set(new)) == 128
        past.append(
            [
                len(seen),
                len({lifts(x) & 127 for x in V}),
                len({lifts(x) >> 7 for x in V}),
            ]
        )
    assert [v[0] for v in past] == [2048, 1152]
    return {
        "pairs": len(T),
        "sizes": sorted(Counter(m for X, Y, m in T).items()),
        "survivors": P,
        "actual": past,
    }


def six():
    # Physical odd addresses at distance one of zero. Assign their
    # common even addresses first, then their private ones.
    W = range(6)
    H = [{i, (i - 1) % 6, (i + 1) % 6, 6 + i % 3} for i in W]
    T = [
        {sum(1 << j for j in X) for r in range(5) for X in choose(S, r)} - {1 << i}
        for i, S in enumerate(H)
    ]
    mapping = {0: 0}
    for i, j in choose(W, 2):
        (a,) = (T[i] & T[j]) - {0}
        mapping[(1 << i) | (1 << j)] = a
    for i in W:
        private = [(1 << i) | (1 << k) for k in range(6, 15)]
        mapping.update(zip(private, sorted(T[i] - set(mapping.values())), strict=True))
    assert len(set(mapping.values())) == len(mapping) == 70
    for i in W:
        assert {mapping[(1 << i) ^ (1 << k)] for k in range(15)} == T[i]
    return {
        "masks": [sorted(v) for v in H],
        "labels": sorted(mapping.items()),
        "cap": (20 * 16384) // 59,
    }


if __name__ == "__main__":
    emit(lambda: {"paths": paths(), "six": six()})
