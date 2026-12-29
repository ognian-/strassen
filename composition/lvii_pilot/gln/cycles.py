"""Two different cubes, with shuffled labels and Frobenius powers retained."""

import hashlib
import json
from collections import Counter
from itertools import combinations, permutations, product
from math import comb, factorial, gcd, lcm, prod

from . import collision, folded, release

PINS = {
    "theory153-collision-panel.json": "ad85344d5557da84f1831994c89dccb56c44d46f61a4e942e714f8ff26b9d03a",
    "theory161-mobius-receivers-panel.json": "0015303cba51409ab53bd0ece3582d5210b3666d77bd015f85f2e0c2349d9168",
    "theory161-divided-incidence-panel.json": "7855d3d46c5e38c58982455bf586dde640cc0fa15ab6a7ef65ca0c9410b1fdcc",
}


def cartan_product(radius, edges):
    C = [[2 * int(i == j) for j in range(radius)] for i in range(radius)]
    for i, j in edges:
        C[i][j] = C[j][i] = -1
    return C


def reflect(roots, i, t):
    a = list(t)
    a[i] -= sum(b * c for b, c in zip(roots[i], t, strict=True))
    return tuple(a)


def system(C):
    R = {tuple(int(k == i) for k in range(len(C))) for i in range(len(C))}
    remaining = list(R)
    while remaining:
        a = remaining.pop()
        for i in range(len(C)):
            b = reflect(C, i, a)
            if b not in R:
                remaining.append(b)
                R.add(b)
    assert all(min(r) >= 0 or max(r) <= 0 for r in R)
    assert all(tuple(-v for v in r) in R for r in R)
    return sorted(R)


def power(p, k):
    t = list(range(len(p)))
    for _ in range(k):
        t = [p[i] for i in t]
    return tuple(t)


def cycle_type(p):
    return sorted(a.bit_count() for a in release.loops(p))


def grouping(p):
    t = cycle_type(p)
    order = lcm(*t)
    rank = prod(2**j - 1 for j in t)
    trace = [prod((1 << gcd(k, j)) - 1 for j in t) for k in range(1, order + 1)]
    assert trace[0] == 1 and trace[-1] == rank
    if len(p) < 10:
        X = set(range(1 << len(p)))
        Y = {s for s in X if all(s & b for b in release.loops(p))}
        assert [
            sum(release.moved(s, power(p, k)) == s for s in Y)
            for k in range(1, order + 1)
        ] == trace
    return {"cycles": t, "order": order, "grouped_rank": rank, "trace": trace}


def dynkin(C, p):
    R = system(C)
    h = [sum(a) for a in R]
    m = len(R)
    w = prod(2 * l for l in h)
    trial = tuple(R.index(tuple(a[i] for i in p)) for a in R)
    return {
        "m": m,
        "positive_heights": sorted(l for l in h if l > 0),
        "product": w,
        "highest_scalar": w * factorial(m),
        "simple": grouping(p),
        "roots": grouping(trial),
    }


def orient_factor(p):
    cycles = release.loops(p)
    m = len(p)
    n = 0
    full = (1 << m) - 1
    # Unshifted column signs, vs determinant of the permutation on unreleased sites.
    for s in range(1 << m):
        if release.moved(s, p) != s:
            continue
        z = s ^ full
        minus = [i for i in range(m) if z >> i & 1]
        eps = (-1) ** sum(p[i] > p[j] for i, j in combinations(minus, 2))
        v = (-1) ** len(minus) * eps
        assert eps == release.koszul(s, p)
        assert v == (-1) ** sum(bool(z & b) for b in cycles)
        n += 1
    assert n == 1 << len(cycles)
    return n


