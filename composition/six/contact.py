"""Common rank-one readings over the full solution fibre at higher binary digits."""

from itertools import product
from math import gcd, prod
from random import Random

from ..geometry import basis, evaluate, indices, span, unfold
from ..noncut import SHAPE
from ..obstruction import digit, replay, representatives
from ..panels import bits
from ..search import minimum_recipes
from ..second import _normalize


def fibres(recipes, target, level):
    """Every normalized lift through 2^level, grouped by the binary presentation."""
    groups = [(r, [representatives(SHAPE, r)]) for r in recipes]
    sizes = [[len(rows) for _, rows in groups]]
    for m in range(1, level):
        step = []
        for r, rows in groups:
            lifts = []
            for row in rows:
                system = digit(SHAPE, row, target, precision=m)
                if system.dual is not None:
                    continue
                origin, directions = _normalize(system, r)
                for x in span(directions):
                    lifts.append(system.change(row, dict.fromkeys(indices(x ^ origin), 1)))
            step.append((r, lifts))
        groups = step
        sizes.append([len(rows) for _, rows in groups])
    return groups, sizes


def masks(rows):
    for p in range(1, 16):
        for q in range(1, 16):
            occupied = [
                c for a, b, c in rows if ((a & p).bit_count() % 2 or (b & q).bit_count() % 2)
            ]
            if any((a & p).bit_count() % 2 and (b & q).bit_count() % 2 for a, b, c in rows):
                continue
            for r in range(1, 16):
                if not any((c & r).bit_count() % 2 for c in occupied):
                    yield p, q, r


def forms(mask, m):
    """Projective representatives modulo 2^m. Fix the first odd entry to 1."""
    pivot = next(indices(mask))
    return product(*[(1,) if i == pivot else range(mask >> i & 1, 1 << m, 2) for i in range(4)])


def contraction(target, forms):
    return sum(t * prod(v) for t, v in zip(target, product(*forms), strict=True))


def search(groups, target, m):
    terms = set(t for _, rows in groups for row in rows for t in row)
    binary = set(t for recipe, rows in groups if rows for t in recipe)
    if not terms:
        raise ValueError("empty fibre")
    coords = {v for t in terms for v in t}
    # Each vector in a lift may change by arbitrary multiples of 2^m.
    for pattern in masks(binary):
        choices = [list(forms(x, m)) for x in pattern]
        values = {
            a: {v: gcd(1 << m, sum(x * y for x, y in zip(a, v))) for v in coords}
            for block in choices
            for a in block
        }
        for u, v, w in product(*choices):
            a, b, c = values[u], values[v], values[w]
            if any(a[x] * b[y] * c[z] % (2 << m) for x, y, z in terms):
                continue
            value = contraction(target, (u, v, w))
            if value % (2 << m):
                return dict(forms=(u, v, w), value=value, terms=len(terms))
    return None


def draw(count):
    rng = Random(55)
    for i in range(count):
        seed = tuple(tuple(rng.randrange(1, 16) for _ in SHAPE) for _ in range(5))
        t = evaluate(SHAPE, seed)
        if any(len(basis(r)) != 4 for r in unfold(SHAPE, t)):
            continue
        minima = tuple(minimum_recipes(SHAPE, t, 5))
        if not 2 <= len(minima) <= 12 or len(minima[0]) != 5:
            continue
        if any(
            len(digit(SHAPE, representatives(SHAPE, a), bits(SHAPE, t)).kernel) > 14 for a in minima
        ):
            continue
        yield i, seed, t, minima


def obstruction_panel(count=1024):
    results = []
    used = 0
    for i, _, t, minima in draw(count):
        used += 1
        target = bits(SHAPE, t)
        groups, sizes = fibres(minima, target, 2)
        if not sum(sizes[-1]) or any(
            digit(SHAPE, row, target, precision=2).dual is None
            for _, rows in groups
            for row in rows
        ):
            continue
        results.append(dict(trial=i, tensor=t, sizes=sizes, probe=search(groups, target, 2)))
    return dict(draws=count, filtered=used, failures=results)


def tower():
    """T_m = T + 2^m e_0 tensor e_1 tensor e_2, for every m >= 1."""
    _, seed, t, minima = next(row for row in draw(5) if row[0] == 4)
    base = representatives(SHAPE, seed)
    target = replay(SHAPE, base)
    probe = ((1, 1, 1, 1), (1, 1, 0, 0), (0, 1, -1, 0))
    if contraction(target, probe) != 0:
        raise ArithmeticError("base reading")
    for r in minima:
        sys = digit(SHAPE, representatives(SHAPE, r), target)
        if sys.ranks != (48, 48) or len(_normalize(sys, r)[1]) != 2:
            raise ArithmeticError("expected exactly two normalized directions")
    # Keep one collinear pair on the middle factor, change its outer basis.
    a, b, c = base[4]
    x, y, z = base[2]

    def add(a, x, s=1):
        return tuple(v + s * w for v, w in zip(a, x))

    if b != y:
        raise ArithmeticError("lost repeated factor")
    basis_pair = [
        ((a, b, c), (x, b, z)),
        ((a, b, add(c, z, -1)), (add(x, a), b, z)),
        ((add(x, a), b, c), (x, b, add(z, c, -1))),
    ]
    actual = set()
    for pair in basis_pair:
        terms = (base[0], base[1], base[3], *pair)
        if replay(SHAPE, terms) != target:
            raise ArithmeticError("bad basis")
        actual.add(
            tuple(
                sorted(tuple(sum((x % 2) << i for i, x in enumerate(v)) for v in g) for g in terms)
            )
        )
    if actual != set(minima):
        raise ArithmeticError("unaccounted minimum")
    groups, sizes = fibres(minima, target, 5)
    if sizes != [[4**k] * 3 for k in range(5)]:
        raise ArithmeticError("unexpected fibre dimensions")
    adjusted = tuple(x + 32 * (j == 6) for j, x in enumerate(target))
    for _, rows in groups:
        for row in rows:
            if digit(SHAPE, row, adjusted, precision=5).dual is None:
                raise ArithmeticError("unexpected extension")
            for g in row:
                if prod(gcd(32, sum(x * y for x, y in zip(p, v))) for p, v in zip(probe, g)) % 64:
                    raise ArithmeticError("lost common probe")
    return dict(
        seed=seed,
        tensor=t,
        minima=minima,
        probe=probe,
        cut_ranks=[len(basis(u)) for u in unfold(SHAPE, t)],
        sizes=sizes,
        base=target,
        correction_index=6,
        checked=sum(sizes[-1]),
    )


def run():
    return dict(tower=tower(), natural=obstruction_panel(8192))
