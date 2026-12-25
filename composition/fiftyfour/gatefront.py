"""Exact cones for the one-symbol and two-gate controls."""

from fractions import Fraction as F
from itertools import product

from ..fiftythree.marksprice import costs, menus, nearby
from ._marks import envelope, reach, tariff, threshold
from .common import old
from .gatesteps import winners


def active(B, k):
    C = [tariff(r, k) for r in B]
    O = envelope(C)
    return [i for i, f in enumerate(C) if reach(f, O, False)]


def run(times, inputs):
    result = []
    extra = []
    for n, (P, R) in enumerate(menus()):
        records = []
        for d, T in [(None, P), *nearby(P)]:
            B = tuple(costs(T, z) for z in R)
            J = [active(B, k) for k in range(3)]
            u = threshold(B, 0, 1)
            assert threshold(B, 1, 2) is None
            if u:
                assert d is not None and n == 2 and u[0] == 30
                assert d[1] == 0 and d[2] in (
                    (1, 3, 4, 5, 6) if not d[0] else (1, 3, 4, 5, 6, 7)
                )
                assert u[1] == 12
                x = winners(B, (0, 0, 31, 1, 1))
                assert x == [[471, [4]], [470, [12]], [470, [12]]]
                if not any(d == q[0] for q in old("marksprice")[n]["strict"]):
                    extra.append(T)
            I = sorted(set.union(*map(set, J)))
            records.append([T, d, J, [[i, B[i]] for i in I], bool(u)])
        result.append(records)
    assert extra == [[[5, 8, 7], [0, 8]]]
    third = []
    blocks = []
    for j in (1, 3, 4, 5, 6, 8):
        for k in range(1, 8):
            T = ((j, 0, 7), (0, k))
            B = tuple(costs(T, z) for z in R)
            assert threshold(B, 1, 2)[0] == 30
            assert winners(B, (0, 0, 31, 37, 37)) == [
                [502, [4]],
                [502, [4]],
                [501, [12]],
            ]
            third.append(T)
    for K, L, M in [
        ((0, 7), (1, 2, 3, 4, 8), range(8)),
        ((8, 7), range(5), range(1, 8)),
    ]:
        for u, v in product(L, M):
            T = ((*K, u), (K[0] ^ 8, v))
            B = tuple(costs(T, z) for z in R)
            assert threshold(B, 0, 1) is None and threshold(B, 1, 2)[0] == 33
            assert winners(B, (0, 0, 34, 37, 0)) == [
                [542, [1, 7]],
                [542, [1, 7]],
                [541, [12]],
            ]
            blocks.append(T)
    examples = []
    for U, V, Y in [
        ("187", "08", (22, 0, 11, 1, 1)),
        ("587", "08", (0, 0, 31, 1, 1)),
        ("507", "01", (1, 1, 34, 1, 1)),
        ("107", "80", (0, 0, 31, 1, 1)),
        ("071", "80", (0, 0, 34, 37, 0)),
        ("071", "10", (0, 29, 33, 35, 1)),
    ]:
        B = tuple(costs((list(map(int, U)), list(map(int, V))), z) for z in R)
        J = winners(B, Y)
        examples.append(
            [U, V, Y, J, [[j, B[j]] for j in sorted({i for c, L in J for i in L})]]
        )
    B = tuple(costs(((1, 8, 7), (0, 8)), z) for z in R)
    controls = []
    for t in (F(0), F(1), F(10), F(11), F(59, 5), F(29, 2)):
        controls.append(
            [str(t), [[str(c), L] for c, L in winners(B, (2 * t, 0, t, 1, 1))]]
        )
    return {
        "nearby": result,
        "new": extra,
        "third": third,
        "both_only": blocks,
        "bills": examples,
        "controls": controls,
    }
