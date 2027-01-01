"""Fermat switches, spanning trees and prices of recovering a labelled flow."""

from collections import Counter
from itertools import combinations, permutations, product
from math import gcd

from ._write import emit


def triples(a, b, c, d):
    return tuple(
        tuple(i % d for i in t)
        for t in (
            (a, b, -a - b),
            (-a, c, a - c),
            (-b, -c, b + c),
            (a + b, c - a, -b - c),
        )
    )


def types(t, d):
    if any(0 in v for v in t):
        return ()
    rows = []
    for j in range(1, (d + 1) // 2):
        if gcd(j, d) > 1:
            continue
        row = tuple(3 - 2 * (sum(j * x % d for x in v) // d) for v in t)
        assert not sum(row) and set(row) == {-1, 1}
        rows.append("".join("+" if x == 1 else "-" for x in row))
    return tuple(rows)


def opposite(rows):
    return [
        p for p in combinations(range(4), 2) if all(r[p[0]] != r[p[1]] for r in rows)
    ]


def signs(d):
    good = []
    for abc in product(range(1, d), repeat=3):
        t = triples(*abc, d)
        r = types(t, d)
        if r and not opposite(r):
            good.append((abc, t, r))
    return {
        "count": len(good),
        "first": next(iter(good), None),
        "ordered": len({z[-1] for z in good}),
    }


def sextic():
    x, y, z = triples(1, 1, 3, 7), triples(1, 2, 4, 9), triples(1, 1, 1, 7)
    assert not types(z, 7)
    labelings = set()
    balanced = sorted({"".join(r) for r in permutations("++--")})
    required = {r for r in product(balanced, repeat=3) if not opposite(r)}
    for t, d in [(x, 7), (y, 9)]:
        rows = types(t, d)
        realized = {
            types(tuple(tuple((s * j) % d for j in v) for v in order), d)
            for s in (1, -1)
            for order in permutations(t)
        }
        assert realized == required
        labelings.add(rows)
    return {"required": len(required), "realized": sorted(labelings)}


def support(d):
    # Four triples are the oriented stars of K4. Match half edges 01 02 12 03 13 23.
    edge = [(0, 1), (0, 2), (1, 2), (0, 3), (1, 3), (2, 3)]

    def cut(t):
        parts = [{j} for j in range(4)]
        for i in t:
            a, b = edge[i]
            u, v = (next(z for z in parts if w in z) for w in [a, b])
            if u == v:
                return False
            u.update(v)
            parts.remove(v)
        return True

    trees = [t for t in combinations(range(6), 3) if cut(t)]

    def mat(a, b, c):
        return tuple(v % d for v in (a, b, c, -a - b, a - c, b + c))

    flows = [mat(1, b, c) for b, c in product(range(d), repeat=2) if all(mat(1, b, c))]
    # Pairing of normalized coordinates against all translated planes.
    panel = []
    for tree in trees:
        read = [i for i in range(6) if i not in tree]
        restrictions = [
            tuple(x[i] * pow(x[read[0]], -1, d) % d for i in read) for x in flows
        ]
        assert len(set(restrictions)) == len(flows)
        price = []
        for k in range(1, 4):
            for picks in combinations(read, k):
                hist = Counter(
                    tuple(x[i] * pow(x[picks[0]], -1, d) % d for i in picks)
                    for x in flows
                )
                price.append(
                    (
                        picks,
                        len(hist),
                        max(hist.values()),
                        sum(i == 1 for i in hist.values()),
                    )
                )
        panel.append(
            {
                "edges": tree,
                "type": "star"
                if any(len([i for i in tree if z in edge[i]]) == 3 for z in range(4))
                else "path",
                "prices": price,
            }
        )
    return {"lines": flows, "trees": panel}


def excess(d, p):
    # Sum against an external nonzero character on each of p+1 paired coordinates.
    from math import comb

    h = [(1 - (1 - d) ** r) // d for r in range(p + 2)]
    total = sum(comb(p + 1, r) * (-1) ** (p + 1 - r) * h[r] for r in range(p + 2))
    assert total == (-1) ** p * d**p
    return h


def trace_matrix(d, e):
    # Tr(pi^e zeta^(i-j)). Mod out by the d-th cyclotomic polynomial via convolution.
    coef = [1] + [0] * (d - 1)
    for _ in range(e):
        coef = [x - coef[i - 1] for i, x in enumerate(coef)]
    return [
        [d * coef[(j - i) % d] - sum(coef) for j in range(d - 1)] for i in range(d - 1)
    ]


def smith(A):
    from sympy import ZZ, Matrix
    from sympy.matrices.normalforms import smith_normal_form

    return [abs(int(x)) for x in smith_normal_form(Matrix(A), domain=ZZ).diagonal()]


def ideal(d, e):
    q, r = divmod(e, d - 1)
    return [d**q] * (d - 1 - r) + [d ** (q + 1)] * r


def lattice(d, p):
    L = p * (d - 4) + 1
    base = (d - 1) * (2 * p - 2)
    s = {}
    for i, key in enumerate(["unscaled", "legacy", "internal"]):
        matrix = [[x * d ** (2 * p - 2) for x in row] for row in trace_matrix(d, L * i)]
        diag = smith(matrix)
        assert diag == ideal(d, base + i * L + d - 2)
        s[key] = diag
    return {
        "degree": d,
        "dimension": p,
        "excess": excess(d, p),
        "lattice": L,
        "denominator": d ** ((L + d - 2) // (d - 1)),
        "read": s,
    }


def late(d):
    points = list(permutations(range(2, d), 2))
    walls = {tuple(x for x in points if x[0] == a) for a in range(d)}
    walls.update(
        tuple(x for x in points if (x[1] - u * x[0] - v) % d == 0)
        for u, v in product(range(d), repeat=2)
    )
    assert max(map(len, walls)) == d - 3
    # Compare arbitrary affine tests to coordinate purchases for two named words.
    axis = [{x for x in points if x[i] == a} for i in range(2) for a in range(2, d)]
    L = 2 * d - 7
    recipes = {}
    for x in points:
        recipes[x] = [
            set(js)
            for js in combinations(range(len(axis)), L)
            if set(points) - set.union(*(axis[j] for j in js)) == {x}
        ]
    tariff = Counter()
    for x, y in combinations(points, 2):
        a, b = sorted(range(2), key=lambda j: x[j] == y[j])
        both = [
            {z for z in points if z[a] == v}
            for v in range(2, d)
            if v not in (x[a], y[a])
        ]
        for u, v in zip(
            *[[t for t in range(2, d) if t not in w] for w in [x, y]], strict=True
        ):
            both.append(
                {
                    z
                    for z in points
                    if ((z[b] - u) * (y[a] - x[a]) - (v - u) * (z[a] - x[a])) % d == 0
                }
            )
        assert len(both) == L - 1 and set(points) - set.union(*both) == {x, y}
        tariff[min(len(A | B) for A in recipes[x] for B in recipes[y])] += 1
    return {
        "axis": tariff,
        "all_affine": L + 1,
        "full_stock": len(axis),
        "incidence": Counter(map(len, walls)),
    }


def run():
    return {
        "signs": {d: signs(d) for d in range(3, 14)},
        "sextic": sextic(),
        "seventh": support(7),
        "prices": [lattice(d, p) for d, p in product([5, 7, 11], [1, 2, 3, 5])],
        "late": late(7),
    }


if __name__ == "__main__":
    emit(run)
