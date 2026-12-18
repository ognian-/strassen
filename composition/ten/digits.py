"""Based square complexes on integer routes and the signed carry homomorphism."""

import json
import os
from collections import Counter, defaultdict
from itertools import combinations, product

from ..campaign7 import ARCHIVE as SEVEN
from ..campaign9 import ARCHIVE as NINE
from ..geometry import basis
from ..nine.geometry import BASES, CENTRE, carries, change
from ..route_words import _paths, commutator, inverse, magnus, reduce_word


def extract(records):
    # All four integers are part of the address. Reversing the axes
    # exchanges the two routes, without creating an additional cell.
    result = defaultdict(lambda: defaultdict(lambda: defaultdict(set)))
    for r in records:
        n = r["centre"]
        double = int(r["prime_bits"], 16)
        j = 0
        for a, b in combinations(r["axes"], 2):
            for (_, x, p), (_, y, q) in product(a, b):
                if p and q and double >> j & 1:
                    result[n][n + x + y][tuple(sorted((n + x, n + y)))].add(r["base"])
                j += 1
        if j != r["squares"]:
            raise ArithmeticError("face count")
    return result


def route(n, x, z):
    def vec(u):
        if abs(u) >= 1 << 32:
            raise ArithmeticError("long mask")
        return [(1 if u > 0 else -1) * (abs(u) >> j & 1) for j in range(32)]

    return tuple(
        i + j for b in BASES for i, j in zip(vec(carries(n, x - n, b)), vec(carries(x, z - x, b)))
    )


def partition(faces, k, weight=None):
    labels = {x: x for e in faces for x in e}
    count = 0
    for (x, y), support in faces.items():
        if (len(support) if weight is None else weight) < k:
            continue
        count += 1
        a, b = labels[x], labels[y]
        for j in labels:
            if labels[j] == max(a, b):
                labels[j] = min(a, b)
    return sorted(set(labels.values())), count


def nielsen(vectors):
    # Integer Euclidean elimination via permutations and g_i -> g_i g_j^q.
    # These are invertible free basis changes, so dependent columns yield
    # primitive free letters with zero total, including over the integers.
    pool = [(v, (i + 1,)) for i, v in enumerate(vectors)]
    piv = []
    for j in range(len(vectors[0])):
        while True:
            active = [(abs(v[j]), i) for i, (v, w) in enumerate(pool) if v[j]]
            if not active:
                break
            _, p = min(active)
            a, w = pool[p]
            if len(active) == 1:
                piv.append(pool.pop(p))
                break
            for _, i in active:
                if i == p:
                    continue
                v, r = pool[i]
                q = v[j] // a[j]
                new = tuple(x - q * y for x, y in zip(v, a))
                pool[i] = (new, reduce_word(r + (inverse(w) if q > 0 else w) * abs(q)))
    if any(any(v) for v, w in pool):
        raise ArithmeticError("kernel")
    return [w for v, w in piv], [w for v, w in pool]


def smith(vectors):
    """Nonzero integral invariant factors by unimodular row and column steps."""
    m = [list(row) for row in vectors]
    diagonal = []
    while m:
        entries = [(abs(x), i, j) for i, row in enumerate(m) for j, x in enumerate(row) if x]
        if not entries:
            break
        _, i, j = min(entries)
        m[0], m[i] = m[i], m[0]
        for row in m:
            row[0], row[j] = row[j], row[0]
        a = m[0]
        if a[0] < 0:
            a[:] = [-x for x in a]
        for row in m[1:]:
            q = row[0] // a[0]
            if q:
                row[:] = [x - q * y for x, y in zip(row, a)]
        if any(row[0] for row in m[1:]):
            continue
        # A column operation using the isolated column now changes only a.
        a[1:] = [x % a[0] for x in a[1:]]
        if any(a[1:]):
            continue
        bad = next((v for v in m[1:] if any(x % a[0] for x in v)), None)
        if bad:
            a[:] = [x + y for x, y in zip(a, bad)]
            for j in range(1, len(a)):
                a[j] %= a[0]
            continue
        diagonal.append(a[0])
        m = [v[1:] for v in m[1:]]
    return diagonal


