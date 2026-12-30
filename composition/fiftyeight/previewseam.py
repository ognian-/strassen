"""Small retained equalities still force a 39th name after 261 site releases."""

from itertools import combinations

from ..fiftyseven import turnglue as old


def run(times, inputs):
    _, G = old.board()
    B, A = old.windows(old.certificates(), G)
    S = A[0] | A[1] | A[2] | A[3]
    R = (A[0] | A[3]) ^ (1 << 177)
    hit = old.neighbourhood(G)

    def holds(W):
        for i, c, x in ((0, 9, 466), (3, 27, 454)):
            L = [W & w for w in B[i]]
            if not L[c] >> x & 1 or [j for j, t in enumerate(L) if not t & G[177]] != [
                c
            ]:
                return False
            if any(not hit(a) & b for a, b in combinations(L, 2)):
                return False
        return True

    assert holds(R) and G[454] >> 466 & 1
    for v in old.bits(R):
        if holds(R ^ (1 << v)):
            R ^= 1 << v
    cores = [[list(old.bits(r & R)) for r in B[i]] for i in [0, 3]]
    hard = old.mask({v for C in cores for row in C if len(row) > 1 for v in row})
    equal = [
        list(old.bits(w & hard)) for U in B for w in U if (w & hard).bit_count() > 1
    ]
    assert len(equal) == 14 and hard.bit_count() == 27
    assert all(len(q) == 2 for q in equal)
    initial = old.mask([177, 206])
    assert not initial & hard
    V = old.components(B, S, initial)
    names = {x: c for t, c in zip(V, old.PALETTE, strict=True) for x in old.bits(t)}
    assert len(names) == 288 and len(set(names.values())) == 39
    assert all(names[x] != names[y] for x in names for y in old.bits(G[x] & S))
    assert all(
        len({names[v] for v in old.bits(w)}) == 1
        for U in B
        for w in U
        if not w & initial
    )
    assert all(names[x] == names[y] for x, y in equal)

    # Count distinct exactly-four repairs covered by the same certificate,
    # further restricted to those touching the former two compulsory sets.
    free = S & ~hard
    L, C = old.mask(old.LOCAL), old.mask(old.CIRCUIT)

    def volume(t):
        from math import comb

        return comb((free & ~t).bit_count(), 4)

    count = volume(0) - volume(L) - volume(C) + volume(L | C)
    assert all(len(set(row)) == len(row) for H in cores for row in H)
    return {
        "forced": cores,
        "equalities": equal,
        "released": free.bit_count(),
        "two_known": count,
    }
