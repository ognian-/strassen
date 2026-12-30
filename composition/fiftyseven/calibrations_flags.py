"""Verify the residual-volume obstruction and count invisible quartic lifts."""

from collections import defaultdict
from itertools import combinations_with_replacement
from math import comb

from ..fiftyfour.common import past
from ..fiftysix.crossword import AXES, ORDERS, number, trim
from ..fiftythree.degree import cones, rows


def product_layers(flag):
    """Include linear and constant terms, even those removable by substitution."""
    costs = dict(zip("IPQRV", [1] + list(map(len, flag)), strict=True))
    out = defaultdict(list)
    for count in range(1, 4):
        for w in combinations_with_replacement(costs, count):
            out[sum(costs[i] for i in w)].append("".join(w))
    return {i: out[i] for i in sorted(out) if i >= 13}


def volumes():
    import sympy as sp

    labels, V = rows(3)
    assert "".join(labels) == AXES
    res = []
    for omit in range(5):
        old = [i for i in range(V.rows) if i != 7 + omit]
        scaled = 2 * V[old, :]
        labels7 = ["uuy", "uuuy", "uuuuuuyy", "uuuuuuy"]
        pts = scaled.col_join(
            sp.Matrix(
                [
                    [(6 if j < 3 else 3) * w.count(s) for s in labels]
                    for j, w in enumerate(labels7)
                ]
            )
        )
        # Fix d,e,l,r,y at the simplex intercepts. R sets the u support,
        # then row 7 sets a (row 5 when 7 is absent).
        seed = (1, 2, 3, 4, 6, old.index(9 if omit != 2 else 7), 13)
        both = []
        for W in (pts[:-1, :], pts):
            result = list(cones(W, seed))
            value, rem = divmod(sum(v for _, v, _ in result), 2**7)
            assert rem == 0
            both.append([value, len(result)])
        assert both[1][0] > 3**10
        res.append([[5, 6, 7, 9, 11][omit], *both])
    return res


def run(times=None, inputs=None):
    data = past(55, "coflags")["cubic"]["degree15"]
    old = past(56, "crossword")
    excluded = {i for i, *_ in old["eliminated"]}
    assert [i for i in old["switch"] if i not in excluded] == [32]
    U, V = data[32]
    assert U[:3] == V[:3] == ["uuy", "uuuy", "uuuuuuyy"]
    assert U[3] == "u" * 12 + "y" * 3 and V[3] == "u" * 11 + "y" * 4
    m = len(AXES) + 3
    forms = trim(list(AXES) + U, list(AXES) + V, m)
    w = [
        "".join((AXES + "PQR")[a] for a in I)
        for I in forms
        if sum(len((list(AXES) + U)[a]) for a in I) >= 15
    ]
    assert set(w) == {"RR", "PQR", "QQR"}
    residuals = [
        "".join(ch * (v[3].count(ch) - v[2].count(ch)) for ch in "uy") for v in (U, V)
    ]
    assert residuals == ["u" * 6 + "y", "u" * 5 + "yy"]
    slots = [5, 6, 7, 9, 11]
    for key in ORDERS:
        assert number("u" * 6 + "y", key) != number("u" * 5 + "yy", key)
    axes = "aerdunyFG"
    mixed = ["".join(r) for r in combinations_with_replacement(axes, 2)]
    allowed = {t: [r for r in mixed if set(r) & set(t)] for t in ("au", "ad", "adu")}
    assert [len(a) for a in allowed.values()] == [17, 17, 24]
    cuts = {str(k): [k, 8 - k, 6 - k] for k in (0, 1, 2)}
    for k in (0, 1, 2):
        n = 8 - k
        assert n - 2 + 2 == 2 * (4 - k) + k
        assert comb(9, 2) + 9 == len(mixed)
    return {
        "flag": 32,
        "old_omissions": sorted(excluded),
        "remaining": len(data) - len(excluded) - 1,
        "top": w,
        "products": product_layers(U),
        "determinants": volumes(),
        "targets": slots,
        "divisor_tests": allowed,
        "mixed_scales": cuts,
    }
