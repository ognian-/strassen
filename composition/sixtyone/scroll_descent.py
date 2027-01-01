"""Action on normalized classes and integral descent back to absolute fields."""

import argparse
import json
from collections import Counter
from functools import cache
from itertools import product
from math import gcd, isqrt
from pathlib import Path

from sympy import Matrix

from .scroll_basis import G, T, U
from .scroll_chart import A
from .scroll_field import ETA, ONE, K, X, galois
from .scroll_normal import B6, TR, trace
from .scroll_surface import HERE, setup

UNITS = [i for i in range(33) if gcd(i, 33) == 1]
SQ = [1, 3, 4, 5, 9]
r = {1: 6 + TR, 2: 6 - TR}
alpha = (2 * ETA - 1) / r[2]
six = {ETA**k: k for k in range(6)}


def chi(s):
    return int((s % 3 == 1) == (s % 11 in SQ))


@cache
def mu(s, k):
    return ETA**k if chi(s) else ETA**k * (-1 / alpha)


def mult(u):
    return 11 * r[1] * u * galois(u, 32)


def lifts():
    # An automorphism sends b to ratio*b. Verify its action directly
    # on every raw residue coefficient divided by the b-free constant.
    z = {}
    for s in UNITS:
        assert galois(TR, s) == (TR if chi(s) else -TR)
        base = ONE if chi(s) else alpha
        assert base**6 * B6 == galois(B6, s)
        z[s] = []
        for k in range(6):
            ratio = base * ETA**k
            M = mu(s, k)
            for t in UNITS:
                v = ratio if t % 3 == 1 else 1 / ratio
                if t % 11 in SQ:
                    v *= galois(r[t % 3], s) / r[t % 3]
                assert galois(M, t) == v
            if s * s % 33 == 1:
                z[s].append(six[galois(ratio, s) * ratio])
    assert z[10] == [3, 5, 1, 3, 5, 1]
    assert ETA == -(X**22)
    # tau^11 fixes the first five projective coordinates and twists w by xi^(-11)
    B = json.loads((HERE / "scroll_chart.json").read_text())["power"]
    assert [B[i][0] * 7 * 11 % 33 for i in range(6)] == [11] * 5 + [0]
    return {i: x for i, x in z.items() if x}


def st(u):
    return [
        (s, k)
        for s in UNITS
        for t in (galois(u, s),)
        for k in range(6)
        if mu(s, k) * t == u
    ]


def orbits(u):
    out = []
    for s in (23, 32):
        counter = mu(s, 0) * galois(u, s)
        hits = []
        for j in range(33):
            v = counter * X ** ((j * (s - 1)) % 33)
            if any(v * e == u for e in six):
                hits.append(j)
        out.append(hits)
    assert not all(out)
    return out


def census():
    psi = ONE
    for a in A[:5]:
        psi *= 1 - X ** (33 - a)
    rows = []
    counts = Counter()
    census = json.loads((HERE / "orbit_lattice.json").read_text())["census"]
    for i, (array, n, defect) in enumerate(census["orbit_representatives"]):
        u = sum(t * X ** ((-19 * j) % 33) for j, t in enumerate(array)) / (33 * psi)
        assert trace(mult(u)) == 4 and n == 330
        a, b = orbits(u)
        rows.append([i, defect, a, b])
        for order, size in ((23, len(a)), (32, len(b)), (1, 33 - len(a) - len(b))):
            if size:
                counts[(defect[0] if defect else 1, order)] += 10 * size
    assert sum(counts.values()) == 12540
    return rows, [[*k, n] for k, n in sorted(counts.items())]