def flag_cycle(n):
    v = {}
    for p in permutations(range(n)):
        face = 0
        order = []
        for i in p[:-1]:
            face |= 1 << i
            order.append(face)
        v[tuple(order)] = (-1) ** sum(a > b for a, b in combinations(p, 2))
    boundary = Counter()
    for a, b in v.items():
        for i in range(len(a)):
            boundary[a[:i] + a[i + 1 :]] += b * (-1) ** i
    assert all(x == 0 for x in boundary.values())
    for i in range(n - 1):
        p = list(range(n))
        p[i], p[i + 1] = p[i + 1], p[i]
        assert all(v[tuple(release.moved(x, p) for x in a)] == -b for a, b in v.items())
    sizes = {
        str(k): sum((-1) ** (k + 2 - j) * comb(k + 2, j) * j**n for j in range(k + 3))
        for k in range(n - 1)
    }
    assert sizes[str(n - 2)] == len(v) == factorial(n)
    return {"sites": n, "chain_counts": sizes, "top_terms": len(v)}


def cube(n, p):
    X = set(range(1 << n))
    D = release.columns(X, n, release.edges(X, n))
    for z in D.values():
        assert not release.apply_d(z, D)
    assert release.chain_map(X, p, D) and not any(release.betti(X, n, D))
    t = release.trace(X, p)
    wrong = release.trace(X, p, False)
    assert not t
    raw = release.diagonal(X, p)
    assert not release.trace(raw, tuple(range(len(release.loops(p)))))
    return {
        "sites": n,
        "cycles": cycle_type(p),
        "fixed": len(raw),
        "signed": t,
        "unoriented": wrong,
    }


def directional(n):
    # A cube supported on the two constant vertices.
    p = (1, 2, 0, *range(3, n))
    h = {0, (1 << n) - 1}
    D = release.columns(h, n, release.edges(h, n))
    assert release.chain_map(h, p, D)
    z = release.diagonal(h, p)
    d = len(release.loops(p))
    V = release.betti(z, d, release.columns(z, d, []))
    wrong = release.betti(z, d, release.columns(z, d, release.edges(z, d)))
    return {
        "sites": n,
        "old": release.betti(h, n, D),
        "tied": V,
        "changed_arrows": wrong,
        "trace": release.trace(h, p),
    }


def term_counts(m, d):
    terms = {(0,) * m: 1}
    for _ in range(d):
        out = Counter()
        for a, b in terms.items():
            for j in range(m):
                v = list(a)
                v[j] += 1
                out[tuple(v)] += b
        terms = dict(out)
    return terms


def erase(poly, i):
    return {k: v for k, v in poly.items() if not k[i]}


def difference(a, b):
    v = Counter(a)
    v.subtract(b)
    return {t: c for t, c in v.items() if c}


def polarization(m, d):
    return sum((-1) ** (m - j) * comb(m, j) * j**d for j in range(m + 1))


def polynomial_check():
    count = 0
    for m in range(1, 13):
        for d in range(m + 1):
            t = polarization(m, d)
            assert t == (factorial(m) if d == m else 0)
            count += 1
            if m > 6:
                continue
            terms = term_counts(m, d)
            assert sum(terms.values()) == m**d
            for i in range(m):
                assert erase(erase(terms, i), i) == erase(terms, i)
                for j in range(i):
                    assert erase(erase(terms, i), j) == erase(erase(terms, j), i)
            for i in reversed(range(m)):
                terms = difference(terms, erase(terms, i))
            assert terms == ({(1,) * m: t} if d == m else {})
    return count


