"""A square-lattice CM sector. No sibling checkout needed for the main checks."""

import runpy
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import prod
from pathlib import Path

SOURCE = "64116d2df816e20017568fe229f51989e6d84680990aa6119c535b3919dc9f49"


def basis(p):
    """One H^1 in each of 2p factors. A set bit selects b.

    beta has signs (-,+) on each pair, as in Theory 347 for p=2.
    """
    re, im = {}, {}
    for u in range(1 << (2 * p)):
        k = u.bit_count()
        sign = (-1) ** (k // 2 + sum((u >> (2 * j)) & 1 for j in range(p)))
        (im if k % 2 else re)[u] = sign
    assert (re[0], im[1]) == (1, -1)
    return re, im


def probe(p, use_diagonal):
    """Cross components R and T of the i-graph and diagonal, with axes removed."""
    parts = [{1: 1, 2: -1} if j in use_diagonal else {0: 1, 3: 1} for j in range(p)]
    return {
        sum(x << (2 * j) for j, x in enumerate(seq)): prod(
            f[x] for f, x in zip(parts, seq)
        )
        for seq in product(*parts)
    }


def pairing(p, u, v):
    mask = (1 << (2 * p)) - 1
    # Shuffle to factor order, then put a before b in each pair.
    return sum(
        (-1) ** (p + x.bit_count()) * c * v.get(mask ^ x, 0) for x, c in u.items()
    )


def integral_sectors(p):
    re, im = basis(p)
    # Independent expansion of the actual product of R-iT divisors.
    direct = [{}, {}]
    for s in range(1 << p):
        D = {j for j in range(p) if (s >> j) & 1}
        for u, w in probe(p, D).items():
            direct[len(D) % 2][u] = (-1) ** ((len(D) + 1) // 2) * w
    assert direct == [re, im]
    scale = (-2) ** p
    pay = [probe(p, set()), {u: -x for u, x in probe(p, {0}).items()}]
    exposed = [[pairing(p, a, b) for b in (re, im)] for a in pay]
    assert exposed == [[scale, 0], [0, scale]]
    gram = [[pairing(p, a, b) for b in (re, im)] for a in (re, im)]
    assert gram == [[scale**2 // 2 * (-1) ** p, 0], [0, scale**2 // 2 * (-1) ** p]]
    # Test every direct product of R or T on the ordered pairs.
    for s in range(1 << p):
        z = probe(p, {j for j in range(p) if (s >> j) & 1})
        values = [pairing(p, z, b) for b in (re, im)]
        assert sorted(map(abs, values)) == [0, 2**p]
    return {"p": p, "direct": exposed, "gram": gram, "unit_minor": [0, 1]}


def square():
    """Complementary slots on (P^1)^3. Compare two retractions on Betti classes."""
    a, b = basis(2)
    slots = (3, 5, 6)
    dual = [7 ^ x for x in slots]
    incidence = [[int((s & d) == 0 and (s | d) == 7) for d in dual] for s in slots]
    assert incidence == [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    # The third slot is unused. It must stay zero under composition.
    gamma = (a, b, {})
    tests = ([1, 0], [0, 1], [-3, 5], [Fraction(1, 2), Fraction(-2, 3)])
    dual_cycles = (probe(2, set()), {u: -x for u, x in probe(2, {0}).items()})
    for x, y in tests:
        v = {u: x * a.get(u, 0) + y * b.get(u, 0) for u in range(16)}
        read = (v[0], -v[1], 0)
        by_cycle = tuple(pairing(2, z, v) for z in dual_cycles) + (0,)
        assert read == (x, y, 0) and by_cycle == (4 * x, 4 * y, 0)
        for word, m in ((read, 1), (by_cycle, 4)):
            out = [sum(z * r for z, r in zip(word, col)) for col in zip(*incidence)]
            assert all(
                sum(val * g.get(u, 0) for val, g in zip(out, gamma)) == m * v[u]
                for u in v
            )
    surface = probe(2, {0, 1})
    assert [pairing(2, surface, v) for v in (a, b)] == [-4, 0]
    return {
        "slots": slots,
        "dual": dual,
        "retraction_multiple": 4,
        "surface": [-4, 0],
        "direct_multiple": 1,
        "mixtures": len(tests),
    }


def sibling(root):
    """Optional independent comparison with the exact source, never a fallback."""
    path = Path(root) / "apoly/theory347_hodge.py"
    if sha256(path.read_bytes()).hexdigest() != SOURCE:
        raise ValueError("the Theory 347 operand changed, review before replay")
    h = runpy.run_path(str(path))
    data = h["native_data"]()
    assert h["EPSILON"] == (1, -1, 1, -1)
    assert h["SIGNS"] == (1, -1, -1, 1) and h["LABELS"] == (1, 1, -1, -1)
    assert data["functional"] == data["surface_period"] == h["QI"](-4)
    for name, z in zip(("real", "imaginary"), basis(2)):
        form = {
            tuple(2 * j + ((s >> j) & 1) for j in range(4)): h["QI"](c)
            for s, c in z.items()
        }
        assert data["direct_" + name] == form
        assert data["pushed_" + name] == h["scale"](form, -4)
    assert all(data["checks"].values())
    return {
        "sha256": SOURCE,
        "original_checks": len(data["checks"]),
        "coefficients_per_class": 8,
        "period": -4,
        "push": -4,
        "direct": 1,
    }


def run():
    return {"square": square(), "products": [integral_sectors(p) for p in range(1, 7)]}
