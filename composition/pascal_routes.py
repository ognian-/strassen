"""A marked comparison of the Work 2506 route graph and the 2 by 2 Pascal panel.

Run python -m composition.pascal_routes. The optional --evidence argument
points to the pinned poly_complex evidence directory, opened read-only.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from math import prod
from pathlib import Path

from .geometry import indices, multiply
from .pascal import order_marks
from .search import minimum_recipes

# Compact reconstruction of evidence/Work2-native-prism-incidence-v1.json.
# Index i = 1,...,14 labels the private path i -> i+14 -> 29.
TRANSPORT = (561, 519, 100, 98, 101, 107, 99, 49, 563, 562, 50, 568, 564, 47)
STRATUM = (2, 2, 1, 1, 1, 2, 1, 2, 0, 0, 0, 0, 0, 0)
CHOSEN_CHORDS = (29, 30, 36, 43)  # Theory 358, zero-based face indices
CENTRE = 29
CONTRACT = frozenset([0, *range(29, 41)])


def work2_loops():
    """Each tuple lists a circuit's vertices, without the repeated endpoint."""
    routes = {}
    next_leaf = 30
    for i, label in enumerate(TRANSPORT, 1):
        if i in (1, 2, 8):
            corner = 0
        else:
            corner = next_leaf
            next_leaf += 1
        routes[label] = (corner, i, i+14, CENTRE)
    return routes


def flow(loop):
    """Integral coefficients in increasing edge orientation. Drop collapsed edges."""
    result = Counter()
    for i, j in zip(loop, loop[1:] + loop[:1]):
        if i != j:
            result[min(i, j), max(i, j)] += 1 if i < j else -1
    return {edge: v for edge, v in result.items() if v}


def contract(loop):
    return tuple(CENTRE if v in CONTRACT else v for v in loop)


def pairing(x, y):
    return sum(v*y.get(edge, 0) for edge, v in x.items())


def skew(cycle):
    """Ordered tensor entries for one output of a reciprocal graph."""
    return dict(cycle) | {(j, i): -v for (i, j), v in cycle.items()}


def read_column(cycle, marked):
    """Return Z times the indicator of marked vertices."""
    result = Counter()
    for (i, j), v in skew(cycle).items():
        if j in marked:
            result[i] += v
    return {i: v for i, v in result.items() if v}


def verify_evidence(directory):
    """Compare every endpoint, oriented face, label and stratum to the archive."""
    directory = Path(directory)

    def load(stem, digest):
        data = (directory / f"Work2-native-prism-{stem}-v1.json").read_bytes()
        if sha256(data).hexdigest() != digest:
            raise ValueError(f"unrecognized {stem} evidence")
        return json.loads(data)

    record = load("incidence", "c5a71c2a249ec3852eef9c74e1fdc5ea4b160e1f6f16ce8dc843c29c2d25505e")
    homology = load("homology", "6d77b383ecfa802b683989d0d7f7701a18972f1477d33c16d3ce32b213f733e7")
    graph = record["incidence"]
    cycles = {key: flow(loop) for key, loop in work2_loops().items()}
    edges = sorted(set().union(*cycles.values()))
    packets = {p["transport_index"]: (p["intersection"], dict(p["terms"]))
               for p in graph["packet_columns"]}
    rebuilt = {key: (s, {edges.index(e): v for e, v in cycles[key].items()})
               for key, s in zip(TRANSPORT, STRATUM)}
    if packets != rebuilt or graph["face_endpoints"] != [list(e) for e in edges]:
        raise ArithmeticError("route incidence mismatch")
    chords = [edges.index(e) for e in order_marks(edges + [(j, i) for i, j in edges])]
    if chords != homology["chord_face_indices"] or tuple(chords[:4]) != CHOSEN_CHORDS:
        raise ArithmeticError("chord mismatch")


@dataclass(frozen=True, order=True)
class Triangle:
    recipe: tuple
    output: int
    vertices: tuple[int, int, int]

    @property
    def block(self):
        # A chosen identification of the three strata with labelled outputs.
        return (0, 1, 2, 0)[self.output]

    def rooted(self, marked):
        """Place the vertex of minority colour first. Orient by the remaining labels."""
        side = [v for v in self.vertices if v in marked]
        if len(side) not in (1, 2):
            raise ValueError("the mark is constant on a triangle")
        root = next(v for v in self.vertices if (v in marked) == (len(side) == 1))
        return (root,) + tuple(v for v in self.vertices if v != root)


def gadget_triangles():
    """Keep recipe and output addresses separate even when vertex triples coincide."""
    for recipe in minimum_recipes((4,)*3, multiply(2), 7):
        for o in range(4):
            arcs = {(i, j) for a, b, c in recipe if c & (1 << o)
                    for i, j in product(indices(a), indices(b))}
            if not order_marks(arcs):
                continue
            edges = {(i, j) for i, j in arcs if i < j and (j, i) in arcs}
            vertices = tuple(sorted(set().union(*edges)))
            if len(edges) != 3 or len(vertices) != 3:
                raise ArithmeticError("expected one triangle at a cyclic output")
            yield Triangle(tuple(sorted(recipe)), o, vertices)


def matching():
    """Transport ID order within each stratum, then lexicographic gadget addresses."""
    source = sorted(zip(STRATUM, TRANSPORT))
    target = sorted((t.block, t) for t in gadget_triangles())
    if [s for s, _ in source] != [s for s, _ in target]:
        raise ArithmeticError("different stratum counts")
    return {key: t for (_, key), (_, t) in zip(source, target)}


def rising(a, n):
    return prod(a+i for i in range(n))


def gamma_pairing(cycle, other, k, shape, height=2, *, normalized=False):
    """Inner product of marked derivatives for independent Gamma or Dirichlet inputs."""
    shape = Fraction(shape)
    if shape <= 0 or height < 2 or k < 2:
        raise ValueError("need positive shape and height and width at least two")
    for chain in (cycle, other):
        if any(not (0 <= i < j < k) for i, j in chain) or read_column(chain, range(k)):
            raise ValueError("expected a cycle in the specified graph")
    gram = 2*pairing(cycle, other)
    if normalized:
        return gram / (k*(k*shape + 1))**2
    return gram * shape**2 * rising(k*shape + 2, 2*height - 4)


if __name__ == "__main__":
    from argparse import ArgumentParser

    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path)
    args = parser.parse_args()
    if args.evidence:
        verify_evidence(args.evidence)
        print("Verified Work2 incidence and homology")
    for label, triangle in matching().items():
        print(label, "->", triangle.recipe, triangle.output, triangle.rooted({0, 1}))
