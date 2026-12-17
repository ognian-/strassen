"""Recover a seven-product binary 2x2 recipe from any one of its atoms."""
from itertools import permutations, product

from .geometry import evaluate, multiply
from .search import minimum_recipes

LINES = (1, 2, 3)


def _action(mask, transpose):
    """Images of the three nonzero column vectors. Masks are row major."""
    if type(mask) is not int or mask not in range(1, 16):
        raise ValueError("nonzero binary 2 by 2 matrix required")
    if transpose:
        first, second = mask & 3, mask >> 2
    else:
        first = (mask & 1) | ((mask >> 1) & 2)
        second = ((mask >> 1) & 1) | ((mask >> 2) & 2)
    return first, second, first ^ second


def _mask(images, transpose):
    x, y, z = images
    if x ^ y != z:
        raise ValueError("nonlinear action")
    if transpose:
        return x | (y << 2)
    return (x & 1) | ((y & 1) << 1) | ((x & 2) << 1) | ((y & 2) << 2)


def frame(atom):
    """An oriented triangle of line permutations or None if locally inadmissible."""
    if len(atom) != 3:
        raise ValueError("three factors required")
    maps = tuple(_action(x, i < 2) for i, x in enumerate(atom))
    if all(0 not in v for v in maps):
        a, b, c = maps
        if all(c[b[a[i-1]-1]-1] == i for i in LINES):
            return maps
        return None
    if not all(0 in v for v in maps):
        return None
    orders = []
    for i, v in enumerate(maps):
        incoming, kernel = max(maps[i-1]), v.index(0)+1
        if incoming == kernel:
            return None
        orders.append((incoming, kernel, incoming ^ kernel))
    return tuple(tuple(orders[(i+1) % 3][(row.index(x)+1) % 3] for x in LINES)
                 for i, row in enumerate(orders))


def from_frame(maps):
    """One invertible triple and six rank-one triples, without a recipe catalogue."""
    anchor = tuple(_mask(m, i < 2) for i, m in enumerate(maps))
    if frame(anchor) != maps or any(0 in m for m in maps):
        raise ValueError("invalid frame")
    atoms = [anchor]
    for start in permutations(LINES):
        orders = [start]
        for m in maps:
            x, y, z = orders[-1]
            orders.append((m[z-1], m[x-1], m[y-1]))
        if orders[-1] != start:
            raise ArithmeticError("frame does not close")
        atoms.append(tuple(_mask(tuple(0 if x == orders[i][1] else orders[i+1][0]
                                       for x in LINES), i < 2) for i in range(3)))
    return tuple(sorted(atoms))


def extend(prefix):
    """Return the forced binary minimum for a nonempty prefix, or None."""
    seeds = tuple(prefix)
    if not seeds:
        raise ValueError("the empty prefix has no unique completion")
    key = frame(seeds[0])
    if key is None or len(set(seeds)) != len(seeds) or any(
            frame(g) != key for g in seeds[1:]):
        return None
    return from_frame(key)


def verify():
    families = {}
    shape, target = (4,)*3, multiply(2)
    for atom in product(range(1, 16), repeat=3):
        maps = frame(atom)
        if maps is None:
            continue
        if maps not in families:
            recipe = from_frame(maps)
            if evaluate(shape, recipe) != target or len(set(recipe)) != 7:
                raise ArithmeticError("incorrect inverse")
            families[maps] = recipe
        if atom not in families[maps]:
            raise ArithmeticError("lost seed")
    if set(families.values()) != set(minimum_recipes(shape, target, 7)):
        raise ArithmeticError("frame and independent minimum search disagree")
    return dict(frames=len(families), seeds=sum(map(len, families.values())),
                example=extend([(1, 1, 1)]))
