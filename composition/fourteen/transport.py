"""Small nonflat graphs and an injective quotient without a simultaneous binary frame."""

import json
from functools import lru_cache
from itertools import product

from ..campaign13 import ARCHIVE
from ..thirteen import transport as b


def obstruction():
    t = b.t

    def p(i, j, k):
        return t.atom_mask(t.SHAPE, (1 << i, 1 << j, 1 << k))

    s = p(0, 0, 0)
    a, c, d = [p(1, 1, k) ^ p(2, 2, k) for k in (1, 2, 3)]
    spaces = [[s, a, c], [s, a, d], [s, a, c ^ d], [s, c, d]]
    edges = {(0, 1): [s, a], (1, 2): [s, a], (0, 3): [s, c], (1, 3): [s, d], (2, 3): [s, c ^ d]}
    section = [s] * 4
    pts = [t.atom_mask(t.SHAPE, q) for q in product(range(1, 16), repeat=3)]
    for w in spaces:
        if [x for x in pts if len(t.basis(w + [x])) == 3] != [s]:
            raise ArithmeticError("product")
    # Coordinate inclusion into the ambient space witnesses injectivity.
    for (i, j), h in edges.items():
        if len(t.basis(spaces[i] + spaces[j])) != 4 or any(
            len(t.basis(spaces[k] + h)) != 3 for k in (i, j)
        ):
            raise ArithmeticError("intersection")

    def assignments(field):
        # The last plane fixes coordinates c=(1,0) and d=(0,1).
        return [(u, v) for u, v in product(range(field), repeat=2) if u * v * (u - v) % field]

    if assignments(2) or not assignments(3):
        raise ArithmeticError("finite field")
    deletion = []
    for j, k in enumerate(edges):
        sub = {e: h for e, h in edges.items() if e != k}
        f = b.glue(spaces, sub, s, section, 1414 + j)
        if not f:
            raise ArithmeticError("deletion")
        deletion.append(f)
    return dict(
        spaces=spaces,
        section=s,
        edges=list(edges),
        frames=deletion,
        available={p: assignments(p) for p in (2, 3, 5)},
    )


def run(times, inputs):
    panel = json.loads((ARCHIVE / "transport.json").read_text())
    cases = [(k, c) for k, group in panel["cycles"].items() for c in group if c["nonflat"]]
    if len(cases) != 1:
        raise ArithmeticError("population")
    k, c = cases[0]
    old = json.loads((b.TEN / "transport.json").read_text())[k]
    opts = json.loads((b.ARCHIVE / "transport.json").read_text())[k]["options"]
    vertices = c["vertices"]
    _, spaces, overlap = b.data(old)
    edges = [tuple(vertices[i] for i in e) for e in c["edges"]]

    def graph(mask):
        selected = [e for i, e in enumerate(edges) if mask >> i & 1]
        ids = sorted({v for e in selected for v in e})
        h = {(ids.index(i), ids.index(j)): overlap[i, j] for i, j in selected}
        return ids, h

    tested = {}

    @lru_cache(None)
    def flat(mask):
        if not mask:
            return True
        ids, h = graph(mask)
        w = [spaces[i] for i in ids]
        opts0 = [opts[i] for i in ids]
        failures = 0
        for z in b.sections(opts0, h):
            f = b.glue(w, h, old["reading"], z, 1400 + mask)
            if f is None:
                raise ArithmeticError("undecided")
            if f:
                tested[mask] = dict(vertices=ids, section=z, frames=f)
                return True
            failures += 1
        if not failures:
            raise ArithmeticError("lost local feasibility")
        tested[mask] = dict(vertices=ids, collapses=failures)
        return False

    @lru_cache(None)
    def descend(mask):
        if flat(mask):
            return set()
        cores = set()
        for i in range(len(edges)):
            if mask >> i & 1:
                cores.update(descend(mask ^ (1 << i)))
        if not cores:
            for v in graph(mask)[0]:
                if not flat(
                    sum(1 << j for j, e in enumerate(edges) if mask >> j & 1 and v not in e)
                ):
                    raise ArithmeticError("vertex minimality")
        return cores or {mask}

    mapping = {m: sorted(descend(m)) for m in c["nonflat"]}
    if not all(mapping.values()):
        raise ArithmeticError("regression")
    return dict(
        case=k,
        edges=edges,
        cores=sorted(set(sum(mapping.values(), []))),
        mapping=mapping,
        certificates=tested,
        finite=obstruction(),
    )
