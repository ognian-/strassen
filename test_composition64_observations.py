"""Independent controls on physical witnesses, rank rows, messages and timing."""

from itertools import combinations, product

from composition.fiftyseven.choicesbase import past


def fetch(s):
    return past(64, "observations_" + s)


def test_first():
    from test_composition59_triangles import Triangle

    T = fetch("fortynine")["solutions"]
    assert len(T) == 17 and len({r["owner"][0] for r in T}) == 6
    assert all(r["claims"][2][2] > 0 for r in T)
    assert sum(r["claims"][2][0] == r["claims"][2][1] == 0 for r in T) == 6
    r = T[2]
    assert r["owner"] == [34, 4] and r["claims"][:3] == [
        552,
        38,
        [0, 0, 24, [[188, 213, 430]]],
    ]
    Triangle.setUpClass()
    Triangle().replay(
        {
            "parents": 9,
            "leaves": 49,
            "paths": [
                [p.split(), t.split()]
                for p, W in zip(r["list"], r["children"], strict=True)
                for t in W
            ],
        }
    )


def test_proof():
    from composition.sixtyfour.observations_replay import cnf, rup

    X = past(63, "observations_restore")["fresh"]
    A = fetch("replay")
    assert len(A) == 11 and sum(v[2][0] for _, v in A) == 1852
    for j, (n, _, v) in A:
        _, W, D, *_ = X[j]
        Q = cnf(tuple(map(tuple, W)), D)
        assert len(Q) == n and rup(Q, v[2]) == v


def test_gates():
    # Build the measured input table directly at all z and selector bits, then evaluate the sparse code.
    T = past(61, "observations_digits")["tails"]
    D = fetch("digits")
    assert len(D["seven"]) == 12
    for row in D["common"]:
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
        for (w, *_), selector in zip(T, row["adviser"], strict=True):
            for m in range(512):
                z = sum((m & (1 << i)) * a for i, a in enumerate(w)) % 1024
                R = decoders[int(selector[z])]
                for b in (0, 1):
                    assert (
                        sum(((x >> (z + 1024 * b)) & 1) << i for i, x in enumerate(R))
                        == 2 * m + b
                    )


def test_lifts():
    A = fetch("lifts")
    assert [z[2] for z in A] == [14, 16, 10, 5, 0, 18]
    for k, n, h, _, _, V in A:
        assert len({tuple(sorted(x)) for _, x in V}) == len(V)
        assert sum(len(G) == k for G, _ in V) == h
        assert all(set(t) <= set(range(n)) for _, t in V)
    for k, h, fixed, _, paths in fetch("banks")["unpooled"]:
        assert bool(paths) == (h >= 6)
        assert bool(fixed) == (h >= 5 + k)


def test_responses():
    from fractions import Fraction

    from composition.sixtyfour.observations_dates import formula

    D = fetch("dates")
    assert len(D["prices"]) == 440
    for k, p, f, w, val in D["prices"]:
        assert formula(k, Fraction(p), f, w) == Fraction(val)
    X = fetch("names")["counts"]
    assert [X[s][2] for s in ("row", "ordinal", "program", "global")] == [
        16,
        32,
        2288,
        2288,
    ]
    T = fetch("scale")["signs"]
    assert T[0]["extensions"] == 1110 and T[0]["left"] == 0
    assert all(
        0 <= q < (a | b).bit_count() for a, b, _, _, M in T[0]["records"] for _, q in M
    )


def test_half():
    from composition.fiftysix.commonorbit import directed

    H = fetch("halves")
    for K in H:
        A = K["audit"]
        assert len(A["before_after"]) == 336 and directed(A["g"]) == A["work"]
        S = {j for j, x in enumerate(K["planes"]) if len({n >> 2 for n in x}) > 1}
        if S:
            assert all(a + b >= 44 for _, _, q, _, a, b in K["readings"] if q not in S)
    A, B = fetch("path")["strong"][0]
    assert A[:2] == [2048, 7] and B[:2] == [1152, 10]
    assert all(len(v) == 2 for v in fetch("guard")["actual"]["rows"][0][5])


def test_cross():
    from composition.sixtyfour.observations_walsh import score

    V = fetch("walsh")
    assert [r["masks"] for r in V] == [2172, 10176, 5076, 1190]
    for s in V:
        for r, v in product(s["anchors"], s["lower"]):
            assert not score(r, v)
    X = fetch("cross")
    M = X["fourth"]["menus"]
    assert [len(v) for v in M[-4:]] == [2, 3, 3, 4]
    assert len(X["corner"]["forced"]) == 6 and len(X["fourth"]["sender"]) == 8
    for triple in combinations(range(6), 3):
        assert not all(
            list(pair) in X["corner"]["diagonal"] for pair in combinations(triple, 2)
        )
    assert sum(v for _, _, _, v in X["pappus"]["calendar"]) == 18**3
