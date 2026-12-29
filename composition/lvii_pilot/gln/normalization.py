"""Weil–Deligne normalization, derivative tests and the dimension of nonregularity."""

import hashlib
import json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, pairwise, product

from . import monodromy as m


def hom(v, w, t=0):
    """Degree t maps of interval modules commuting with the arrows."""
    return sum(c <= a + t <= d <= b + t for (a, b), (c, d) in product(v, w))


def top(f):
    ans = []
    for level in range(1, max(f) + 1):
        a = None
        for i, k in enumerate((*f, 0)):
            if k >= level:
                if a is None:
                    a = i
            elif a is not None:
                ans.append((a, i - 1))
                a = None
    return tuple(sorted(ans))


def forget(t):
    return tuple((i, i) for a, b in t for i in range(a, b + 1))


def links(limit):
    out = []
    for n in range(1, limit + 1):
        hist = Counter()
        for f in m.compositions(n):
            reg = top(f)
            assert hom(reg, reg, -1) == 0
            arrow = sum(x * y for x, y in pairwise(f))
            gauge = sum(x * x for x in f)
            for t in m.modules(f):
                codim = arrow - gauge + hom(t, t)
                assert hom(t, t, -1) == codim
                assert (codim == 0) == (t == reg)
                hist[codim] += 1
            for k in range(len(f)):
                assert m.ranks(reg, len(f), k) == tuple(
                    min(f[i : i + k + 1]) for i in range(len(f) - k)
                )
        out.append({str(k): v for k, v in hist.items()})
    return out


def legacy():
    types = {"W1": ((0, 0),), "W2": ((0, 1),), "W3": ((0, 2),)}
    for t in ("W2", "W3"):
        types[t + "zero"] = forget(types[t])
    table = {}
    lost = {}
    for (a, v), (b, w) in product(types.items(), repeat=2):
        table[a + "->" + b] = hom(v, w)
        lost[a + "->" + b] = hom(forget(v), forget(w))
    assert all(lost[k] >= table[k] for k in lost)
    return {
        "homs": table,
        "forget_homs": lost,
        "forget_strict_count": sum(lost[k] > table[k] for k in lost),
    }


def old_panel(root):
    def load(n):
        raw = (root / n).read_bytes()
        return json.loads(raw)["wd"], hashlib.sha256(raw).hexdigest()

    a, ha = load("theory159-wd-building-panel.json")
    b, hb = load("theory160-a2-wd-panel.json")
    assert a["Phi"] == [[2, 0], [0, 1]] and a["N"] == [[0, 1], [0, 0]]
    assert a["Phi_inverse"] == [["1/2", 0], [0, 1]]
    assert b["monodromy_filtration"]["Phi_weights"] == [4, 2, 1]
    assert b["rank3_to_rank2_quotient"]
    u = legacy()
    assert {k: b[k] for k in u} == u
    for j in (2, 3):
        t = b["tensors"][f"W2xW{j}"]
        assert t["nilpotent_rank"] == 2 * j - sum(
            m.tensor_kernel(((0, 1),), j).values()
        )
        assert t["nilpotent_index"] == j + 1
    return ha, hb


def recurrence(a, b, k):
    t = a + b
    d = a * b
    c = [1, t]
    while len(c) <= k:
        c.append(t * c[-1] - d * c[-2])
    return c[: k + 1]


def symmetric():
    size = 0
    for a, b in product([Fraction(1, 2), Fraction(1, 3), -2, -1, 1, 2, 3], repeat=2):
        c = recurrence(a, b, 12)
        for k, r in enumerate(c):
            assert r == sum(a**j * b ** (k - j) for j in range(k + 1))
            size += 1
        assert c[2] - a**2 - b**2 == a * b
    return {
        "cases": size,
        "q2_traces": [str(x) for x in recurrence(Fraction(1, 2), 1, 8)],
        "q2_power_two": "5/4",
    }


def operator(grades, moves, mode):
    """Return grades and sparse columns on a power. A missing move means zero."""
    basis = tuple(combinations(range(len(grades)), 2))
    if mode == "sym":
        basis += tuple((i, i) for i in range(len(grades)))

    def wedge(i, j):
        if i is None or j is None or (i == j and mode != "sym"):
            return Counter()
        s = 1 if mode == "sym" or i <= j else -1
        return Counter({basis.index(tuple(sorted((i, j)))): s})

    columns = []
    for i, j in basis:
        if mode == "wrong":
            x = wedge(moves.get(i), moves.get(j))
        else:
            x = wedge(moves.get(i), j)
            x.update(wedge(i, moves.get(j)))
        columns.append({i: c for i, c in x.items() if c})
    return tuple(grades[i] + grades[j] for i, j in basis), columns


def null(grades, columns):
    parts = defaultdict(list)
    for i, w in enumerate(grades):
        parts[w].append(columns[i])
    return +Counter({w: len(v) - m.fraction_free_rank(v) for w, v in parts.items()})


def primitive(t, q=2):
    return [
        str(sum((Fraction(1, q**b) for a, b in t if b - a == j), Fraction()))
        for j in range(3)
    ]


