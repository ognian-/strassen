"""Minimum coefficient dimension for twisted trace selectors and their returns."""

from collections import defaultdict
from fractions import Fraction
from itertools import product
from math import comb

from .descent import alpha

C = tuple(range(16))
B = tuple(c for c in C if alpha(c) == c)


def sign(x, y):
    return (-1) ** ((x & y).bit_count() % 2)


def alpha_dual(x):
    return sum(int(sign(x, alpha(2**j)) < 0) << j for j in range(4))


def norm(x, d):
    return (0, x, x ^ alpha(x), alpha(x))[d % 4]


def goal(d, x):
    return sum(x ^ (alpha(t) if d % 2 else t) == t for t in C)


def units(n):
    return [[int(i == j) for j in range(n)] for i in range(n)]


def mul(A, B):
    return [
        [
            sum(a * b for a, b in zip(row, col, strict=True) if a and b)
            for col in zip(*B)
        ]
        for row in A
    ]


def model(name):
    """Integral representation matrices in the character basis."""
    classes = defaultdict(list)
    for x in C:
        y = alpha_dual(x)
        assert alpha_dual(y) == x
        if x <= y:
            classes[tuple(sign(x, g) for g in B)].append(x)
    trivial = (1, 1, 1, 1)
    assert len(classes) == 4 and len(classes[trivial]) == 4
    labels = classes.pop(trivial)
    blocks = [units(4)]
    if name == "relative":
        labels += [0, 0]
        blocks.append([[0, -1], [1, 0]])
    for i, ls in enumerate(classes.values()):
        assert len(ls) == 2
        if name == "base":
            continue
        for x in ls if name == "regular" else ls[:1]:
            a = 2 if name in ("two", "four") else 1
            M = [[0, -3], [1, 2]] if name == "four" and i == 0 else [[a]]
            u = units(len(M))
            y = alpha_dual(x)
            labels.extend([x] * len(M) + [y] * len(M))
            blocks.append([[0] * len(M) + r for r in M] + [r + [0] * len(M) for r in u])
    L = [[0] * len(labels) for _ in labels]
    i = 0
    for A in blocks:
        for j, r in enumerate(A):
            L[i + j][i : i + len(A)] = r
        i += len(A)
    assert len(L) == i
    for i, j in product(range(len(L)), repeat=2):
        assert not L[i][j] or labels[i] == alpha_dual(labels[j])
    return labels, L


def examine(name, D=12):
    labels, L = model(name)
    A = units(len(L))
    out = []
    for d in range(1, D + 1):
        A = mul(A, L)
        v = [sum(row[i] * sign(x, labels[i]) for i, row in enumerate(A)) for x in C]
        hits = [norm(x, d) for x in C]
        coeff = v[0]
        target = [goal(d, x) for x in C]
        out.append(
            {
                "d": d,
                "scalar": coeff,
                "all": v == target,
                "descending": all(v[t] == target[t] for t in hits),
                "relative": bool(coeff)
                and all(v[t] * target[0] == target[t] * coeff for t in hits),
            }
        )
    return {"size": len(L), "observations": out}


def odd(m, s):
    # Newton denominator of smallest dimension for prescribed odd powers.
    assert 1 <= s <= m

    def elt(i, j):
        k = 2 * i + 1 - j
        return Fraction(comb(m, k) if 0 <= k <= m else 0)

    A = [[elt(i, j) for j in range(1, s + 1)] + [-elt(i, 0)] for i in range(s)]
    det = 1
    for i in range(s):
        x = A[i][i]
        assert x > 0
        det *= x
        A[i] = [y / x for y in A[i]]
        for k, r in enumerate(A):
            if k != i:
                A[k] = [y - r[i] * z for y, z in zip(r, A[i], strict=True)]
    V = [Fraction(1)] + [row[-1] for row in A]
    second = (-1) ** s * V[-1] * det
    assert det.denominator == second.denominator == 1 and second > 0
    powers = [0]
    for i in range(1, 2 * s):
        u = (i * V[i] if i <= s else 0) + sum(
            V[k] * powers[i - k] for k in range(1, min(i - 1, s) + 1)
        )
        powers.append(-u)
        if i % 2:
            assert powers[-1] == m
    return {
        "m": m,
        "s": s,
        "minors": [int(det), int(second)],
        "polynomial": [str(v) for v in V],
    }


def run():
    data = {
        name: examine(name) for name in ("base", "two", "four", "relative", "regular")
    }
    for name, price, f, g in [
        ("base", 4, 1, 1),
        ("two", 10, 3, 5),
        ("four", 12, 5, 5),
        ("relative", 12, 1, 12),
        ("regular", 16, 12, 12),
    ]:
        r = data[name]
        assert r["size"] == price
        for key, b in [("descending", f), ("relative", g)]:
            times = r["observations"]
            assert all(t[key] for t in times[:b]) and (b == 12 or not times[b][key])
    assert all(t["all"] for t in data["regular"]["observations"])
    return {
        "component": list(B),
        "models": data,
        "pascal": [odd(m, s) for m in (1, 2, 4, 8, 16) for s in range(1, m + 1)],
    }
