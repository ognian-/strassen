"""Two labelled circle motions on the archived integer signing family."""

from collections import Counter
import ast
from ..geometry import multiply
from ..search import minimum_recipes
from ..pascal import _signings
from ..frontier import ROOT


def pairings(terms):
    # F_P on A_i, B_j winds a monomial around the two circles by diag(u,v)
    # with u,v the two incidence indicators. We sum with signed multiplicities.
    table = Counter()
    for left, right, out in terms:
        for i, x in enumerate(left):
            for j, y in enumerate(right):
                if x * y:
                    for k, z in enumerate(out):
                        table[i, j, k] += x * y * z
    for i in range(2):
        for j in range(2):
            for k in range(2):
                table[2 * i + j, 2 * j + k, 2 * i + k] -= 1
    return {key: v for key, v in table.items() if v}


def identified(error):
    ans = Counter()
    for (i, j, k), v in error.items():
        ans[min(i, j), max(i, j), k] += v
    return {key: v for key, v in ans.items() if v}


def old_example():
    src = ast.parse((ROOT.parent / "test_pascal.py").read_text())
    fn = next(
        t
        for t in ast.walk(src)
        if isinstance(t, ast.FunctionDef) and t.name == "test_false_square"
    )
    return ast.literal_eval(
        next(
            t.value
            for t in fn.body
            if isinstance(t, ast.Assign) and t.targets[0].id == "terms"
        )
    )


def run():
    old = pairings(old_example())
    assert old == {(1, 2, 3): 2, (2, 1, 3): -2} and not identified(old)
    counts = Counter()
    classes = Counter()
    support_rows = []
    for recipe in minimum_recipes((4,) * 3, multiply(2), 7):
        row = Counter()
        for terms, raw in _signings(2, recipe):
            err = pairings(terms)
            assert {16 * i + 4 * j + k: v for (i, j, k), v in err.items()} == raw
            row["lifted"] += 1
            if not identified(err):
                row["identified"] += 1
                classes[tuple(sorted(err.items()))] += 1
                if not err:
                    row["ordered"] += 1
                    # A different presentation at length eight, with the same readings.
                    a, b, c = terms[0]
                    assert not pairings(
                        [
                            (a, b, tuple(2 * x for x in c)),
                            (a, b, tuple(-x for x in c)),
                            *terms[1:],
                        ]
                    )
        support_rows.append([row[k] for k in ("lifted", "identified", "ordered")])
        counts.update(row)
    return dict(
        counts=counts,
        signatures=len(classes),
        sizes=sorted(Counter(classes.values()).items()),
        per_support=support_rows,
        example=sorted(old.items()),
    )
