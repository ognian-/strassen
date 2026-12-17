"""Finite probes for the Pascal simplex comparison. Run as python -m composition.pascal."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from itertools import product

from .geometry import indices, multiply, span
from .lift import support
from .obstruction import _eliminate, digit, replay, representatives
from .panels import bits
from .recovery import sources
from .search import minimum_recipes


def linear_product(rows):
    """Expand a nonempty product of integer linear forms by weighted Pascal steps."""
    rows = tuple(tuple(row) for row in rows)
    if not rows or not rows[0] or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("expected linear forms with a common, positive width")
    layer = {(0,) * len(rows[0]): 1}
    for row in rows:
        updated = Counter()
        for alpha, coefficient in layer.items():
            for i, weight in enumerate(row):
                beta = alpha[:i] + (alpha[i] + 1,) + alpha[i+1:]
                updated[beta] += weight * coefficient
        layer = dict(updated)
    return layer


def order_marks(arcs):
    """One ordered reading per chord in the graph of reciprocal pairs."""
    arcs = set(arcs)
    parent = {}

    def root(i):
        while parent.setdefault(i, i) != i:
            i = parent[i]
        return i

    marks = []
    for i, j in sorted(arcs):
        if i < j and (j, i) in arcs:
            a, b = root(i), root(j)
            if a == b:
                marks.append((i, j))
            else:
                parent[b] = a
    return tuple(marks)


def observe(entries):
    """A sparse matrix gives the coefficients of T(x,x) and T(x,1)."""
    square, rows = Counter(), Counter()
    for (i, j), v in entries.items():
        square[min(i, j), max(i, j)] += v
        rows[i] += v
    return dict(square), dict(rows)


def restore(arcs, square, rows, marked):
    """Recover every allowed entry by leaf elimination, rejecting inconsistent readings."""
    arcs = set(arcs)
    if set(marked) != set(order_marks(arcs)):
        raise ValueError("expected exactly the chord readings")
    entries, pending = {}, {}
    residual = Counter(rows)
    for i, j in sorted(arcs):
        if i == j or (j, i) not in arcs:
            v = square.get((min(i, j), max(i, j)), 0)
            entries[i, j] = v
            residual[i] -= v
        elif i < j:
            if (i, j) in marked:
                v = marked[i, j]
                entries[i, j] = v
                entries[j, i] = square.get((i, j), 0) - v
                residual[i] -= v
                residual[j] -= entries[j, i]
            else:
                pending.setdefault(i, set()).add(j)
                pending.setdefault(j, set()).add(i)
    leaves = [i for i in pending if len(pending[i]) == 1]
    while leaves:
        i = leaves.pop()
        if not pending[i]:
            continue
        j = pending[i].pop()
        pending[j].remove(i)
        entries[i, j] = residual[i]
        entries[j, i] = square.get((min(i, j), max(i, j)), 0) - residual[i]
        residual[j] -= entries[j, i]
        if len(pending[j]) == 1:
            leaves.append(j)
    folded, margins = observe(entries)
    if (set(entries) != arcs or Counter(folded) != Counter(square)
            or Counter(margins) != Counter(rows)):
        raise ValueError("inconsistent coefficient or margin")
    return entries


def _readings(vector, width):
    """Sparse square and row coefficients, retaining the output address."""
    square, rows = Counter(), Counter()
    for cell, value in vector.items():
        ij, output = divmod(cell, width)
        i, j = divmod(ij, width)
        square[output, min(i, j), max(i, j)] += value
        rows[output, i] += value
    return square, rows


def _fold_binary(column, width):
    square, _ = _readings(column, width)
    return {key: 1 for key, value in square.items() if value % 2}


def _signings(side, recipe):
    """All normalized signs compatible with the square polynomial modulo four."""
    width = side**2
    shape = (width,) * 3
    target = bits(shape, multiply(side))
    base = representatives(shape, recipe)
    first = digit(shape, base, target, fixed=True)
    # First occupied entries in A and B are positive, using the two sign gauges.
    free = [j for j, (term, leg, i) in enumerate(first.slots)
            if leg == 2 or i != next(indices(recipe[term][leg]))]
    columns = [_fold_binary(first.columns[j], width) for j in free]
    kernel, _, origin, _ = _eliminate(columns, _fold_binary(first.rhs, width), 2)
    if origin is None:
        return

    def mask(sparse):
        return sum(1 << free[j] for j in sparse)

    start = mask(origin)
    for delta in span(map(mask, kernel)):
        terms = first.change(base, dict.fromkeys(indices(start ^ delta), -1))
        error = {j: a - b for j, (a, b) in enumerate(zip(replay(shape, terms), target)) if a != b}
        yield terms, error


@dataclass(frozen=True)
class Probe:
    pairs: int
    cycles: int
    mod4: tuple[int, int, int]
    exact: tuple[int, int, int]


def probe(side, recipe):
    """Count signings passing square, square plus rows, and ordered equality."""
    width = side**2
    allowed = [set() for _ in range(width)]
    for a, b, c in recipe:
        for i, j, o in product(indices(a), indices(b), indices(c)):
            allowed[o].add((i, j))
    pairs = sum(i < j and (j, i) in arcs for arcs in allowed for i, j in arcs)
    cycles = sum(len(order_marks(arcs)) for arcs in allowed)
    mod4, exact = [0]*3, [0]*3
    for _, error in _signings(side, recipe):
        square, rows = _readings(error, width)
        checks = [square.values(), rows.values(), error.values()]
        for idx, values in enumerate(checks):
            if any(v % 4 for v in values):
                break
            mod4[idx] += 1
        for idx, values in enumerate(checks):
            if any(values):
                break
            exact[idx] += 1
    return Probe(pairs, cycles, tuple(mod4), tuple(exact))


def two_by_two():
    return Counter(probe(2, r) for r in minimum_recipes((4,)*3, multiply(2), 7))


if __name__ == "__main__":
    from argparse import ArgumentParser

    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--cache", help="optional verified Campaign I corpus")
    args = parser.parse_args()
    for result, count in two_by_two().items():
        print(count, result)
    for name, scheme in sources(args.cache):
        print(name, probe(3, [support(t.factors) for t in scheme.terms]))