def partial():
    # Order-five invariants, using the dual lattice of Q(sqrt(-3),sqrt(-11)).
    B = (1 + G) / 2
    basis = [v / TR for v in (ONE, ETA, B, ETA * B)]
    delta = K(*json.loads((HERE / "scroll_lattice.json").read_text())["delta"])
    assert all((delta * x).d == 1 for x in basis)
    g = Matrix([[trace(11 * r[1] * u * galois(v, 32)) for v in basis] for u in basis])
    bounds = [isqrt(int(80 * i)) for i in g.inv().diagonal()]
    gram = [list(map(int, t)) for t in g.tolist()]
    trials = []
    for coeff in product(*(range(-d, d + 1) for d in bounds)):
        norm = sum(
            a * b * gram[i][j] for i, a in enumerate(coeff) for j, b in enumerate(coeff)
        )
        if not 0 < norm <= 80:
            continue
        u = sum(x * y for x, y in zip(coeff, basis, strict=True))
        assert trace(mult(u)) == norm
        H = st(u)
        assert len(H) in (5, 10)
        trials.append((norm, 120 // len(H), coeff, H))
    return {
        "gram": gram,
        "bounds": bounds,
        "classes": sorted(trials),
    }


def geometry(stock):
    out = []
    families = []
    for i, f in enumerate(stock):
        u = K(*f["u"])
        a = setup(1 - 2 * i)
        k0 = 3 - 3 * i
        assert st(u) == [(1, 0), (23, k0)]
        ratio = alpha * ETA**k0
        W = K(*f["mark"])
        Q = a["C2"] * a["theta3"]
        c = W**3 / Q
        t = Q / (W**2)
        assert galois(t, 23) == t * ratio**2
        assert galois(c, 23) * ratio**3 * c * B6 == a["CD"]
        lam = -(T**-3)
        diagonal = [T ** (3 * t * t) for t in U]
        power = json.loads((HERE / "scroll_chart.json").read_text())["power"]
        assert diagonal == [X ** ((power[j][0] * 7 * 21) % 33) for j in range(5)]
        assert (
            galois(a["c"], 10) == lam**3 * a["c"]
            and galois(a["r"], 10) == lam**3 * a["s"]
        )
        target = setup(-1 + 2 * i)
        assert galois(a["theta3"], 10) == lam**3 * target["theta3"]
        assert galois(a["C2"], 10) == target["CD"] ** 2 / target["C2"]
        assert galois(a["CD"], 10) == target["CD"]
        for m, row in enumerate(a["M"]):
            assert [galois(v, 10) for v in row] == [
                lam * diagonal[m] * row[j] for j in (0, 2, 1, 4, 3)
            ]
            assert [galois(v, 23) for v in row] == [row[j] for j in (0, 2, 1, 4, 3)]
        assert galois(a["c"], 23) == a["c"] and galois(a["r"], 23) == a["s"]
        pos = {u * X**j for j in range(33)}
        families.append((pos, pos | {-x for x in pos}))
    assert len(families[0][1] | families[1][1]) == 132
    for family, sign in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 0), (2, 1)):
        indices = [family] if family < 2 else [0, 1]
        subset = set().union(*(families[i][sign] for i in indices))
        # One vector per shift orbit suffices by semilinearity.
        roots = [K(*stock[i]["u"]) for i in indices]
        keep = [
            (s, k)
            for s in UNITS
            for k in range(6)
            if all(mu(s, k) * galois(t, s) in subset for t in roots)
        ]
        out.append([family, sign, 120 // len(keep), keep])
    return out


def run():
    z = lifts()
    assert TR**2 == 33 and B6 * TR == 7290 - 1269 * TR
    assert st(ONE) == [(t, 0) for t in UNITS if chi(t)]
    assert sum(galois(X + X**10, s) for s in UNITS if chi(s)) == 1
    deck = ETA
    assert deck**2 - deck + 1 == 0 and deck**3 == -1
    # i=1,2,3 tests for the three proper subfields of the relative cover.
    assert (deck - 1) * (-deck) == 1
    assert (deck**2 - 1) * (deck**4 - 1) == 3
    stock = json.loads((HERE / "scroll_normal.json").read_text())["families"]
    marked = []
    for f in stock:
        v = K(*f["u"])
        assert mult(v) == K(*f["gram_scalar"])
        marked.append(orbits(v))
    rows, counts = census()
    return {
        "squares": z,
        "marked": marked,
        "census": rows,
        "totals": counts,
        "partial": partial(),
        "menus": geometry(stock),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", required=True, type=Path)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
