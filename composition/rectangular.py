"""Exhaustive rectangular table experiments with an independent subset oracle."""
from collections import Counter
from itertools import permutations, product
from pathlib import Path
from random import Random
import subprocess
from tempfile import TemporaryDirectory

from .controls import ternary_cut
from .geometry import atom_mask, indices
from .lift import lift
from .obstruction import compare, digit, reconstruct, replay, representatives
from .panels import bits, cut_rank
from .search import minimum_recipes
from .second import fixed_exception, second_error

SHAPES = ((2, 3, 4), (2, 4, 3), (3, 3, 4), (3, 4, 3))


def tables(shape):
    """First tensor in numeric order in each independent label orbit."""
    if shape not in SHAPES:
        raise ValueError("unsupported rectangular panel")
    a, b, c = shape
    permutations3 = list(product(*(permutations(range(d)) for d in shape)))
    unseen = {sum(1 << (i*c+x) for i, x in enumerate(labels))
              for labels in product(range(c), repeat=a*b)}
    for t in sorted(unseen):
        if t not in unseen:
            continue
        coords = [(i//(b*c), i//c % b, i % c) for i in indices(t)]
        group = {sum(1 << ((x[i]*b + y[j])*c + z[k]) for i, j, k in coords)
                 for x, y, z in permutations3}
        if not group <= unseen:
            raise ArithmeticError("overlapping orbits")
        unseen.difference_update(group)
        yield t, len(group)


def oracle(rows):
    source = Path(__file__).with_suffix(".cpp")
    data = "".join(f"{a} {b} {c} {t}\n" for (a, b, c), t in rows)
    with TemporaryDirectory() as work:
        binary = Path(work)/"rectangular"
        subprocess.run(["g++", "-std=c++17", "-O3", source, "-o", binary], check=True)
        output = subprocess.check_output([binary], text=True, input=data)
    return [tuple(map(int, row.split())) for row in output.splitlines()]


def _pivots(columns, order):
    """Reuse one binary Jacobian and its column preimages at every digit."""
    pivots = {}
    for j in order:
        column, label = columns[j], 1 << j
        while column:
            bit = column & -column
            if bit not in pivots:
                pivots[bit] = column, label
                break
            v, h = pivots[bit]
            column ^= v
            label ^= h
    return pivots


def _path(shape, recipe, target, pivots, slots):
    terms = representatives(shape, recipe)
    for s in range(1, 8):
        error = [x-y for x, y in zip(target, replay(shape, terms))]
        if any(x % (1 << s) for x in error):
            raise ArithmeticError("incorrect digit")
        rhs = sum(1 << i for i, x in enumerate(error) if (x >> s) & 1)
        h = 0
        while rhs:
            pair = pivots.get(rhs & -rhs)
            if pair is None:
                return None
            rhs ^= pair[0]
            h ^= pair[1]
        updated = [[list(v) for v in term] for term in terms]
        for j in indices(h):
            i, m, k = slots[j]
            updated[i][m][k] += 1 << s
        terms = updated
    return terms


def recover_thirds(shape, recipe, target, first, attempts=128):
    """Certify by replaying the centered numerators over denominator three."""
    columns = [sum(1 << i for i in col) for col in first.columns]
    order = list(range(len(columns)))
    rng = Random(1)
    goal = tuple(27*x for x in target)
    for trial in range(1, attempts+1):
        terms = _path(shape, recipe, target, _pivots(columns, order), first.slots)
        if terms is not None:
            nums = tuple(tuple(tuple((3*x+128) % 256-128 for x in v)
                               for v in term) for term in terms)
            if replay(shape, nums) == goal:
                reduction = tuple(tuple(tuple(x % 2 for x in v) for v in term) for term in nums)
                if reduction != representatives(shape, recipe):
                    raise ArithmeticError("wrong binary representative")
                return nums, trial
        rng.shuffle(order)
    return None


def classify(shape, t, recipe, target, trials, exceptional):
    if lift(shape, recipe, target) is not None:
        return "signed"
    free, fixed = compare(shape, recipe, target)
    if free.dual:
        if not fixed.dual:
            raise ArithmeticError("inconsistent free obstruction")
        return "blocked"
    exact = recover_thirds(shape, recipe, target, free)
    if exact is None:
        raise ArithmeticError(f"unresolved free lift for {t} {recipe}")
    trials[exact[1]] += 1
    if fixed.dual:
        return "free_only"
    evidence = fixed_exception(shape, recipe, target)
    q, at = second_error(shape, recipe, target)
    n, root = q.zeros()
    if not n or q.value(root) or digit(shape, at(root), target, precision=2).dual:
        raise ArithmeticError("exact lift contradicted by quadratic")
    exceptional.append(dict(tensor=t, recipe=recipe, **evidence,
                            free_dimension=len(q.linear), free_extendible=n))
    return "fixed_integer" if evidence["fixed_witness"] else "fixed_four_only"


def signed_extra(shape, t, rank):
    """Construct an upper bound one term above the binary minimum."""
    for atom in product(*(range(1, 1 << d) for d in shape)):
        child = t ^ atom_mask(shape, atom)
        # A first term can lower each unfolding rank by at most one.
        for rest in minimum_recipes(shape, child, rank):
            answer = lift(shape, (atom,)+rest, bits(shape, t))
            if answer is not None:
                return answer
    raise ArithmeticError("no one-extra upper bound found")


def integer_minimum(shape, t, recipes):
    """Give a witness at the binary budget, or a ternary cut exclusion."""
    k = len(recipes[0])
    for mode in range(3):
        test = ternary_cut(t, shape, mode)
        r = test["cut"]
        if (k < r or (k == r and test["inside"] < k)
                or (k == r+1 and test["best_line"] < k)):
            return dict(mode=mode, **test)
    target = bits(shape, t)
    if shape == (3, 4, 3) and t == 10001990922:
        # Separate the common sum-one output, then solve in the sum-zero plane.
        terms = (((1, 1, 0), (-1, -1, -2, -1), (0, 1, -1)),
                 ((0, 1, 0), (-1, 0, -2, -1), (1, -2, 1)),
                 ((-1, 2, 1), (1, 0, 1, 1), (1, -1, 0)),
                 ((0, 1, 1), (-2, -1, -1, -1), (1, 0, -1)),
                 ((1, 1, 1), (1, 1, 1, 1), (1, 1, -1)))
        if len(terms) != k or replay(shape, terms) != target:
            raise ArithmeticError("incorrect sum-zero reconstruction")
        return dict(terms=terms)
    for recipe in recipes:
        found = reconstruct(shape, recipe, target, denominator=1, attempts=50)
        if found is not None:
            terms = tuple(tuple(tuple(map(int, v)) for v in g) for g in found[0])
            if replay(shape, terms) != target:
                raise ArithmeticError("incorrect integer reconstruction")
            return dict(terms=terms)
    raise ArithmeticError("unresolved integer rank")


def census(shapes=SHAPES):
    groups = {(shape, t): size for shape in shapes for t, size in tables(shape)}
    rows = oracle(groups)
    result = {}
    for ((shape, t), weight), (rank, count) in zip(groups.items(), rows, strict=True):
        recipes = list(minimum_recipes(shape, t, cut_rank(shape, t)+2))
        if (len(recipes) != count or len(set(recipes)) != count
                or any(len(recipe) != rank for recipe in recipes)):
            raise ArithmeticError("binary rank or basis count disagrees with subset oracle")
        row = result.setdefault("".join(map(str, shape)), dict(
            reps=0, tables=0, ranks=Counter(), outcomes=Counter(), labeled=Counter(),
            tables_with=Counter(), trials=Counter(), exceptions=[], gaps=[],
            rank_profiles=Counter()))
        row["reps"] += 1
        row["tables"] += weight
        row["ranks"][rank] += weight
        target = bits(shape, t)
        scores = Counter(classify(shape, t, recipe, target, row["trials"], row["exceptions"])
                         for recipe in recipes)
        row["outcomes"].update(scores)
        for key, n in scores.items():
            row["labeled"][key] += weight*n
            row["tables_with"][key] += weight
        signed = rank + int(not scores["signed"])
        localized = rank + int(scores["blocked"] == count)
        integer = rank
        if signed > rank:
            extra = signed_extra(shape, t, rank)
            certificate = integer_minimum(shape, t, recipes)
            integer += int("terms" not in certificate)
            if len(extra) != signed or replay(shape, extra) != target or integer < localized:
                raise ArithmeticError("invalid rank profile")
            row["gaps"].append(dict(tensor=t, size=weight, scores=scores,
                                    signed=extra, integer=certificate))
        row["rank_profiles"][f"{rank}/{localized}/{integer}/{signed}"] += weight
    return result
