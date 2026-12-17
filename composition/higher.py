"""Campaign IV. A second-digit exclusion and a panel of five-output tables."""
from collections import Counter
from itertools import product
from random import Random

from exact_linalg import Z, determinant

from .geometry import basis, operation, unfold
from .lift import binary, lift, support
from .obstruction import digit, reconstruct, replay, representatives
from .panels import bits
from .search import minimum_recipes
from .second import second_error


def factor_jet(shape, start, end):
    """Coefficients of F(start + t*(end-start)) with all three legs labelled."""
    if len(start) != len(end):
        raise ValueError("unmatched products")
    delta = tuple(tuple(tuple(y-x for x, y in zip(v, w)) for v, w in zip(g, h))
                  for g, h in zip(start, end))
    layers = [[] for _ in range(4)]
    for g, h in zip(start, delta):
        for choice in product((0, 1), repeat=3):
            layers[sum(choice)].append(tuple((g, h)[c][i] for i, c in enumerate(choice)))
    return tuple(replay(shape, layer) for layer in layers)


def audit(shape, recipe, target, family):
    """Check every value, including nonroots, by substitution and fresh reduction."""
    if family not in ("free", "fixed", "signs"):
        raise ValueError("unknown correction family")
    fixed = family != "free"
    initial = digit(shape, representatives(shape, recipe), target, fixed=fixed)
    result = dict(ranks=initial.ranks, first=0, roots=0)
    if initial.dual is not None:
        return result
    q, at = second_error(shape, recipe, target, fixed=fixed, signs=family == "signs")
    pivots = [] if family == "signs" else sorted(basis(
        sum(1 << i for i in col) for col in initial.columns), reverse=True)
    count, root = q.zeros()
    values = Counter()
    exact = 0
    for word in range(1 << len(q.linear)):
        error = [x-y for x, y in zip(target, replay(shape, at(word)))]
        if any(x % 4 for x in error):
            raise ArithmeticError("lost first correction")
        residual = sum(1 << i for i, x in enumerate(error) if x % 8)
        for pivot in pivots:
            residual = min(residual, residual ^ pivot)
        if q.value(word) != residual:
            raise ArithmeticError("projected polynomial disagrees with substitution")
        values[residual] += 1
        if family == "signs" and not any(error):
            exact += 1
    if count != values[0]:
        raise ArithmeticError("incorrect root count")
    result.update(first=sum(values.values()), roots=count, image=len(values),
                  constant=q.constant, linear=q.linear,
                  cross=[(i, j, v) for (i, j), v in q.cross.items()])
    if family == "signs":
        result["exact"] = exact
    if root is not None:
        terms = at(root)
        if family != "signs":
            system = digit(shape, terms, target, fixed=fixed, precision=2)
            if system.dual is not None:
                raise ArithmeticError("lost projected root")
            terms = system.change(terms, system.correction)
        if any((x-y) % 8 for x, y in zip(target, replay(shape, terms))):
            raise ArithmeticError("incorrect lift to eight")
        result["mod8"] = terms
    return result


def jump(m):
    """Signed matching bounds for a five-output table jumping after precision m."""
    if type(m) is not int or m < 1:
        raise ValueError("positive precision required")
    n = 2**m + 1
    shape = (n+4, n, 5)

    def label(i, j):
        if i <= n:
            return int(i > 0 and i != j+1)
        return i-n+1 if j == i-n-1 else 0

    target = bits(shape, operation(shape, label))
    rows = unfold(shape, binary(target))[0]
    # One constant column from summing all five outputs at j=0.
    columns = [1 + j*5 for j in range(n)] + [2, 8, 14]
    minor = [[sum((r >> j) & 1 for j in range(5))] +
             [(r >> j) & 1 for j in columns] for r in rows]
    det = determinant(minor, Z)
    if abs(det) != 2**m or len(basis(rows)) != n+3:
        raise ArithmeticError("unexpected cut certificate")

    def unit(width, i):
        return tuple(int(k == i) for k in range(width))

    constant = ((1,)*(n+4), (1,)*n, unit(5, 0))
    extras = [(unit(n+4, n+1+j), unit(n, j), (-1,)+unit(5, j+2)[1:]) for j in range(3)]
    signed = [constant, *extras]
    modular = [constant]
    for j in range(n):
        a = tuple(int(0 < i <= n and i != j+1) for i in range(n+4))
        b, c = unit(n, j), (-1, 1, 0, 0, 0)
        signed.append((a, b, c))
        if j < n-1:
            modular.append((a, b[:-1]+(-1,), c))
    modular.extend(extras)
    errors = [x-y for x, y in zip(target, replay(shape, modular))]
    if any(v % (2**m) for v in errors) or replay(shape, signed) != target:
        raise ArithmeticError("missing upper bound")
    return dict(shape=shape, target=target, minor=minor, determinant=det,
                modular=modular, signed=signed)


