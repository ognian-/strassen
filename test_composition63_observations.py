"""Independent returns to original bills, boards, erasures and interpolation."""

from collections import Counter
from fractions import Fraction
from functools import reduce
from itertools import combinations as choose
from itertools import pairwise
from operator import xor

import numpy as np

from composition.fiftyseven.choicesbase import past
from composition.sixty.observations_spectra import signvec, transfers
from composition.sixtythree.observations_mixed import read


def test_hidden_interaction():
    tails = past(61, "observations_digits")["tails"]
    tables = []
    for i, (w, *_) in enumerate(tails):
        assert read(w, [0], 3)[3][1] == (897 if i in (1, 2) else 961)
        tables.append(
            {
                sum((x << j) * (m >> j & 1) for j, x in enumerate(w)) % 1024: m
                for m in range(512)
            }
        )
    assert all(len(t) == 512 for t in tables)
    assert all(
        any(A[z] != B[z] for z in A.keys() & B.keys()) for A, B in choose(tables, 2)
    )
    sizes = Counter(len({A[z] for A in tables if z in A}) for z in range(1024))
    assert [sizes[j] for j in range(8)] == [61, 180, 191, 223, 186, 109, 62, 12]
    win = [415, 585]
    stock = past(63, "observations_mixed")
    assert all(win in s for s in stock["usable"])
    assert read(tails[0][0], win)[-1][1] == 0
    assert all(
        n == len(offers) and counts == [2**i for i in reversed(range(n))]
        for n, _, counts, offers in stock["ladder"]
    )


def test_star_and_pin():
    data = past(63, "observations_chord")
    m = [6, 2, 8, 8, 8, 8]
    for j, C, *reported in data["forest"]:
        A = np.array(C)
        assert np.min(np.linalg.eigvalsh(A)) > 0
        K = np.linalg.inv(A)
        assert {(u, v) for u, v in choose(range(6), 2) if abs(K[u, v]) > 1e-8} == {
            (0, j)
        } | {(1, t) for t in range(2, 6) if t != j}
        for k, r in zip((1, 2, 4), reported, strict=True):
            for S, d in zip(choose(range(6), k), r, strict=True):
                assert round(np.linalg.det(A[np.ix_(S, S)] + np.eye(k))) == d
                if k == 1:
                    assert (m[S[0]] != d) == (S == (j,))
                if k == 4:
                    true = np.prod([m[i] for i in S]) * (4 if 0 in S else 3) // 8
                    assert (true != d) == (0 not in S and j not in S)
                if k == 2 and 0 in S:
                    assert (m[0] * m[S[1]] != d) == (S == (0, j))
    assert all(
        max(Counter(x for E in S for x in E).values()) >= 3
        for S in choose(list(choose(range(6), 2)), 7)
    )
    for D in data["triple"]:
        n, h = D["n"], D["h"]
        T = [tuple(t) for g in D["groups"] for t in g]
        assert len(T) == len(set(T)) and sum(len(g) == 4 for g in D["groups"]) == h
        for i in range(3):
            assert [t for t in T if n - 3 + i in t] == [(3 * i, n - 3 + i)]


def test_labels():
    layout = past(63, "observations_layout")
    P = layout["layout"]
    g = P["g"]
    assert sorted(g) == list(range(128))
    assert all(
        reduce(xor, (g[x] ^ g[x + 64] for x in range(i, 64, 42))) == 64
        for i in range(42)
    )
    labels = transfers()["labels"]
    for i, j, old, new in P["seven"]:
        A = signvec(labels[i], j, 64)
        T = A + [-t for t in A]
        assert (
            sum(
                sum(
                    v * (-1) ** ((u & r).bit_count()) for u, v in zip(g, T, strict=True)
                )
                != 0
                for r in range(128)
            )
            == new
        )
    C = layout["lookup"]
    labels = [x for c in C["components"] for x in c]
    assert len({x for edge in C["edges"] for x in edge}) == 8
    modes = Counter(
        tuple((x in p) ^ (y in p) for x, y in C["edges"]) for p in choose(labels, 5)
    )
    assert len(modes) == 16 and min(modes.values()) == 112
    targets = past(62, "observations_tables")["lookup"]["preserve"]
    assert (
        len({frozenset(s) & frozenset(C["names"]) for s in targets})
        == C["orientations"]
        == 96
    )


def test_two_fibres_and_corners():
    V = past(63, "observations_boards")
    X = V["paths"]
    assert sum(m * t for m, t in X["sizes"]) == 539**2
    for A, B, _, n, _, S, left in X["survivors"]:
        assert len(A) == len(B) == 11
        assert n * 16 == sum(t for _, t in S[0])
        assert len(left) < 11 and max(r for r, _ in S[-1]) <= 128
    Y = V["six"]
    T = dict(Y["labels"])
    assert len(T) == len(set(T.values())) == 70
    for i, A in enumerate(Y["masks"]):
        allowed = sum(1 << p for p in A)
        B = {T[(1 << i) ^ (1 << h)] for h in range(15)}
        assert (
            len(B) == 15 and all((v & ~allowed) == 0 for v in B) and (1 << i) not in B
        )


def test_guards_and_clocks():
    D = past(63, "observations_dates")["proof"]["comparisons"]
    assert all((Fraction(slack) > 0) == (kind == 0) for i, kind, q, bill, slack, _ in D)
    T = past(63, "observations_guard")
    Z = T["separation"]
    assert Z["lost"] == sum(t for _, t in Z["byage"])
    for i, j, word, a, b, replies in Z["rows"]:
        assert Fraction(a) < Fraction(j, 3**11) < Fraction(i, 3**11) < Fraction(b)
        for reply, _ in replies:
            # Adjacency restricts future letters only. Check the physical join too.
            assert word[-1] == reply[0] == 0
            assert not any(x & y & 1 for x, y in pairwise(reply))


def test_triangles():
    assert sum(m for _, m in past(63, "observations_restore")["promoted"]) == 6288
    rows = past(63, "observations_routes")["records"]
    assert len(rows) == 64
    answers = Counter((k, a) for k, *_, C in rows for _, a, _ in C)
    assert answers == {
        (48, False): 45,
        (48, None): 108,
        (49, False): 34,
        (49, None): 11,
    }
    assert [j for k, j, *_, C in rows if k == 49 and C[0][1] is None] == [
        r[0] for r in past(63, "observations_pairpaths")
    ]
    opt = past(63, "observations_optional")["signatures"]
    assert len(opt) == 34 and all(g <= 5 and not cases for _, g, h, s, u, cases in opt)
    assert sum(r[4] for r in opt) == 986
    P = past(63, "observations_joint")["pappus"]
    assert sum(c for _, _, c in P["profiles"]) == 2520
    assert sum(c for _, c in P["planes"]["census"]) == 5832
