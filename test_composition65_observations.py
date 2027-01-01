"""Reconstruct in the original coordinates without reusing the search certificates."""

from fractions import Fraction as Q
from functools import reduce
from itertools import combinations, product
from operator import xor

from composition.fiftyseven.choicesbase import past


def fetch(s):
    return past(65, "observations_" + s)


def test_gates():
    # Build the measured input table directly at all z and selector bits, then evaluate the sparse code.
    T = past(61, "observations_digits")["tails"]
    D = fetch("digits")
    assert len(D["seven"]) == 12
    assert D["projection"] == [None, [15]]
    for row in D["schedule"]:
        W = [
            sum(((2 * z + t * b) % 2048) << (11 * k) for k, t in enumerate(row["pair"]))
            for b, z in product(range(2), range(1024))
        ]
        bits = [sum(((x >> k) & 1) << i for i, x in enumerate(W)) for k in range(22)]
        functions = {}
        for code in row["decoder"]:
            for p, _ in code:
                assert p.bit_count() <= 4
                if p not in functions:
                    functions[p] = (1 << len(W)) - 1
                    for i, t in enumerate(bits):
                        if p >> i & 1:
                            functions[p] &= t
        decoders = []
        for code in row["decoder"]:
            R = [0] * 10
            for p, v in code:
                for j in range(10):
                    if v >> j & 1:
                        R[j] ^= functions[p]
            decoders.append(R)
        for (w, *_), selector, table in zip(
            T, row["adviser"], row["plan"], strict=True
        ):
            words = [
                reduce(xor, (v for k, v in enumerate(selector) if k & z == k))
                for z in range(16)
            ]
            assert words == list(map(int, table))
            for m in range(512):
                z = sum((m & (1 << i)) * a for i, a in enumerate(w)) % 1024
                R = decoders[words[z % 16]]
                for b in (0, 1):
                    assert (
                        sum(((x >> (z + 1024 * b)) & 1) << i for i, x in enumerate(R))
                        == 2 * m + b
                    )