def exclusion():
    """Rank eight modulo four, rank nine modulo eight, over Z and over Z[1/3]."""
    data = jump(2)
    shape, target, terms = data["shape"], data["target"], data.pop("modular")
    recipe = tuple(map(support, terms))
    families = {f: audit(shape, recipe, target, f) for f in ("free", "fixed", "signs")}
    if any(not a["first"] or a["roots"] for a in families.values()):
        raise ArithmeticError("digit and determinant disagree")
    jet = factor_jet(shape, representatives(shape, recipe), terms)
    if tuple(map(sum, zip(*jet))) != replay(shape, terms):
        raise ArithmeticError("parameter jet misses the endpoint")
    return dict(data, recipe=recipe, mod4=terms, families=families, jet=jet)


def _track(shape, recipe, target, witness):
    """Check the reductions of a localized lift in the same factor coordinates."""
    if replay(shape, witness) != target:
        raise ArithmeticError("incorrect exact witness")
    for term in witness:
        for leg in term:
            for x in leg:
                d = x.denominator
                while d % 3 == 0:
                    d //= 3
                if d != 1:
                    raise ArithmeticError("outside Z[1/3]")
    previous = representatives(shape, recipe)
    for s in range(1, 8):
        modulus = 2 ** (s+1)
        terms = tuple(tuple(tuple(x.numerator*pow(x.denominator, -1, modulus) % modulus
                                  for x in v) for v in g) for g in witness)
        if any(x % (modulus//2) != y for g, h in zip(terms, previous)
               for a, b in zip(g, h) for x, y in zip(a, b)):
            raise ArithmeticError("incompatible digits")
        if any((x-y) % modulus for x, y in zip(replay(shape, terms), target)):
            raise ArithmeticError("incorrect reduction")
        previous = terms


def tables(draws=500):
    """First minimum through seven for each seeded, surjective 4 x 4 -> 5 draw."""
    shape = (4, 4, 5)
    rng = Random(4)
    counts, records = Counter(), []
    for trial in range(draws):
        tensor = operation(shape, lambda i, j: rng.randrange(5))
        if len(basis(unfold(shape, tensor)[2])) != 5:
            counts["unused_symbol"] += 1
            continue
        recipe = next(minimum_recipes(shape, tensor, 7), None)
        if recipe is None:
            counts["above_seven"] += 1
            continue
        target = bits(shape, tensor)
        initial = digit(shape, representatives(shape, recipe), target)
        if initial.dual is not None:
            counts["first_failure"] += 1
            continue
        if initial.ranks[0] == len(target) or len(initial.kernel)-2*len(recipe) > 8:
            counts["outside_filter"] += 1
            continue
        families = {f: audit(shape, recipe, target, f) for f in ("free", "fixed", "signs")}
        counts["selected"] += 1
        counts["rank_"+str(len(recipe))] += 1
        for name, result in families.items():
            counts[name+"_first"] += result["first"]
            counts[name+"_roots"] += result["roots"]
            counts[name+"_survive"] += bool(result["roots"])
            counts[name+"_pass4"] += bool(result["first"])
            counts[name+"_cross"] += bool(result.get("cross"))
        signed = lift(shape, recipe, target)
        counts["exact_signings"] += families["signs"].get("exact", 0)
        if bool(families["signs"].get("exact")) != (signed is not None):
            raise ArithmeticError("sign solvers disagree")
        if signed is not None:
            counts["signed"] += 1
        witness = signed
        if signed is None and families["free"]["roots"]:
            attempt = reconstruct(shape, recipe, target)
            if attempt is not None:
                witness = attempt[0]
                fractional = any(x.denominator > 1 for g in witness for v in g for x in v)
                counts["localized" if fractional else "integer"] += 1
            else:
                counts["unresolved"] += 1
        if witness:
            _track(shape, recipe, target, witness)
        records.append(dict(trial=trial, tensor=tensor, recipe=recipe,
                            families=families, witness=witness))
    return dict(draws=draws, counts=counts, records=records)
