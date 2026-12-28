"""Price every sublist of a physical trip by projecting its relation lattice."""

from functools import cache
from itertools import combinations
from math import gcd

from sympy import ZZ, Matrix, eye
from sympy.matrices.normalforms import hermite_normal_form, smith_normal_decomp

from ..fiftysix._signed import setup
from ..fiftysix.highroute import trail
from ..fortyseven.common import get, past
from .redate import pivots

REQUIRES = ("warning",)


def analyse(word, cap, rows):
    H = trail(word, rows, cap)[0]
    dates = [i for i, v in enumerate(H) if any(v)]
    M = Matrix([H[i] for i in dates])
    n, d = M.shape
    C = n - d
    basis = pivots([H[i] for i in dates])
    A = M[basis, :]
    first = abs(int(A.det(method="domain-ge")))
    if first == 1:
        spare = [j for j in range(n) if j not in basis]
        K = eye(n)[spare, :] - (M[spare, :] * A.inv()) * eye(n)[basis, :]
    else:
        D, S, T = smith_normal_decomp(M, domain=ZZ)
        assert S * M * T == D and all(abs(x) == 1 for x in D.diagonal())
        K = S[d:, :]
    assert K.rows == C and not any(K * M)
    # Work in the quotient by the paid rows. Surjectivity onto the omitted
    # indices is exactly the greatest-common-divisor condition on minors.
    u = [tuple(map(int, col)) for col in K.T.tolist()]
    subsets = [list(combinations(range(C), k)) for k in range(C + 1)]

    @cache
    def det(weights, omitted):
        if not weights:
            return 1
        return sum(
            (-1) ** i
            * u[j][weights[0]]
            * det(weights[1:], omitted[:i] + omitted[i + 1 :])
            for i, j in enumerate(omitted)
            if u[j][weights[0]]
        )

    levels = [[()]]
    for size in range(1, C + 1):
        next_group = []
        for selection in levels[-1]:
            for j in range(selection[-1] + 1 if selection else 0, n):
                test = (*selection, j)
                g = 0
                for a in subsets[size]:
                    g = gcd(g, det(a, test))
                    if g == 1:
                        next_group.append(test)
                        break
        levels.append(next_group)
    if first != 1 and levels[-1]:
        basis = [i for i in range(n) if i not in levels[-1][0]]
    locked = frozenset(basis)
    options = {}
    fees = []
    for size, level in enumerate(levels):
        enlarged = set(levels[size + 1]) if size < C else set()
        best = n * 2 + 1
        for skipped in level:
            active = [i for i in range(n) if i not in skipped]
            fragile = [
                i for i in active if tuple(sorted((*skipped, i))) not in enlarged
            ]
            charge = len(active) + len(fragile)
            best = min(best, charge)
            for forced in range(1 + int(not locked.intersection(skipped))):
                for unique in range(1 + int(not fragile)):
                    key = forced, unique
                    if key not in options or charge < options[key][0]:
                        options[key] = [
                            charge,
                            [dates[j] for j in active],
                            [dates[j] for j in fragile],
                        ]
        fees.append([n - size, len(level), best if level else None])
    for cost, bought, duplicate in options.values():
        assert cost == len(bought) + len(duplicate)
        picked = bought + duplicate
        for i in range(len(picked)):
            B = Matrix([H[j] for j in picked[:i] + picked[i + 1 :]])
            assert hermite_normal_form(B.T) == eye(d)
    det.cache_clear()
    return {
        "size": len(word),
        "live": n,
        "first_index": first,
        "fixed": [dates[i] for i in basis],
        "fixed_unit": bool(levels[-1]),
        "levels": fees,
        "plans": [[a, b, *v] for (a, b), v in sorted(options.items())],
    }


def run(times, inputs):
    w = get("warning", inputs)
    old = past(56, "highroute")["integral"]
    rows = setup(8)[3]
    menu = {
        "existing": (13, old["13"]["word"]),
        "lean": (13, w["purchases"][0]),
        "protected": (13, w["robust"]),
    }
    for cap in (12, 14):
        menu[str(cap)] = (cap, old[str(cap)]["word"])
    return {k: analyse(word, cap, rows) for k, (cap, word) in menu.items()}
