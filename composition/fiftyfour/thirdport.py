"""A common third projection and the exact cost of taking the first two eagerly."""

from itertools import chain, combinations, permutations, product

from ..fiftyone.persistent import children, indices, orbit
from ..fiftythree.lineage import (
    SEATS,
    block,
    connected,
    join,
    locals_at,
    no_interaction,
    segment,
)
from ..fiftytwo.seams import winners
from ..fortynine.shapes import restrict
from ._portchain import cut, family, parts, physical, policies, shortest, stages


def singles(U, J):
    return [cut(2, (t,), J)[1][0] for t in U]


def screens():
    # Test all dual keys in both remaining dimensions on this isolated edge.
    S = segment(2, 0, 1)
    orig = [block(2, r, r)[j] for r in range(2) for j in SEATS[r]]
    P = singles(orig + list(S), (0, 1))
    sh, T = cut(2, S, (0, 1))
    (end,) = winners(T)
    R = []
    for d, n in [(1, 2), (2, 3)]:
        for x, y in product(range(1, 1 << n), repeat=2):
            if (x & y).bit_count() % 2 == 0:
                continue
            bits = [int(bool(restrict(sh, (t,), d, (x, y))[1])) for t in P]
            Q = restrict(sh, end, d, (x, y))[1]
            ok = (
                len(Q) == 2
                and not list(children(Q))
                and any(len({j % 8 // 4 for j in indices(z)}) == 2 for a, b, z in Q)
            )
            R.append([d, x, y, bits, int(ok)])
    assert len(R) == 34 and sum(all(row[-2]) and row[-1] for row in R) == 21
    return R


def edge():
    S = segment(2, 0, 1)
    originals = [block(2, r, r)[j] for r in range(2) for j in SEATS[r]]
    logs = []
    for J in stages():
        V = singles(S, J)
        U = singles(originals, J)
        for pi in permutations(J):
            assert U == singles(originals, pi) and V == singles(S, pi)
        seen = {}
        complete = []

        def walk(W, path, seen=seen, complete=complete):
            legal = []
            for (a, i), (b, j) in combinations(W, 2):
                D = [k for k in range(3) if a[k] != b[k]]
                if len(D) > 1:
                    continue
                (k,) = D
                t = list(a)
                t[k] ^= b[k]
                legal.append([min(i, j), max(i, j), k])
                walk(
                    [v for v in W if v[1] not in (i, j)] + [(tuple(t), i | j)],
                    path + [[i, j, k]],
                )
            key = tuple(sorted(W))
            assert key not in seen or seen[key] == sorted(legal)
            seen[key] = sorted(legal)
            if not legal:
                complete.append([path, sorted(W)])

        walk([(t, 1 << i) for i, t in enumerate(V)], [])
        active = 0 in J and 1 in J
        assert (len(seen), len(complete)) == ((7, 4) if active else (1, 1))
        if active:
            for path, W in complete:
                assert sorted(m for x, m in W) == [15, 16]
                (z,) = [t[2] for t, m in W if m == 15]
                assert {j % 8 // 4 for j in indices(z)} == {0, 1}
                for a, b in product([0, 1], repeat=2):
                    C = (a, 1 - a, 1, b, 1 - b)
                    side = sum(q << i for i, q in enumerate(C))
                    assert any(
                        (not x & side and not y & ~side)
                        or (not x & ~side and not y & side)
                        for x, y, d in path
                    )
        logs.append([J, U, V, [[k, q] for k, q in sorted(seen.items())], complete])
    return logs


def stars():
    rows = []
    for J in stages():
        for side in [0, 1]:
            for d in [1, 2, 3]:
                n = 2 * d
                sh = cut(n, (), J)[0]
                local = []
                groups = []
                sizes = []
                for i in range(n):
                    t = locals_at(n, i, side ^ (i >= d))
                    L, K, V = family(n, t, J)
                    if d == 1:
                        assert connected(sh, K) and all(connected(sh, T) for T in V)
                        for pi in permutations(J):
                            assert cut(n, t, pi) == cut(n, t, J)
                    local.append(K)
                    groups.append(L)
                    sizes.append([len(V), len(K), min(map(len, V))])
                L, K, V = family(n, join(n, range(d), side), J)
                assert len(V) == 1 and len(K) == d
                assert connected(sh, tuple(chain.from_iterable(local[:d])) + K)
                groups.append(L)
                for i in range(d):
                    u, v = (i + d, i) if side else (i, i + d)
                    L, K, V = family(n, tuple(sorted(segment(n, u, v))), J)
                    groups.append(L)
                    assert all(connected(sh, local[i] + local[i + d] + g) for g in V)
                rows.append([J, side, d, sizes, no_interaction(groups)])
    return rows


def permission():
    S = segment(2, 0, 1)
    U = parts([(0, 0)])[2]
    prices = []
    for policy in policies():
        ledger = [shortest(2, t, policy)[1] for t in U]
        cost = sum(x[-1][0] for x in ledger)
        assert cost == 41 + int(policy[-1] == (2,))
        separated = []
        for a, b in product([0, 1], repeat=2):
            C = (a, 1 - a, 1, b, 1 - b)
            separated.append(
                sum(
                    shortest(
                        2,
                        tuple(sorted(t for i, t in enumerate(S) if C[i] == q)),
                        policy,
                    )[1][-1][0]
                    for q in (0, 1)
                )
            )
        assert separated == [3, 3, 5, 4]
        prices.append([policy, ledger, cost, separated])
    assert len(prices) == 13
    return prices


def trigger():
    T = locals_at(2, 0, 0)
    sh, t = cut(2, T, (0, 1))
    ids = [6, 7, 11, 18, 32, 33]
    B = [block(2, 0, 0)[j] for j in ids]
    U, V = [singles(B, J) for J in [(0, 1), (0, 1, 2)]]
    q = orbit(t)[0]
    out = []
    for u in q:
        merged = [i for i, a in zip(ids, U) if a not in u]
        v = restrict(sh, u, 2, (3, 6))[1]
        R = winners(v)
        assert len(R[0]) == 18 + (11 in merged)
        out.append([merged, len(u), len(v), R])
    assert len(out) == 4
    return [ids, U, V, out]


def run(times, inputs):
    S = stars()
    F = permission()
    E = edge()
    samples = []
    for G in [[(0, 0)], [(0, 0), (0, 1), (1, 1)], list(product(range(3), repeat=2))]:
        for policy, ledger, cost, _ in F:
            for choice in range(ledger[1][-1][1]):
                T, M, L = physical(G, policy, choice)
                assert len(T) == cost * len(G)
                sizes = [{q.bit_count() for (r, v), q in L if r == x} for x in (0, 1)]
                if len(G) == 9:
                    assert sizes == [{2}, {1}]
                samples.append([G, policy, choice, len(T), M, L])
    return {
        "screens": screens(),
        "stars": S,
        "edge": E,
        "orders": F,
        "trigger": trigger(),
        "samples": samples,
    }
