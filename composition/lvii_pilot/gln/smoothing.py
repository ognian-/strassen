"""Frobenius and integral periods on the two-component curve of the crossed example."""

from collections import Counter
from itertools import product
from math import gcd, prod

from sympy import ZZ, Matrix, Poly, symbols
from sympy.matrices.normalforms import smith_normal_form

from .descent import ONE, G, theta
from .excursion import times

H = (2, 2, 4, 4, 1, 1)
E = 4
PLACES = ("0", "infinity", "quadratic", "2", "3")


def cycles(S, F):
    table = {v: F(v) for v in S}
    assert sorted(table) == sorted(table.values())
    result = []
    while table:
        n = 0
        y = x = next(iter(table))
        while True:
            n += 1
            y = table.pop(y)
            if x == y:
                break
        result.append(n)
    return sorted(result)


def orbits():
    # At the two branch points of s^2=T the fourth roots lie in F17.
    def over(c):
        return cycles(
            product([x for x in range(17) if pow(x, 4, 17) == c], repeat=2),
            lambda z: (pow(z[1], -1, 17), z[0]),
        )

    def good(g):
        return cycles(G, lambda x: times(g, theta(x)))

    # At the four poles or zeroes of the two Kummer functions, s is in
    # a single orbit of length 4. At s=lambda the surviving ratio is 4.
    assert (1 - 13) * pow(14, -1, 17) % 17 == 4 and pow(4, 4, 17) == 1
    orbs = [over(16), over(1), [4] * 4, good(ONE), good((1, 0, 1))]
    assert [sum(L) for L in orbs] == [16, 16, 16, 32, 32]
    return orbs


def genus(degree, base, h):
    twice = degree * (2 * base - 2)
    for k in h:
        assert degree % k == 0
        twice += degree - degree // k
    assert twice % 2 == 0
    return twice // 2 + 1


def geometry():
    g2 = genus(3, 0, [3] * 6)
    g = g2 + len(H) - 1
    pieces = [genus(32, i, H) for i in [0, g2]]
    m = sum(32 // h for h in H)
    assert (g2, g, pieces, m) == (4, 9, [9, 137], 112)
    assert sum(pieces) + m - 1 == genus(32, g, []) == 257
    # Also test auxiliary fibres in characteristic seventeen. They do
    # not stand in for the formal smoothing in characteristic zero.
    T = symbols("T")
    s = T * (T * T - 3) * (T - 2) * (T - 3)
    b = (T - 4) ** 2
    assert E % 4 == 0 and all((3 + 1) % h == 0 for h in H)
    assert pow(3, 8, 17) == 16 and 6 % 4 != 0
    p = 17
    info = {}
    for eps in range(1, 17):
        D = Poly(256 * eps**12 * b**12 - 27 * s**4, T, modulus=p)
        assert D.degree() == 24
        val = pow(eps, 4, p)
        if val in info:
            continue
        fixed = []
        for t in range(18):
            S = 0 if t == 17 else int(s.subs(T, t)) % p
            B = 1 if t == 17 else int(b.subs(T, t)) % p
            fixed.append(sum((w**4 - w * S + val * B**4) % p == 0 for w in range(17)))
        info[val] = {"disc_gcd_deg": D.gcd(D.diff()).degree(), "F17_points": sum(fixed)}
    return {"genera": [g2, g, pieces, 257], "specializations_by_eps4": info}


def graph(K):
    """K lists one (width, orbit size) for each orbit of a group on the edges."""
    L, W = zip(*K, strict=True)
    total = sum(W)
    # e_i sum to zero before taking coinvariants. Differences of
    # weighted edges give the cycle form, even with repeated orbits.
    A = Matrix(
        [W]
        + [
            [L[j] * ((j == i) - (j == 0)) for j in range(len(L))]
            for i in range(1, len(L))
        ]
    )
    factors = [abs(int(x)) for x in smith_normal_form(A, domain=ZZ).diagonal()]
    assert all(factors)
    order = prod(factors)
    assert order * E == prod(L) * sum(w * (E // r) for r, w in K)
    return {
        "edges": total,
        "orbits": len(K),
        "order": order,
        "nonunit": dict(sorted(Counter(x for x in factors if x != 1).items())),
        "widths": dict(sorted(Counter(L).items())),
    }


def Fpower(orbs, n):
    return [(e, d // gcd(d, n)) for e, ds in orbs for d in ds for _ in range(gcd(d, n))]


def fixed_groups():
    data = list(zip((2, 2, 1, 4, 4), orbits(), strict=True))
    G0 = [(E, [1, 1, 2, 1, 1])]
    out = {}
    for n in (1, 2, 4):
        out[f"F{n}"] = graph(Fpower(data, n))
        out[f"base_F{n}"] = graph(Fpower(G0, n))
    out["deck"] = graph([(E // h, 32 // h) for h in H])
    out["deck_and_F"] = graph([(e, sum(ds)) for e, ds in data])
    assert [out[f"F{n}"]["order"] for n in (1, 2, 4)] == [3 << i for i in (54, 94, 164)]
    assert (
        out["deck"]["nonunit"] == out["deck_and_F"]["nonunit"] == {2: 2, 4: 1, 192: 1}
    )
    return out


def descent():
    # Residues of invariant cycles on the cover modulo pullback from the base.
    out = {}
    for fixed in (False, True):
        A = []
        for z in product(*(range(h) for h in H)):
            if (fixed and z[2] != z[3]) or sum(
                4 * x // h for x, h in zip(z, H, strict=True)
            ) % 4:
                continue
            lift = list(z)
            lift[4] = -sum(x * (4 // h) for x, h in zip(z, H, strict=True)) // 4
            assert sum(x * (32 // h) for x, h in zip(lift, H, strict=True)) == 0
            A.append(z)

        def order(x):
            return max(h // gcd(h, u) for u, h in zip(x, H, strict=True))

        out[("F" if fixed else "geometric")] = {
            "size": len(A),
            "orders": dict(sorted(Counter(order(x) for x in A).items())),
        }
    assert [i["size"] for i in out.values()] == [16, 8]
    return out


def run():
    return {
        "curve": geometry(),
        "F_orbits": dict(zip(PLACES, orbits(), strict=True)),
        "discriminants": fixed_groups(),
        "kernel": descent(),
    }


def old_panel(root):
    s = (root / "theory319-fold.md").read_text()
    assert "delta_i=yi-y0" in s and "W=sum wi" in s
    return 319
