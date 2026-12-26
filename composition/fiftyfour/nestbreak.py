"""First one-erasure installation where nested recovery can fail."""

from collections import Counter

from sympy.polys.domains import ZZ
from sympy.polys.matrices import DomainMatrix
from sympy.polys.matrices.exceptions import DMNonInvertibleMatrixError

from ._nest import nested
from ._reserve import MASKS, TABLE, P, bits, mask, near, quote, replacements, sums


def change(B, A):
    rows = list(bits(B))
    try:
        H = [(T * T.extract(rows, range(8)).inv_den()[0]).to_list() for T in A]
    except DMNonInvertibleMatrixError:
        return None
    return {
        x: mask(y for y in range(len(P)) if H[0][y][i] and H[1][y][i])
        for i, x in enumerate(rows)
    }


def run(times, inputs):
    cut = 30267
    assert sum(P[:9]) + min(P) > cut
    caps = {p: mask(i for i, t in enumerate(P) if t <= p) for p in sorted(set(P))}
    A = [DomainMatrix.from_list(X, ZZ) for X in TABLE["systems"]]
    n = test = rank = 0
    legal = Counter()
    bad = Counter()
    first = []
    paid = []
    for B in near(1, cut - min(P) - TABLE["prices"][0][-1]):
        n += 1
        V = replacements(B, 1, MASKS.values())
        if not V or quote(B, V, False) > cut:
            continue
        test += 1
        R = change(B, A)
        if not R:
            continue
        rank += 1
        p = quote(B, R, False)
        if p > cut:
            continue
        legal[p] += 1
        if not nested(R)[1]:
            continue
        bad[p] += 1
        if p <= 30257:
            first.append([p, B])
        s = sums(B)
        for t, M in caps.items():
            if p <= s + t <= cut and nested({j: r & M for j, r in R.items()})[1]:
                paid.append([s + t, B])
                break
    B = mask([0, 1, 2, 3, 4, 5, 14, 16])
    assert first == [[30257, B]] and paid == [[30267, B]]
    R = change(B, A)
    assert quote(B, R, True) == 30257
    i, j, k = 0, 2, 4
    s, t, u = 7, 18, 15
    Y = mask([s, t, u])
    assert [R[x] & Y for x in (i, j, k)] == [Y ^ (1 << x) for x in (s, t, u)]
    assert not R[i] & R[j] & R[k] and sums(B) + P[t] == cut
    return {
        "considered": [n, test, rank],
        "feasible": sorted(legal.items()),
        "failures": sorted(bad.items()),
        "first": first,
        "capped": paid,
        "table": [[i, r] for i, r in R.items()],
        "triple": [[i, j, k], [s, t, u]],
    }
