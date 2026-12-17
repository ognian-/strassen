"""Marked reciprocal graphs with ordered input and output labels."""
from itertools import product

from exact_linalg import Z, determinant

from .geometry import basis, indices
from .pascal import order_marks, restore


def graphs(shape, recipe, target, identification=None):
    """Use the union before cancellation. Map the second input into first-leg labels."""
    n, m, d = shape
    if n != m:
        raise ValueError("the square needs matching alphabets")
    if identification is None:
        identification = tuple(range(n))
    if sorted(identification) != list(range(n)):
        raise ValueError("expected an input identification")
    arcs = [set() for _ in range(d)]
    for a, b, c in recipe:
        for i, j, o in product(indices(a), indices(b), indices(c)):
            arcs[o].add((i, identification[j]))
    for k, x in enumerate(target):
        if x:
            ij, o = divmod(k, d)
            arcs[o].add((ij//n, identification[ij % n]))
    return arcs


def generators(arcs):
    """Integral cycles in the coordinates of the chosen chords."""
    chords = order_marks(arcs)
    return tuple(restore(arcs, {}, {}, {e: int(e == mark) for e in chords})
                 for mark in chords)


def inclusion(arcs, union):
    """Columns of the map on H1. Check both orientations on every edge."""
    if not arcs <= union:
        raise ValueError("unsupported inclusion")
    chords = order_marks(union)
    columns = []
    for cycle in generators(arcs):
        marked = {e: cycle.get(e, 0) for e in chords}
        check = restore(union, {}, {}, marked)
        if any(x != cycle.get(e, 0) for e, x in check.items()):
            raise ArithmeticError("cycle map failed")
        columns.append(tuple(marked.values()))
    return dict(chords=order_marks(arcs), columns=columns)


def transport(before, after):
    """A span through the common union, without identifying unrelated cycles."""
    if len(before) != len(after):
        raise ValueError("changed output interface")
    maps = []
    for o, (a, b) in enumerate(zip(before, after)):
        union = a | b
        if order_marks(union):
            maps.append(dict(output=o, union=order_marks(union),
                             before=inclusion(a, union), after=inclusion(b, union)))
    return maps


def _unit_minor(columns):
    if not columns:
        return True
    # Greedy row pivots over F2, then require an actual unit over Z.
    packed, rows = [], []
    for row in zip(*columns):
        x = sum((v % 2) << j for j, v in enumerate(row))
        if len(basis(packed+[x])) > len(rows):
            packed.append(x)
            rows.append(row)
    return len(rows) == len(columns) and abs(determinant(rows, Z)) == 1


def direction(arcs, n):
    """Least-weight extra binary vector with certified integral recovery."""
    cycles = [generators(a) for a in arcs if order_marks(a)]
    if not cycles:
        return 0
    for z in sorted(range(1, 1 << n), key=int.bit_count):
        def read(c):
            return [sum(c.get((i, j), 0) for j in indices(z)) for i in range(n)]
        if all(_unit_minor([read(c) for c in group]) for group in cycles):
            return z
    return None
