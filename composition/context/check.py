"""Small exact checks for The Geometry of Context. No campaign runner is used."""
import ast
import sys
from fractions import Fraction
from itertools import combinations, pairwise
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]).expanduser()
sys.path.insert(0, str(ROOT.resolve()))
from composition.lvi_pilot import transport as o


def row_basis(rows):
    basis = {}
    for raw in rows:
        v = list(map(Fraction, raw))
        for i, b in basis.items():
            f = v[i]
            v = [a - f * c for a, c in zip(v, b, strict=True)]
        if any(v):
            i = next(i for i, x in enumerate(v) if x)
            basis[i] = [x / v[i] for x in v]
    return len(basis)


def plus(*rows):
    return tuple(map(sum, zip(*rows, strict=True)))


def minus(row):
    return tuple(-x for x in row)


def span_minima(slots, targets):
    for k in range(1, 8):
        choices = []
        for pick in combinations(slots, k):
            mat = [slots[i] for i in pick]
            if row_basis(mat) == row_basis(mat + targets):
                choices.append(pick)
        if choices:
            return k, choices
    raise AssertionError("target unreachable")


def read_products():
    tree = ast.parse((ROOT / "hub_composition.py").read_text())
    raw, = [ast.literal_eval(node.value) for node in tree.body
            if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
            and node.targets[0].id == "STRASSEN"]

    def restrict(f):
        return (f.get((1, 1), 0) + f.get((2, 2), 0),
                f.get((2, 1), 0) - f.get((1, 2), 0))

    return {i: tuple(a * b for a in restrict(f) for b in restrict(g))
            for i, (f, g, _) in enumerate(raw, 1)}


M = read_products()
p, q = (1, 0, 0, -1), (0, 1, 1, 0)
r, s = (1, 0, 0, 1), (0, -1, 1, 0)
early = span_minima(M, [p, q])
reverse = span_minima(M, [r, s])
late = span_minima(M, [p, q, r, s])
assert early == (3, [(1, 6, 7)])
assert reverse[0] == late[0] == 4
assert plus(M[1], M[6], M[7]) == plus(p, p)
assert plus(M[6], minus(M[7])) == plus(q, q)
assert plus(M[2], M[4]) == q
assert plus(M[2], M[5], M[7], q) == p
assert plus(minus(M[7]), minus(q)) == r
assert plus(minus(M[5]), minus(M[4])) == s
assert row_basis([p, q, r, s]) == 4
print("Seven restricted scalar products in order ac, ad, bc, bd", M)
print("All 35 triples checked. Only one works for +", early)
print("Minimum for - and for both, over the rationals", reverse[0], late[0])
print("Integer readout for both from 2,4,5,7 verified.")


def holonomy(word):
    h = o.I
    for p0, p1 in pairwise(o.path(word)):
        h = o.compose(o.edge(p0, p1), h)
    return h


def product_columns(t, u):
    def j(x):
        return o.mul(u, x)

    def g(x):
        return o.act(t, x)

    assert all(j(j(x)) == o.scale(-o.norm(u), x) for x in o.E)
    ops = [g, lambda x: g(j(x)), lambda x: j(g(x)), lambda x: j(g(j(x)))]
    return [tuple(a for x in o.E for a in f(x)) for f in ops]


U, V = [holonomy(word) for word in o.WORDS]
assert U == o.I and V == (1, -2, -3, -4, -5, 6, 7)
assert o.automorphism(V)
for name, t in (("U", U), ("V", V), ("V twice", o.compose(V, V))):
    for axis, u in (("e4", o.E[4]), ("e4+e6", plus(o.E[4], o.E[6]))):
        cols = product_columns(t, u)
        relation = "+" if cols[1] == cols[2] else "-" if cols[1] == minus(cols[2]) else "mixed"
        expected = "+" if name != "V" else "-" if axis == "e4" else "mixed"
        assert relation == expected
        dim = row_basis(cols)
        assert dim == (4 if relation == "mixed" else 2)
        print(name, axis, relation, "output span dimension", dim)
print("Checks passed. The lower bound of 3 in dimension 2 is proved in the note.")

# Compare automorphisms to elementary orthogonal controls.
mixed = plus(o.E[4], o.E[6])
for j in range(7):
    reflection = tuple(-n if n == j + 1 else n for n in o.I)
    assert row_basis(product_columns(reflection, mixed)) == 4
    assert row_basis(product_columns(reflection, o.E[4])) == 4
    assert all(o.act(reflection, o.E[n]) == o.E[n] for n in range(8) if n != j + 1)
print("All seven coordinate reflections leave the other basis probes unchanged and cost four.")
