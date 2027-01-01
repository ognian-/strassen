"""One late exception on 000. Positive supports and fixed populations."""

from functools import cache
from itertools import combinations

from ..fiftyseven.rightsets import read
from ..sixty.rightsets_matrix import all_tuples, indices
from .rightsets_common import emit

Q = all_tuples()
FULL = (1 << 32) - 1


def value(R):
    return [*R[0], *(q[1] for q in R[1:])]


def sub(R, j, k):
    x = R.copy()
    x[j // 8] -= k
    for i, b in enumerate(Q[j][1:], 4):
        x[i] -= k * b
    return x


def normal_data(C):
    N = [t[0] for t in C["normals"]]
    return [
        [sum(x * y for x, y in zip(n, q[1:], strict=True)) for q in Q[:8]] for n in N
    ], N


def fill(U, R, H, N):
    A = list(indices(U))
    groups = [[i & 7 for i in A if i // 8 == j] for j in range(4)]
    if not all(groups):
        return False, ["missing", groups.index([])]
    B = [[max(h[j] for j in G) for G in groups] for h in H]
    margins = [
        sum(t * w for t, w in zip(R, [*row, *(-z for z in n)], strict=True))
        for row, n in zip(B, N, strict=True)
    ]
    if min(margins) < 0:
        t = margins.index(min(margins))
        return False, ["separate", N[t], margins[t]]
    cost = {j: [row[j // 8] - h[j & 7] for row, h in zip(B, H, strict=True)] for j in A}
    drops = [
        j for j in A if any(c and not m for c, m in zip(cost[j], margins, strict=True))
    ]
    if drops:
        return False, ["drop", drops]
    start = R[:4]
    for j in A:
        start[j // 8] -= 1
        margins = [m - c for m, c in zip(margins, cost[j], strict=True)]
    assert min(margins) >= 0

    @cache
    def choose(cap, slack):
        if not any(cap):
            return ()
        possible = []
        for j in A:
            u = cap[j // 8]
            if not u:
                continue
            for m, c in zip(slack, cost[j], strict=True):
                if c:
                    u = min(u, m // c)
                if not u:
                    break
            if u:
                possible.append((u, j))
        for u, j in sorted(possible, reverse=True):
            left = tuple(v - u * (j // 8 == i) for i, v in enumerate(cap))
            new = tuple(m - u * c for m, c in zip(slack, cost[j], strict=True))
            t = choose(left, new)
            if t is not None:
                return ((j, u), *t)

    extra = choose(tuple(start), tuple(margins))
    if extra is None:
        raise AssertionError((U, R))
    counts = dict.fromkeys(A, 1)
    for j, u in extra:
        counts[j] += u
    t = R
    for j, v in counts.items():
        t = sub(t, j, v)
    assert not any(t)
    return True, sorted(counts.items())


def enumerate_pairs(C):
    H, N = normal_data(C)
    R = value(C["marginals"])
    M = C["masks"]
    families = []
    for i, j in combinations(range(8), 2):
        if (i, j) == (2, 3):
            continue
        X = M[i] | M[j]
        if any(X & ~z == 0 for _, _, z, _ in C["losing"]):
            continue
        for t in indices(FULL ^ X):
            ok, certificate = fill(X | 1 << t, R, H, N)
            families.append((i, j, t, ok, certificate))
    return families


def antichain(V):
    # A bit for each accepted row. A previous row contained in v must
    # survive forbidding all types outside v.
    A = []
    required = [0] * 32
    for v in sorted(set(V), key=lambda m: (m.bit_count(), m)):
        bit = 1 << len(A)
        active = bit - 1
        for i in indices(FULL ^ v):
            active &= ~required[i]
        if not active:
            A.append(v)
            for i in indices(v):
                required[i] |= bit
    return A


def hitting(missing):
    # To keep an old point essential, at least one of its private
    # complements must remain private after adding the new point.
    A = [0]
    prior = []
    for m in antichain(missing):
        B = []
        for v in A:
            if v & m:
                B.append(v)
                continue
            private = {}
            for e in prior:
                u = e & v
                if u.bit_count() == 1:
                    private[u] = private.get(u, m) & e
            assert len(private) == v.bit_count()
            offered = m
            for z in private.values():
                offered &= ~z
            B.extend(v | 1 << j for j in indices(offered))
        A = B
        prior.append(m)
    return sorted(A, key=lambda v: (v.bit_count(), v))


def fixed(pop, M):
    A = []
    for i, j in combinations(range(len(M)), 2):
        X = M[i] | M[j]
        Y = sum(1 << t for t, k in pop if X >> t & 1)
        if (
            not Y
            or Y & M[i] & M[j] == 0
            and Y & M[i] in (Y & 0x55555555, Y & 0xAAAAAAAA)
        ):
            continue
        missed = [(t, k) for t, k in pop if not X >> t & 1]
        A.append([i, j, len(missed), sum(k for t, k in missed), missed])
    return A


def run():
    C = read("rightsets_matrix", 60)["clients"]
    old = read("gocstepmatrix", 59)["policies"]
    M = C["masks"]
    for mode in ("sorted", "fixed"):
        g, _, _charges, policies, gross = old[mode]
        assert [j for j, t in enumerate(gross) if t == 2645120] == [g]
        for _, _, _, rows in policies:
            A = [x for x, _ in rows]
            assert M == [x for x in A if all(x == y or x & y != x for y in A)]
    old_masks = [sum(1 << t for t in s) for s in C["hitting"]]
    baseline = [FULL ^ L for _, _, L, _ in C["losing"]]
    assert set(hitting(baseline)) == set(old_masks)
    R = value(C["marginals"])
    H, N = normal_data(C)
    lost = []
    exclusions = []
    for i, j, L, _ in C["losing"]:
        for t in indices(FULL ^ L):
            ok, F = fill(L, sub(R, t, 1), H, N)
            assert ok
            lost.append([i, j, t, F])
            exclusions.append(FULL ^ (L | 1 << t))
    for i, j in combinations(range(8), 2):
        X = M[i] | M[j]
        if X == FULL or any(X & ~L == 0 for _, _, L, _ in C["losing"]):
            continue
        if (i, j) == (4, 6):
            assert not X & 0x0F0F0F0F
        else:
            assert C["capacities"][i] + C["capacities"][j] < 51767
    one = hitting(exclusions)
    failed = enumerate_pairs(C)
    for i, j, t, ok, cert in failed:
        if ok:
            exclusions.append(FULL ^ (M[i] | M[j] | 1 << t))
        else:
            assert cert[0] == "separate"
    whole = hitting(exclusions)
    selected = []
    for pop, flag in C["examples"]:
        A = fixed(pop, M)
        selected.append([pop, min(A, key=lambda q: q[2]), min(A, key=lambda q: q[3])])
    return {
        "one": one,
        "whole": whole,
        "margin_checks": failed,
        "outsiders": lost,
        "examples": selected,
        "survive": [
            [v, sum(w & v == w for w in one), sum(w & v == w for w in whole)]
            for v in old_masks
        ],
    }


if __name__ == "__main__":
    emit(run)
