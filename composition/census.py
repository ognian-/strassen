"""Labeled three-symbol tables, independent distance checks and all binary minima."""
from collections import Counter
from itertools import permutations, product
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from .controls import ternary_cut
from .geometry import atom_mask, evaluate, indices, operation
from .lift import lift
from .obstruction import compare, reconstruct, replay, representatives
from .panels import bits, cut_rank
from .search import minimum_recipes

SHAPE = (3, 3, 3)
ATOMS = tuple(product(range(1, 8), repeat=3))


def paths():
    source = Path(__file__).with_name("tables.cpp")
    with TemporaryDirectory() as work:
        binary = Path(work)/"tables"
        subprocess.run(["g++", "-std=c++17", "-O3", source, "-o", binary], check=True)
        output = subprocess.check_output([binary, "--mass-paths"], text=True)
    tables = {}
    for code, line in enumerate(output.splitlines()):
        t, *labels = map(int, line.split())
        recipe = tuple(sorted(ATOMS[j] for j in labels))
        table = operation(SHAPE, lambda i, j: code//3**(3*i+j) % 3)
        if table != t or evaluate(SHAPE, recipe) != t:
            raise ArithmeticError("malformed mass path")
        tables[t] = recipe
    if len(tables) != 3**9:
        raise ArithmeticError("incomplete oracle")
    return tables


def orbit(t):
    coords = [(i//9, i//3 % 3, i % 3) for i in indices(t)]
    return {sum(1 << (9*a[i]+3*b[j]+c[k]) for i, j, k in coords)
            for a, b, c in product(permutations(range(3)), repeat=3)}


def outcome(t, recipe):
    target = bits(SHAPE, t)
    full, fixed = compare(SHAPE, recipe, target)
    if lift(SHAPE, recipe, target) is not None:
        if fixed.dual or full.dual:
            raise ArithmeticError("signed witness contradicted by obstruction")
        return "signed"
    if fixed.dual is None:
        if full.dual:
            raise ArithmeticError("restriction created a lift")
        return "fixed_only"
    return "blocked" if full.dual else "free_only"


def one_more(t, k):
    """Construct an upper bound. This search need not find every longer lift."""
    for g in ATOMS:
        child = t ^ atom_mask(SHAPE, g)
        if k > cut_rank(SHAPE, child)+2:
            continue
        for rest in minimum_recipes(SHAPE, child, k):
            witness = lift(SHAPE, (g,)+rest, bits(SHAPE, t))
            if witness is not None:
                return witness
    raise ArithmeticError("no one-extra upper bound")


def certificate(t, recipe, denominator=3):
    """Return exact numerators over 1 or 3 and check the prescribed reduction."""
    target = bits(SHAPE, t)
    found = reconstruct(SHAPE, recipe, target, denominator=denominator,
                        attempts=128 if denominator == 1 else 9)
    if found is None:
        raise ArithmeticError("exact reconstruction unresolved")
    witness, trials = found
    numerators = tuple(tuple(tuple(int(denominator*x) for x in v) for v in term)
                       for term in witness)
    reduction = tuple(tuple(tuple(x % 2 for x in v) for v in term) for term in numerators)
    if (reduction != representatives(SHAPE, recipe)
            or replay(SHAPE, numerators) != tuple(denominator**3*x for x in target)):
        raise ArithmeticError("wrong binary reduction or cleared rational identity")
    return numerators, trials


def census():
    tables = paths()
    chosen = {t: outcome(t, recipe) for t, recipe in tables.items()}
    split, all_outcomes, by_table = Counter(), Counter(), Counter()
    trials, integral_trials, exact = Counter(), Counter(), Counter()
    ranks = Counter()
    reps = presentations = 0
    failures, exceptions = {}, {}
    while tables:
        t = next(iter(tables))
        k = len(tables[t])
        r = cut_rank(SHAPE, t)
        group = orbit(t)
        if any(len(tables.pop(u)) != k for u in group):
            raise ArithmeticError("distance changes within an orbit")
        # Give the compiler the whole r+2 range independently of the oracle distance.
        recipes = list(minimum_recipes(SHAPE, t, r+2))
        if (not recipes or any(len(recipe) != k for recipe in recipes)
                or len(set(recipes)) != len(recipes)):
            raise ArithmeticError("compiler disagrees with distance or repeated a basis")
        reps += 1
        presentations += len(recipes)
        split[f"{k}/{r}"] += 1
        scores = Counter()
        cut = ternary_cut(t)
        excluded = (k < cut["cut"] or (k == cut["cut"] and cut["inside"] < k)
                    or (k == cut["cut"]+1 and cut["best_line"] < k))
        for recipe in recipes:
            status = outcome(t, recipe)
            scores[status] += 1
            if status in ("fixed_only", "free_only"):
                _, attempts = certificate(t, recipe)
                trials[attempts] += 1
                if excluded:
                    exact["localized_only"] += len(group)
                else:
                    _, attempts = certificate(t, recipe, 1)
                    integral_trials[attempts] += 1
                    exact["integer_unsigned"] += len(group)
            else:
                exact[status] += len(group)
        for key, n in scores.items():
            all_outcomes[key] += len(group)*n
            by_table[key] += len(group)
        failed = sorted(u for u in group if chosen[u] == "blocked")
        if failed:
            failures[t] = dict(size=len(group), blocked_paths=len(failed), scores=scores)
        if "signed" not in scores:
            witness = one_more(t, k)
            if len(witness) != k+1 or replay(SHAPE, witness) != bits(SHAPE, t):
                raise ArithmeticError("invalid signed upper bound")
            exceptions[t] = dict(size=len(group), scores=scores, signed=witness)
        if (excluded and scores["signed"]) or scores["blocked"] == len(recipes):
            raise ArithmeticError("inconsistent or incomplete rank classification")
        ranks[f"{k}/{k+int(excluded)}/{k+int(not scores['signed'])}"] += len(group)
    return dict(representatives=reps, rank_cut=split, presentations=presentations,
                selected=Counter(chosen.values()), all_presentations=all_outcomes,
                tables_with=by_table, rational_trials=trials,
                integer_trials=integral_trials, exact=exact, binary_integer_signed=ranks,
                failed_selections=failures, exceptions=exceptions)
