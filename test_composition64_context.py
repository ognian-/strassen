"""Independent witnesses for the cross-line claims of LXIV."""

import json
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path

import numpy as np

from composition.sixtyfour import angles, clock, guards, motion, signs, tori
from composition.sixtythree.guards import LETTERS, gram, legal
from composition.sixtythree.rootlaw import ratio
from composition.sixtytwo.angular import product as multiply


def table(name):
    return json.loads(
        (
            Path(__file__).parent / "artifacts" / "campaign64" / f"{name}.json"
        ).read_bytes()
    )


def test_angular_margins_and_rays():
    A = table("angles")
    for p in (13, 37, 73, 241, 613):
        pts = angles.shell(p)
        assert len(set(pts)) == 10
        assert all(multiply(t, t) == (16 * p, 0, 0, 0) for t in pts)
    for k, row in A.items():
        a, b, d = row["cos_width"]
        assert row["feasible"] == (k not in ("37", "13,37", "73,241,613"))
        assert row["feasible"] == (2 * (a + b * 3**0.5) ** 2 > d * d)
        assert len(k.split(",")) == len(row["shifts"])
    assert A["73,241,613"]["display_degrees"] > max(
        A[k]["display_degrees"] for k in ("73,241", "73,613", "241,613")
    )


def test_corner_determinant():
    for key, v in table("guards")["panel"].items():
        for key2 in ("panel", "extended"):
            for words in combinations(v[key2], 3):
                mats = list(map(gram, words))
                a, b, c, d = guards.triple(*mats)
                for u, v1, w, x in mats:
                    assert u * a + v1 * b + w * c + x * d == 0
                A, B = key
                corners = []
                for x, y in product(guards.D[B], guards.D[A.swapcase()]):
                    M = (4 * x, -x * y, 16, -4 * y)

                    def f(t, a=a, b=b, c=c, d=d, M=M):
                        return (M[0] + t * a) * (M[3] + t * d) - (M[1] + t * c) * (
                            M[2] + t * b
                        )

                    corners.append((f(1) - f(-1)) // 2)
                assert corners == guards.corners(A, B, words)
                assert min(corners) > 0 or max(corners) < 0


def test_free_words():
    closed = set()
    for n in range(1, 5):
        for w in product(LETTERS, repeat=n):
            w = "".join(w)
            if not legal(w):
                continue
            a = next(j for j in "gh" if legal(w + j))
            b = next(j for j in "gh" if legal(j + w))
            readings = []
            for suffix in guards.panel(a):
                q = w + a + suffix + b
                assert legal(q + q)
                if q in (q + q)[1:-1]:
                    readings.append(None)
                else:
                    A, _, _, D = gram(q)
                    readings.append(abs(A + D))
            assert readings.count(None) <= 1
            q = (w[0], w[-1], *readings)
            assert q not in closed
            closed.add(q)


def test_signs_without_position():
    for key, v in table("signs").items():
        w = v["word"]
        assert len(w) == {"00": 5, "01": 6, "10": 6, "11": 8}[key]
        assert signs.good(tuple(w), key[0] == "1", key[1] == "1")
    assert not signs.good((0, 1, 0, 2, 1, 2), True, True)


def test_full_trace_recurrence():
    for h in (0, 1, 2, 5, 21):
        for s in (Q(1, 2), Q(1, 9)):
            assert [s * clock.val(c, s) for c in clock.poly(h)] == ratio(h, s, 4)
        if h:
            assert min(clock.checks(h)) > 0


def test_inverse_shape():
    G = tori.projections()
    assert G["hit_counts"] == [1, 1, 1, 1, 2, 1, 1, 1]
    a = np.array(G["pairs"])
    assert a.sum() == 171
    for axis in (0, 1):
        a = a + np.roll(a, 1, axis) + np.roll(a, -1, axis)
    a[0, 0] -= 3
    assert (a == 24).all()


def test_all_fibre_witnesses():
    cases = table("faces")
    for label, row in cases.items():
        assert row["best"] == {"01": 15, "02": 18, "23": 16}[label[:2]]
        for x, y, n, masks in row["blind"]:
            assert n > 0
            graph = {}
            for i, M in enumerate(masks):
                for v in range(32):
                    if (M >> v) & 1:
                        graph.setdefault(v, set()).add(v ^ (1 << i))
            assert all(len(q) == 2 for q in graph.values())
            todo = [next(iter(graph))]
            for i in todo:
                for j in graph[i]:
                    assert i in graph[j]
                    if j not in todo:
                        todo.append(j)
            assert len(todo) == len(graph)
            for i, j in combinations(range(5), 2):
                parity = (
                    sum(
                        (v >> j) & 1
                        for v, q in graph.items()
                        if not (v >> i & 1) and v ^ (1 << i) in q
                    )
                    % 2
                )
                assert parity == (
                    ((y & 1) and (i, j) == (0, 1))
                    ^ bool(y & 2 and f"{i}{j}" == label[:2])
                )
            assert x != 0


def test_period_jet_by_monomial():
    # A pure x_0^2 x_1^2 x_2^2 perturbation gives two unreduced derivatives.
    p = motion.P
    for diag in motion.D:
        c = np.zeros((4, 28), dtype=int)
        c[1, motion.E.index((2, 2, 2))] = 1
        a = motion.periods(c, diag)
        assert np.flatnonzero(a[0]).tolist() == [0]
        assert a[1, 10] * 2 % p == p - 1
        assert a[2, 20] * 8 % p == 3
        assert np.count_nonzero(a[:3]) == 3
        assert a[3, 0] * 6**4 * diag[2] % p == -1 % p


def test_tangent_loci():
    z = motion.contacts()
    j = motion.evals(z)
    for k, data in table("motion").items():
        rows = data["nodes"]
        assert len(rows) == int(k)
        assert np.flatnonzero(j @ data["tangent"] % 457 == 0).tolist() == sorted(rows)
        assert data["left"] == data["right"] == list(range(21))
        assert (
            len({(a - b) % 457 for a, b, v in data["projective"] if v == (a - b) % 457})
            == 2
        )


def test_mark_alignment():
    for n in ("9", "10"):
        data = table("pilot")[n]
        M = np.array(data["matrix"])
        assert len(M) == int(n) and (M[:, 0] == 1).all()
        assert sum(data["costs"]) == {"9": 325, "10": 336}[n]
        # Independent elimination for the extreme alignments.
        from sympy import Matrix

        for a, b in [(M[:7], M[-7:]), (M[:7], M[:7])]:
            assert Matrix(np.column_stack((a, b))).rank() == 4 + Matrix(b - a).rank()


def test_signed_four_loss_neighbourhoods():
    a = table("cuts")
    assert len(a["neighbourhoods"]) == 56
    assert {tuple(map(int, v.split())) for v in a["neighbourhoods"]} == {
        (i, 0) for i in range(128) if i.bit_count() in (2, 3)
    }
    assert a["best_greedy"]["6"][0][-1] == 2


def test_exact_seam_and_decision_date():
    data = table("seams")
    assert len(data["37"]) == len(data["13"]) == 12
    assert all(t["join_acute"] for t in data["13"] + data["37"][:-1])
    v = data["37"][0]["right"]
    assert v == [80, 192, 480, -32]
    assert data["37"][-1]["left"] == [-80, -192, 480, -32]
    assert not data["37"][-1]["join_acute"]
    for n in (200, 300, 800):
        gap = Q(180, n)
        length = Q(270, n)
        assert gap < length < gap * 2
        assert length <= Q(27, 20)


def test_uneven_relation_and_named_losses():
    from composition.sixtythree.fresh import rank
    from composition.sixtytwo.jones import ADVANCED, FIRST, mask
    from composition.sixtytwo.retire import read

    data = table("uneven")
    assert list(map(len, data["valid"])) == [0, 4]
    for v, loss, w in zip(
        data["valid"], data["checks"], (FIRST, ADVANCED), strict=True
    ):
        base = [q[1:] for q in w] + ["o0123", "o4567"]
        for terms, (p, L) in zip(v, loss, strict=True):
            z = 0
            for t in terms:
                z ^= mask(t)
            assert not z and len(set(terms)) == 8
            A = np.array([read(t) for j, t in enumerate(base + terms) if j not in L])
            assert p == 3 and len(L) == 3 and rank(A, p) < 70
    assert all(t["total"] == 0 for t in table("retire")["retired"])


def test_private_weight_does_not_replace_distance():
    v = table("fresh")["winner"]
    assert (
        v["shortest"] == 28 and len(set(v["columns"])) == 68 and len(v["columns"]) == 78
    )


def test_all_surroundings_conflict_graph():
    G = table("guards")["gallery"]
    for mode in ("whole_open", "whole_home"):
        d = G[mode]
        edges = {(i, j) for i, j, _ in d["conflicts"]}
        assert edges == {tuple(sorted(pair)) for pair in product([1, 4, 5], [2, 3, 7])}
        assert d["price_classes"] == 11 and len(d["exact_order"]) == 2
        assert sum(len(s) > 1 for s in d["span_choices"]) == 3
        for color in d["exact_order"]:
            assert not any(i in color and j in color for i, j in edges)
    assert not G["whole_all"]["conflicts"]


def test_three_purchase_histogram_by_transposing_incidence():
    from math import comb

    from composition.sixtythree.survive import array

    h = table("repair")
    _, a, _ = array()
    b = (~a).astype(float)
    hist = {int(k): v for k, v in h["histogram"].items()}
    assert sum(hist.values()) == comb(len(a), 3)
    assert min(hist) == 199 and hist[199] == 1
    assert sum(k * v for k, v in hist.items()) == sum(
        comb(int(x), 3) for x in b.sum(axis=0)
    )
    # Count ordered pairs of missed obligations, allowing repetitions.
    # All products and partial sums below 2**53 are exact integers here.
    g = (b.T @ b).astype(np.int64)
    assert (
        sum(k * k * v for k, v in hist.items())
        == int((g * (g - 1) * (g - 2)).sum()) // 6
    )
    assert h["capped_misses"] == [2, 2] and not h["hits"]


def test_synchronized_calibrations():
    from composition.sixtyfour.menus import build, choose

    for n in (3, 4, 5, 200, 300):
        fields, full = build(n)
        k = full.bit_length()
        if n == 200:
            assert k == 11
        probes = (
            product(range(n), repeat=n)
            if n <= 5
            else ([u, v, *range(2, n)] for u, v in product(range(2), repeat=2))
        )
        for request in probes:
            i = choose(fields, full, request)
            centers = [
                int(not ((x >> i) & 1)) if i < k else i - k + 2 for x, _ in fields
            ]
            assert all(x != y for x, y in zip(request, centers, strict=True))
    assert k == 12