def analyse(n, ends):
    singles = {x for faces in ends.values() for e in faces for x in e}
    if singles.intersection(ends) or n in ends or n in singles:
        raise ArithmeticError("bipartition")
    cycles = []
    vectors = []
    levels = {k: Counter() for k in range(1, 7)}
    weights = Counter()
    for z, faces in sorted(ends.items()):
        distance = sum(change(n, z, b) == 2 for b in BASES)
        routes = {x: route(n, x, z) for e in faces for x in e}
        for (x, y), support in faces.items():
            weights[len(support)] += 1
            if routes[x] != routes[y] or len(support) > distance:
                raise ArithmeticError("boundary")
        for k, r in levels.items():
            choices, attached = partition(faces, k)
            control, extra = partition(faces, k, distance)
            r.update(
                faces=attached,
                rank=len(choices) - 1,
                control_faces=extra,
                control_rank=len(control) - 1,
            )
        v, *rest = partition(faces, 1)[0]
        for x in rest:
            cycles.append((n, x, z, v, n))
            vectors.append(tuple(i - j for i, j in zip(routes[x], routes[v])))
    if len(cycles) != levels[1]["rank"]:
        raise ArithmeticError("chords")
    piv, kernel = nielsen(vectors)
    parity = len(basis(sum((k % 2) << i for i, k in enumerate(t)) for t in vectors))
    diagonal = smith(vectors)
    if len(diagonal) != len(piv) or sum(x % 2 for x in diagonal) != parity:
        raise ArithmeticError("invariant factors")
    for w in kernel:
        if not w or any(
            sum((1 if j > 0 else -1) * vectors[abs(j) - 1][i] for j in w)
            for i in range(len(vectors[0]))
        ):
            raise ArithmeticError("signed totals")
    return dict(
        centre=n,
        singles=len(singles),
        diagonals=len(ends),
        support=weights,
        levels=levels,
        loops=cycles,
        rank=len(piv),
        smith=diagonal,
        mod_two=parity,
        pivots=piv,
        kernel=kernel,
    )


def glue(d, relations, paths):
    # Attach the first fourteen zero-carry basis letters to VII's marked
    # rotations via the actual generator numbering. Keep other letters free.
    if len(d["kernel"]) < 16:
        raise ArithmeticError("insufficient free letters")
    marks = []
    for v, r, w in zip(paths, relations["marked"], d["kernel"][:14], strict=True):
        if any(v[k] != r[k] for k in ("generator", "transport")):
            raise ArithmeticError("labels")
        marks.append(
            dict(generator=r["generator"], transport=r["transport"], digit=w, rotation=r["word"])
        )
    g = len(d["loops"]) - 14
    ranks = {}
    for k, row in relations["tiles"].items():
        ranks[k] = dict(combined=g + row["rank"], marked=row["surviving"])
    if ranks["8"]["marked"] or ranks["8"]["combined"] != g:
        raise ArithmeticError("full attachment")
    a, b = d["kernel"][14:16]
    w = reduce_word(commutator(a, b))
    terms = [(s, v) for s, v in magnus((1, 2, -1, -2), 2).items() if len(s) == 2]
    return dict(
        centre=d["centre"],
        marks=marks,
        levels=ranks,
        carry_kernel_at_eight=len(d["kernel"]) - 14,
        width_seven=relations["tiles"]["7"]["commutator"],
        unglued=(a, b),
        word=w,
        projected_terms=terms,
    )


def run(times, inputs):
    panel = json.loads((NINE / "geometry.json").read_text())
    rows = [analyse(n, f) for n, f in sorted(extract(panel["full"]).items())]
    relations = json.loads((SEVEN / "geometry.json").read_text())["rotations"]["relations"]
    paths = _paths(os.getenv("COMPOSITION_WORK2"))
    return dict(
        complexes=rows, work2=glue(next(d for d in rows if d["centre"] == CENTRE), relations, paths)
    )
