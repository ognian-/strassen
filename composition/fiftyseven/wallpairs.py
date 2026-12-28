"""An index of two shared across a growing set of last-radius directions."""

from collections import Counter
from itertools import combinations

from sympy import Matrix

from . import _hills as H


def first(m):
    # Compare every low-radius answer of the separated-block projection
    # to the classification. Preserve the actual signs in this test.
    low = H.within(m, 0)
    near = H.within(m, 1)
    assert set(low) == {((g, 1),) for g in H.keys(m)}
    assert all(1 <= sum(abs(v) for _, v in w) <= 2 for w in near)
    pairs = H.all_pairs(m, False)
    assert set(pairs) <= set(near)
    comps = H.components(m, near)
    assert all(len(q) <= 4 for q, _, _ in comps)
    classes = Counter((len(q), int(z is not None)) for q, t, z in comps)
    return {
        "m": m,
        "rank": len(low),
        "next": len(near),
        "pairs": sum(len(w) == 2 for w in near),
        "doubles": sum(len(w) == 1 and w[0][-1] == 2 for w in near),
        "types": [[*k, v] for k, v in sorted(classes.items())],
        "example": next(([q, tree, z] for q, tree, z in comps if len(q) == 4), None),
    }


def descents(p):
    return [i for i in range(len(p) - 1) if p[i] > p[i + 1]]


def trace(m, mask, extra):
    # Reflect around the centre and move it to m. Prescribe the last
    # descents in reverse to stop accidental intermediate disclosures.
    n = 2 * m
    h = m // 2
    R = H.level(m)
    chosen = [i for i in range(n) if mask >> ((m - i) % n) & 1]
    rest = [i for i in range(n) if i not in chosen]
    assert len(chosen) == m and sum(x < m for x in chosen) == h - 1
    p = rest[: h + 1] + chosen + rest[h + 1 :]
    origin = list(range(n))
    rev = []
    peak = R + extra
    for j in range(peak):
        f = descents(p)
        if j == 0:
            assert f == [h, 3 * h]
            x = h
        elif j == 1:
            assert f == [h - 1, h + 1, 3 * h]
            x = 3 * h
        else:
            if j == 2:
                assert f == [h - 1, h + 1, 3 * h - 1, 3 * h + 1]
            x = f[0]
        if 0 < j <= extra:
            assert min(sum(i % m != g for i in f) for g in range(m)) >= 2
        p[x], p[x + 1] = p[x + 1], p[x]
        assert 2 <= x % m <= m - 2
        rev.append(x)
    assert p == origin
    w = rev[::-1]
    for i, x in enumerate(w + rev):
        p[x], p[x + 1] = p[x + 1], p[x]
        if i == peak - 1:
            z = sum(1 << j for j in p[h + 1 : 3 * h + 1])
            assert z == sum(1 << j for j in chosen)
    assert p == origin
    return w


def build(m):
    data = H.all_pairs(m, True)
    [(q, tree, extra)] = H.components(m, data)
    assert extra is not None
    cols = H.keys(m)
    assert set(q) == set(cols)
    basis = []
    words = []
    gates = set()
    for e in tree + [extra]:
        i, j, t = data[e]
        mask, v = H.panel(m, i, j, t)
        w = trace(m, mask, 1 + int(t is not None))
        actual = sum(1 << x for x in range(2 * m) if mask >> ((m - x) % (2 * m)) & 1)
        direct = H.true_row(m, actual)
        assert (
            Counter({a: -b for a, b in v.items()}) == direct and H.signed(direct) == e
        )
        gates.update(x % m for x in w)
        words.append([i, j, t, mask, e, w])
        basis.append([direct[g] for g in cols])
    idx = abs(int(Matrix(basis).det(method="domain-ge")))
    assert idx == 2 and all(sum(v) % 2 == 0 for v in basis)
    return {
        "m": m,
        "R": H.level(m),
        "keys": cols,
        "options": len(data),
        "gates": sorted(gates),
        "index": idx,
        "closed": 2 * sum(len(a[-1]) for a in words),
        "events": words,
    }


def moves(m):
    # Build edges of the sorted-gap graph at arbitrary m >= 24,
    # including both raw trips whose difference gives a transferred block.
    h = m // 2
    vertices = H.keys(m)
    links = {}
    for x in vertices:
        for i, j in combinations(range(3), 2):
            for d in (-1, 1):
                y = list(x)
                y[i] += d
                y[j] -= d
                y = tuple(y)
                if y not in vertices or x >= y:
                    continue
                a, b, c = x
                marks = [0, a + 2, a + b + 4]
                inc = i if d == 1 else j
                dec = j if d == 1 else i
                if (inc + 1) % 3 == dec:
                    index = dec
                    t = (marks[index] + 1) % m
                else:
                    index = inc
                    t = marks[index]
                p, q = [v for j, v in enumerate(marks) if j != index]
                for r in range(h):
                    if (t - r) % h in (0, 1):
                        continue
                    if all(H.entry(m, p, q, z)[0] is not None for z in (r, r + h)):
                        break
                else:
                    raise AssertionError
                i1, j1 = sorted(((p - r - 1) % m, (q - r - 1) % m))
                t1 = (t - r - 1) % m
                _, u = H.panel(m, i1, j1)
                _, v = H.panel(m, i1, j1, t1)
                u.update(v)
                assert H.signed(u) == ((x, 1), (y, 1))
                links[x, y] = [i1, j1, t1]
    # Explicit connected tree and one additional odd-cycle edge.
    take = []
    for a, b, c in vertices[1:]:
        p = (a - 1, b, c + 1) if a else (0, b - 1, c + 1)
        take.append([p, (a, b, c), *links[p, (a, b, c)]])
    triangle = ((0, 4, m - 10), (1, 3, m - 10))
    take.append([*triangle, *links[triangle]])
    return [m, len(vertices), len(links), take]


def run(times, inputs):
    near = [first(m) for m in range(10, 25, 2)]
    actual = [build(m) for m in range(10, 25, 2)]
    general = [moves(m) for m in (24, 26, 32, 48)]
    return {"near": near, "physical": actual, "growing": general}