def controls():
    xy = term_counts(2, 2)
    missed = difference(xy, erase(xy, 1))
    assert missed == {(0, 2): 1, (1, 1): 2}

    # Substitute x=y or x=0 on the span of x,y.
    def g(t):
        return (0, sum(t))

    def f(t):
        return (0, t[1])

    def complement(op, t):
        return tuple(a - b for a, b in zip(t, op(t), strict=True))

    v = (1, 0)
    assert f(f(v)) == f(v) and g(g(v)) == g(v)
    u = complement(f, complement(g, v))
    w = complement(g, complement(f, v))
    assert f(u) == (0, 0) != g(u) and g(w) == (0, 0) != f(w)
    # Restrict to states 00,11, extending by zero at the other two.
    cube = set(range(4))
    z = {i: int(i == 0) for i in cube}

    def op(i, v):
        return collision.transfer(cube, 1 << i, v)

    def keep(v):
        return {j: v[j] if j in (0, 3) else 0 for j in cube}

    z1 = op(1, z)
    q = {i: z1[i] - keep(z1)[i] for i in cube}
    plain = keep(op(0, z1))
    comp = keep(op(0, keep(z1)))
    leak = keep(op(0, q))
    assert plain == {i: comp[i] + leak[i] for i in cube}
    assert leak[3] == 1
    return {
        "noncommuting": [u, w],
        "missed_polynomial": [[list(k), v] for k, v in sorted(missed.items())],
        "entry_00_to_11": [plain[3], comp[3], leak[3]],
    }


def powers():
    count = 0
    pairs = 0
    seen = set()
    for n in range(1, 7):
        X = set(range(1 << n))
        for p in permutations(range(n)):
            pairs += orient_factor(p)
            t = tuple(cycle_type(p))
            if t not in seen:
                seen.add(t)
                grouping(p)
            v = release.trace(X, p)
            assert v == 0
            count += 1
    assert count == 873 and pairs == 5912
    return {"permutations": count, "pairs": pairs, "types": len(seen)}


def named_partitions():
    # Historical labels 1,2,3 with the first site singled out as root.
    a = list(folded.partitions(3))

    def name(B):
        return "|".join("".join(str(i + 1) for i in range(3) if v >> i & 1) for v in B)

    pairs = sorted(
        [name(b), name(c)] for b in a for c in a if collision.refinement(b, c)
    )
    paths = sorted(["1|2|3", name(b), "123"] for b in a if len(b) == 2)
    return pairs, paths


def old_panel(root):
    for name, pin in PINS.items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == pin
    a, b, c = [json.loads((root / name).read_bytes()) for name in PINS]
    corr = {
        "order_pairs": named_partitions()[0],
        "maximal_collision_chains": named_partitions()[1],
    }
    assert all(sorted(a["collision"][k]) == v for k, v in corr.items())
    for r in b["squarefree"]:
        u = flag_cycle(r["support_rank"])
        assert (
            r["primitive"]
            and r["transposition_is_minus"]
            and r["top_cycle_terms"] == u["top_terms"]
        )
        assert r["chain_counts"] == u["chain_counts"]
    for row in c["subset_cuts"]:
        e = row["e"]
        v = {
            str(k): prod(comb(i, j) for i, j in zip(e, k, strict=True))
            for k in product(*(range(a + 1) for a in e))
        }
        assert v == row["actual"]
    for r in c["factorial_defects"]:
        assert r["divided_coefficient"] == prod(
            comb(x + y, y) for x, y in zip(r["a"], r["b"], strict=True)
        )
    return list(PINS)


def run():
    data = {
        "A1": dynkin(cartan_product(1, []), (0,)),
        "A2": dynkin(cartan_product(2, [(0, 1)]), (1, 0)),
        "D4": dynkin(cartan_product(4, [(i, 3) for i in range(3)]), (1, 2, 0, 3)),
    }
    assert data["D4"]["roots"]["trace"] == [1, 1, 7**6]
    assert data["D4"]["simple"]["trace"] == [1, 1, 7]
    n = polynomial_check()
    assert n == 90
    return {
        "archived": PINS,
        "signs": powers(),
        "powers": n,
        "systems": data,
        "chains": [flag_cycle(k) for k in range(2, 7)],
        "constant": [
            cube(*args) for args in ((2, (1, 0)), (4, (1, 2, 0, 3)), (4, (1, 0, 3, 2)))
        ],
        "tied": [directional(3), directional(4)],
        "controls": controls(),
        "collision": named_partitions(),
    }
