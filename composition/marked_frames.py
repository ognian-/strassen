"""Marked companion bases over F2. Infer the missing leg without a recipe catalogue."""

from collections import Counter, defaultdict
from itertools import combinations, product

from .frames import extend
from .geometry import basis, evaluate, multiply, operation, outer, span, split_matrix, unfold
from .search import _recover, minimum_recipes


def companion(atom, shape, mode):
    return outer(atom[(mode + 1) % 3], atom[(mode + 2) % 3], shape[(mode + 2) % 3])


def forced(shape, target, rank, mode, marks):
    """Given the minimum rank and distinct marked companions, return status and inverse.

    The marks contain *two* legs only. An open span is inconclusive.
    """
    if mode not in range(3) or rank < 0:
        raise ValueError("invalid cut or rank")
    rows = unfold(shape, target)[mode]
    marks = tuple(marks)
    width = shape[(mode + 2) % 3]
    if any(
        type(x) is not int
        or not 0 < x < 1 << (width * shape[(mode + 1) % 3])
        or not split_matrix(x, width)
        for x in marks
    ):
        raise ValueError("marks must be nonzero rank-one companions")
    marked = set(span(basis(marks)))
    frame = basis(rows + marks)
    if len(marked) != 1 << len(marks) or len(frame) > rank:
        return "invalid", None
    if len(frame) < rank:
        return "open", None
    points = {x: pair for x in span(frame) if (pair := split_matrix(x, width))}
    options = tuple(x for x in points if x not in marked)
    if len(basis(marks + options)) < rank:
        return "invalid", None
    if len(options) + len(marks) > rank:
        return "multiple", None
    recipe = _recover(rows, mode, marks + options, points)
    if len(recipe) != rank or evaluate(shape, recipe) != target:
        raise ArithmeticError("incorrect rank promise")
    return "forced", recipe


def close_one(shape, target, rank, mode, marks):
    """Close the last missing dimension using one auxiliary companion."""
    marks = tuple(marks)
    rows = unfold(shape, target)[mode]
    frame = basis(rows + marks)
    if len(frame) != rank - 1:
        raise ValueError("one missing dimension required")
    inside = set(span(frame))
    points = product(range(1, 1 << shape[(mode + 1) % 3]), range(1, 1 << shape[(mode + 2) % 3]))
    solution = None
    for a, b in points:
        w = outer(a, b, shape[(mode + 2) % 3])
        if w in inside:
            continue
        status, r = forced(shape, target, rank, mode, marks + (w,))
        if status == "multiple" or (r and solution and solution != r):
            return "multiple", None
        if r:
            solution = r
    return ("forced", solution) if solution else ("invalid", None)


def binary_pair(mode, a, b):
    """Complete any two adjacent legs via the local three-line rule of IV-B."""
    if mode not in range(3) or min(a, b) < 1 or max(a, b) > 15:
        raise ValueError("expected two side-two masks")
    result = set()
    for c in range(1, 16):
        g = (c, a, b)
        recipe = extend([g[-mode:] + g[:-mode]])
        if recipe:
            result.add(recipe)
    return result


def compare_pairs():
    shape = (4,) * 3
    expected = defaultdict(set)
    for recipe in minimum_recipes(shape, multiply(2), 7):
        for g in recipe:
            for i in range(3):
                expected[i, g[(i + 1) % 3], g[(i + 2) % 3]].add(recipe)
    counts = Counter()
    for key in product(range(3), range(1, 16), range(1, 16)):
        found = binary_pair(*key)
        if found != expected[key]:
            raise ArithmeticError("incorrect two-leg completion")
        counts[len(found)] += 1
    return counts


def survey(shape, target, budget):
    recipes = tuple(minimum_recipes(shape, target, budget))
    r = len(recipes[0])
    counts = [Counter() for _ in range(r + 1)]
    smallest = {recipe: r for recipe in recipes}
    for mode in range(3):
        oracle = defaultdict(set)
        for recipe in recipes:
            pairs = sorted(companion(atom, shape, mode) for atom in recipe)
            for k in range(r + 1):
                for seed in combinations(pairs, k):
                    oracle[seed].add(recipe)
        for marks, matches in oracle.items():
            status, result = forced(shape, target, r, mode, marks)
            if (
                status == "invalid"
                or (status == "forced" and matches != {result})
                or (status == "multiple" and len(matches) < 2)
            ):
                raise ArithmeticError("catalogue disagrees with companion test")
            k = len(marks)
            counts[k][status] += 1
            if len(matches) == 1 and status == "open":
                counts[k]["unique_open"] += 1
            if (
                status == "open"
                and shape == (3,) * 3
                and len(basis(unfold(shape, target)[mode] + marks)) == r - 1
            ):
                extra, only = close_one(shape, target, r, mode, marks)
                if (len(matches) == 1 and matches != {only}) or (
                    len(matches) > 1 and extra != "multiple"
                ):
                    raise ArithmeticError("one-dimensional extension disagrees")
                counts[k]["closed_" + extra] += 1
            if result:
                smallest[result] = min(k, smallest[result])
    return dict(
        rank=r,
        minima=len(recipes),
        cuts=[len(basis(c)) for c in unfold(shape, target)],
        smallest=Counter(smallest.values()),
        by_marks=counts,
    )


def panel():
    laws = dict(
        cyclic=lambda i, j: (i + j) % 3,
        product=lambda i, j: i * j % 3,
        maximum=max,
        shared=lambda i, j: abs((i + j) % 3 - i),
        truncated=lambda i, j: i + j if i + j < 3 else None,
    )
    shape = (3,) * 3
    result = {name: survey(shape, operation(shape, f), 6) for name, f in laws.items()}
    result["binary_matrix"] = survey((4,) * 3, multiply(2), 7)
    result["binary_two_legs"] = compare_pairs()
    binary = Counter()
    for values in product(range(2), repeat=4):
        t = operation((2,) * 3, lambda i, j: values[2 * i + j])
        row = survey((2,) * 3, t, 3)
        binary.update(row["smallest"])
    result["boolean_minima_by_marks"] = binary
    return result