def four():
    # Physical coordinates 1,2,3,4 are numbered 0,1,2,3 here.
    g = (2, 1, 1, 0)
    row = {}
    for name, p in (("A", {1: 0, 3: 1}), ("B", {1: 0, 3: 2})):
        assert all(g[j] == g[i] + 1 for i, j in p.items())
        assert set(range(4)) - p.keys() == {0, 2}
        blocks = []
        for i in sorted(set(range(4)) - set(p.values())):
            j = i
            while j in p:
                j = p[j]
            blocks.append((g[i], g[j]))
        t = tuple(sorted(blocks))
        actual = {}
        for op in ("alt", "sym", "wrong"):
            grades, cols = operator(g, p, op)
            assert all(
                grades[j] == grades[i] + (2 if op == "wrong" else 1)
                for i, col in enumerate(cols)
                for j in col
            )
            actual[op] = sorted(null(grades, cols).elements())
        row[name] = {
            "intervals": t,
            "square_rank": sum(j in p for j in p.values()),
            "kernel_grades": sorted(m.spectrum(t, 1).elements()),
            "primitive": primitive(t),
            "tensor2": sorted(m.tensor_kernel(t, 2).elements()),
            "regular_obstruction": hom(t, t, -1),
            **actual,
        }
    a, b = row.values()
    assert a["kernel_grades"] == b["kernel_grades"] == [1, 2]
    assert (a["alt"], b["alt"]) == ([3, 3], [1, 2, 3, 3])
    assert (a["square_rank"], b["square_rank"]) == (1, 0)
    assert a["wrong"] != a["alt"] and b["wrong"] != b["alt"]
    assert a["tensor2"] != b["tensor2"]
    assert (a["regular_obstruction"], b["regular_obstruction"]) == (0, 1)
    return row


def exact_sequence():
    # Cut a string just after degree b. Rejoining removes one spurious endpoint b.
    checks = 0
    for n in range(2, 12):
        for b in range(n - 1):
            t = ((0, n - 1),)
            sub, quot = ((b + 1, n - 1),), ((0, b),)
            split = sub + quot
            assert m.spectrum(split, 1) == m.spectrum(sub, 1) + m.spectrum(quot, 1)
            assert m.spectrum(split, 1) == m.spectrum(t, 1) + Counter({b: 1})
            checks += 1
    return checks


def monomials(n):
    for x in range(n + 1):
        for y in range(n - x + 1):
            for z in range(n - x - y + 1):
                yield (x, y, z, n - x - y - z)


def power_derivative(t, n, characteristic=0):
    """Kernel on Sym^n of D_t = x d_y + (t y+(1-t) z) d_w."""

    def col(x, y, z, w):
        data = {
            (x + 1, y - 1, z, w): y,
            (x, y + 1, z, w - 1): w * t,
            (x, y, z + 1, w - 1): w * (1 - t),
        }
        if characteristic:
            data = {k: v % characteristic for k, v in data.items()}
        return {k: v for k, v in data.items() if v}

    def rank(cols):
        if not characteristic:
            return m.fraction_free_rank(cols)
        pivots = {}
        for q in cols:
            v = q.copy()
            while v:
                i = min(v)
                if i not in pivots:
                    pivots[i] = v
                    break
                p = pivots[i]
                w = {
                    r: (v.get(r, 0) * p[i] - p.get(r, 0) * v[i]) % characteristic
                    for r in v.keys() | p.keys()
                }
                v = {r: x for r, x in w.items() if x}
        return len(pivots)

    groups = defaultdict(list)
    for x, y, z, w in monomials(n):
        groups[2 * x + y + z].append(col(x, y, z, w))
    return +Counter({i: len(v) - rank(v) for i, v in groups.items()})


def generator_spectrum(n):
    # x^a z^b Q^c has degree a+b+2c, Frobenius exponent 2a+b+2c.
    return Counter(n + a for a in range(n + 1) for _ in range((n - a) // 2 + 1))


def pencil():
    result = []
    for n in range(13):
        expected = generator_spectrum(n)
        assert all(power_derivative(t, n) == expected for t in (0, 1, -1, 3))
        result.append(
            [n, sum(expected.values()), [expected[i] for i in range(n, 2 * n + 1)]]
        )
    modular = []
    for p in (2, 3, 5, 7):
        assert all(
            power_derivative(t, n, p) == generator_spectrum(n)
            for n in range((p + 1) // 2)
            for t in (0, 1)
        )
        for t in (0, 1):
            got = power_derivative(t, p, p)
            assert got[0] == 1 and generator_spectrum(p)[0] == 0
            modular.append(
                [p, t, sum(got.values()), sum(generator_spectrum(p).values())]
            )
    # In each exterior block one unit minor, determinant +t or -t.
    for t in (-5, -1, 0, 1, 2, 16, 27):
        for u, v, w, z in ((t, 0, 1 - t, 1), (1, 0, 1 - t, -t)):
            assert abs(u * z - v * w) == abs(t) and 1 in (u, v, w, z)
    return {"symmetric_powers": result, "characteristic_p_degree_p": modular}


def run():
    assert null(*operator((1, 0), {1: 0}, "sym")) == {2: 1}
    return {
        "historical": legacy(),
        "four": four(),
        "powers": symmetric(),
        "cuts": exact_sequence(),
        "pencil": pencil(),
        "codimensions_by_n": links(8),
    }