def test_two_private_bounds():
    # Build nine bits directly per local child, then intersect the three physical axes.
    A = fetch("damage")
    assert len({tuple(t) for t in A["bought"]}) == 93
    T = past(59, "nine")["other"][34][1]
    F = [12, 18, 33, 20, 36, 48, 7, 25, 42]
    V = {
        i: {j for j, t in enumerate(F) if (t & ~i).bit_count() >= 2} for i in range(64)
    }

    def points(t):
        return {81 * a + 9 * b + c for a, b, c in product(*(V[v] for v in t))}

    def stock(t):
        return list(
            product(
                *[
                    [u for u in range(64) if u.bit_count() == 3 and u & i == i]
                    for i in t
                ]
            )
        )

    pools = list(map(stock, T))
    full = set().union(*pools)
    assert len(full) == 576
    d = dict(A["weight"])
    assert all(sum(d[i] for i in points(t)) <= 8 for t in full)
    caps = [[r for r, w in d.items() if w and r in points(p)] for p in T]
    assert sum(map(len, caps)) == 86 and sorted(caps[0]) == sorted(
        81 * a + 9 * b + c for a, b, c in product((0, 3, 4), repeat=3)
    )
    assert all(
        max(len({x // s % 9 for x in points(t) if x in caps[0]}) for s in (1, 9, 81))
        <= 2
        for t in pools[0]
    )
    assert 8 + sum((sum(d[x] for x in h) + 3) // 4 for h in caps[1:]) == 93
    counts = [0] * 729
    for t in A["bought"]:
        assert tuple(t) in full
        for r in points(t):
            counts[r] += 1
    assert min(counts) == 2
    B = fetch("budgets")["loss"]
    R = fetch("failure")
    W = [set(map(tuple, M)) for M in B["menus"]]
    W.extend(
        {pools[i][v] for i, row in enumerate(V) for v in row} for V in R["changes"]
    )
    assert len(W) == 7 and set.intersection(*W) == set(map(tuple, R["common"]))
    for M in W:
        assert (
            len(M) == 49
            and M <= full
            and len(set.union(*(points(t) for t in M))) == 729
        )
    for x, _, (i, Y) in B["failed"]:
        L = W[i] - {tuple(x)} | set(map(tuple, Y))
        assert (
            L <= full
            and tuple(x) not in L
            and len(set.union(*(points(t) for t in L))) == 729
        )
    assert all(ok == [False] * 4 and steps > 0 for _, _, ok, steps, _ in R["receipts"])
    assert all(z[-1] is False for z in fetch("budgets")["premium"])
    U = {j: (B, o) for j, _, _, B, o, *_ in fetch("routes")}
    assert sum(v is None and w is False for v, w in U.values()) == 7
    assert sum(v is None and w is True for v, w in U.values()) == 1
    W = {i: k for i, _, _, k, *_ in A["additional"]}
    assert [W[j] for j in (125, 128)] == [[1, 0, 0], [1, 4, 0]]


def test_private_costs_and_controls():
    V = fetch("walsh")
    assert [W["results"][0][1][0] for W in V] == [1323, 2013]
    H = V[0]["results"][1][2]
    assert len(H) == 24
    for seq, c, T, flags in H:
        assert len({x for t in [c, *T] for x in t[:2]}) == 14
        assert flags == [[[0, 1], 4], [[1, 1], 2]]
        for x, y, *_ in seq[2:4]:
            assert all(((x ^ y) & (u ^ v)).bit_count() % 2 == 0 for u, v, *_ in [c, *T])
    C = fetch("pappus")
    g, p = C["lower"]
    assert 9 ** (18 * 220) * g**214 * (129 * p) ** 6 > 10 ** (6 * 18 * 220 + 6)
    assert sum(v for _, v in C["cells"]) == 18**3
    F, M, S = fetch("budgets")["reference"]
    assert len(F) == 6 and [len(v) for v in M] == [2, 3, 3, 4] and len(S) == 8
    L = past(64, "observations_cross")["corner"]["diagonal"]
    assert all(
        not all(list(b) in L for b in combinations(t, 2))
        for t in combinations(range(6), 3)
    )


def test_calendar():
    from composition.sixtyfive.observations_dates import formula
    from composition.sixtyone.observations_starts import value

    D = fetch("dates")
    assert [Q(t) for _, _, t in D["half"]] == [Q(1, 2), Q(-1, 2), Q(1, 2)]
    for k, p, f, w in ((3, 2, 7, 1), (14, Q(19, 5), 18, 2), (17, 0, 0, 1)):
        assert value(k, p, f, 2, w) == formula(k, p, f, w)
    for fixed, u, low, high, table in fetch("banks")["runs"]:
        assert (high >= low) == fixed
        assert all(w <= high and A and B for _, w, A, B in table)
    R = fetch("names")
    assert R["paths"] == 76
    assert {
        k: (len(a[3]), min(b + t for b, t, *_ in a[3]))
        for k, a in R["frontiers"].items()
    } == {"ordinal": (6, 9), "row": (7, 8)}
    assert len(fetch("sensors")["families"]) == 3
    for r, Y, S in fetch("sensors")["families"]:
        p = 1 - Q(r) ** 2
        for i, E in S:
            assert Q(E[0][1]) == p and E[1][0] == [0, i]
            assert Q(E[1][1]) == p - Q(100, 1) / Q(Y[0]) / Q(Y[i])
            assert set(E[2][0]) == set(range(6)) - {0, i}


def test_lifts():
    for k, n, s, pins, h, _, _, A in fetch("lifts"):
        tops = [tuple(sorted(t)) for _, t in A]
        assert len(set(tops)) == len(A)
        assert all((u, n - k + j) in tops for j, u in enumerate(pins))
        assert sum(len(L) == s for L, _ in A) == h
        assert all(len(L) == len({i for i, *_ in L}) and len(L) in (1, s) for L, _ in A)
    assert [h[4] for h in fetch("lifts")][:12] == [
        46,
        30,
        13,
        0,
        23,
        15,
        7,
        0,
        16,
        10,
        5,
        0,
    ]


def test_two_planes_and_cube():
    from composition.fiftysix.commonorbit import directed

    H = fetch("halves")
    for K in H:
        A = K["audit"]
        assert len(A["before_after"]) == 336 and directed(A["g"]) == A["work"]
        V, W = map(set, K["angles"])
        for _, _, q, _, a, b in K["readings"]:
            if q not in K["pair"] and V & W == {0}:
                assert a + b >= 48
            if q in K["pair"] and len(V & W & {0, 1, 2, 3}) == 2:
                assert a + b >= 44
    assert len(fetch("path")["doubles"]) == 105
    A, B = fetch("path")["controls"][0]
    assert [A[:2], B[:2]] == [[2048, 7], [1152, 10]]
    assert sorted(k for _, k, *_ in fetch("path")["weak"]) == [231, 308]
    G = fetch("guard")
    for f, p, q, n, counts, S in G["levels"]:
        assert q + p == f - 1 and sum(v for _, v in counts) == n
        for _, X in S:
            for z, (u, j) in X.items():
                assert int(z) == sum((x & 1) << i for i, x in enumerate(j[:p]))
                assert u == -sum(
                    x * 2 ** (i + 1) * 3 ** (q + p - 1 - i) for i, x in enumerate(j)
                )
    assert len(G["affinity"]) == 4
