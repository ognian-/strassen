"""Losing a physical fourth instruction at any one first-bin answer."""

from collections import Counter
from itertools import chain, combinations

from ..sixtythree.rightsets_palette import bins, catalogue, fragments, m
from ._write import emit

P = (6, 40, 128, 264, 768)


def pack(S):
    mask = 0
    for v in S:
        if v:
            mask |= 1 << P.index(v)
    return mask


def alternatives(M, entry, index):
    # Fixed first-bin program through read three and fixed suffix rules,
    # including all keep flags. Candidate fourth masks preserve the split
    # (up to permuting its answer children) on every occurrence in this bin.
    s, t, a, b, Y, V = entry
    X = fragments(M, V)
    g = M.fork(M.top, V[0])[index]
    assert not g & t
    nodes = []
    seq = iter(X[index])

    def read(g, day):
        h = next(seq)
        if not h:
            return [h]
        if h == -2:
            return [h, read(g, day), read(g, day)]
        k = next(seq)
        bins = M.fork(g, h)
        if day == 4:
            nodes.append((g, bins))
        return [h, k, g, {u: read(u, day + 1) for u in bins}]

    T = read(g, 2)
    assert next(seq, None) is None and nodes

    def visit(tree, day, z):
        x = tree[0]
        if not x:
            return [x]
        if x == -2:
            return [x, *visit(tree[1], day, z), *visit(tree[2], day, z)]
        _, k, g, arms = tree
        if day == 4:
            x = z
        return [
            x,
            k,
            *chain.from_iterable(visit(arms[u], day + 1, z) for u in M.fork(g, x)),
        ]

    L = []
    cuts = []
    for z in range(1, 1024):
        if not all(set(M.fork(v, z)) == set(Q) for v, Q in nodes):
            continue
        cuts.append(z)
        R = X[:]
        R[index] = visit(T, 2, z)
        W = V[:2] + list(chain.from_iterable(R))
        try:
            cost, Y0, _ = bins(M, s, t, a, W)
        except AssertionError:
            continue
        assert cost >= b
        assert Y0[index][1] == z
        L.append([z, cost])
    assert [Y[index][1], b] in L
    return {"bin": index, "service": Y[index], "partitions": cuts, "substitution": L}


def run():
    M = m.Game()
    info, prior = catalogue(M)
    spare = fragments(M, info[85][-1])[-1]
    bank = []
    used = set()
    swap = []
    hit = Counter()
    policy = []
    for i, entry in enumerate(info):
        s, t, a, b, Y, V = entry
        if b == 999:
            continue
        T = pack(v for _, v in Y)
        assert T
        policy.append([i, T])
        if i >= 11 and V[0] == 768:
            single = prior["runs"][prior["all_named"][i - 11][1][0]]
            k, D, _ = bins(M, s, t, a, single["policy"])
            assert k == b and {v for _, v in D if v} == {40}
            hit["both"] += 1
        if i >= 11 and V[0] == 516 and Y[-1][-1] == 128:
            R = fragments(M, V)
            W = V[:2] + list(chain.from_iterable(R[:-1])) + spare
            try:
                k, D, _ = bins(M, s, t, a, W)
            except AssertionError:
                swap.append([i, None])
            else:
                assert k >= b and D[-1] == [36, 264]
                swap.append([i, k - b])
        arms = M.fork(M.top, V[0])
        for j, (u, v) in enumerate(Y):
            if not v:
                continue
            if arms[j] & t:
                hit["private"] += 1
                continue
            key = (i if i < 11 else tuple(V[:2]), j, b, v, sum(s[2]))
            if key not in used:
                used.add(key)
                bank.append([i, alternatives(M, entry, j)])
            hit["outside"] += 1
    assert len(swap) == 20
    # Fixed population programs. Every single erasure must leave all executable.
    masks = sorted({v for _, v in policy})
    trials = []
    for n in range(5, 11):
        ok = []
        for extra in combinations(P, n - 5):
            H = [*P, *extra]
            healthy = [pack(H[:j] + H[j + 1 :]) for j in range(len(H))]
            if all(U & ~h == 0 for h in healthy for U in masks):
                ok.append(extra)
        trials.append([n, ok])
    return {
        "policy": policy,
        "tests": bank,
        "swaps": swap,
        "summary": sorted(hit.items()),
        "menus": trials,
    }


if __name__ == "__main__":
    emit(run)
