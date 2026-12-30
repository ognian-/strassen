"""Exact coefficient test for two mixed polarizations of the installed 49."""

import ast
from fractions import Fraction
from itertools import product
from pathlib import Path


# The historical script also launches demonstrations when imported.
def installed():
    tree = ast.parse((Path(__file__).parents[2] / "hub_composition.py").read_text())
    return next(
        ast.literal_eval(node.value)
        for node in tree.body
        if isinstance(node, ast.Assign)
        and any(isinstance(v, ast.Name) and v.id == "STRASSEN" for v in node.targets)
    )


def sub(row, base, k):
    for j, x in base.items():
        a = row.get(j, 0) - k * x
        if a:
            row[j] = a
        else:
            row.pop(j, None)


class Basis:
    def __init__(self):
        self.rows = {}

    def add(self, source):
        row = {j: Fraction(x) for j, x in source.items() if x}
        while row:
            j = min(row)
            t = row[j]
            if j not in self.rows:
                self.rows[j] = {i: x / t for i, x in row.items()}
                return True
            sub(row, self.rows[j], t)
        return False

    def include(self, items):
        for x in items:
            self.add(x)
        return len(self.rows)


def outer(x, y, n=4):
    return {i * n + j: a * b for i, a in x.items() for j, b in y.items() if a * b}


def multiply(x, y):
    # Factors indexed by outer and inner input address.
    return {
        (i // 4 * 4 + j // 4) * 16 + i % 4 * 4 + j % 4: a * b
        for i, a in x.items()
        for j, b in y.items()
        if a * b
    }


def vectors():
    return [
        (
            {(a - 1) * 2 + b - 1: v for (a, b), v in x.items()},
            {(a - 1) * 2 + b - 1: v for (a, b), v in y.items()},
        )
        for x, y, _ in installed()
    ]


def rotate(x, y):
    return (
        {i: x.get(i, 0) + (-1 if i % 2 else 1) * x.get(i ^ 1, 0) for i in range(4)},
        {i: y.get(i, 0) + (1 if i >= 2 else -1) * y.get(i ^ 2, 0) for i in range(4)},
    )


def requested(turn):
    matrix = ((0, -1), (1, 0)) if turn else ((1, 0), (0, 1))
    return [
        {
            (2 * i + k) * 4 + 2 * l + j: matrix[k][l]
            for k, l in product(range(2), repeat=2)
            if matrix[k][l]
        }
        for i, j in product(range(2), repeat=2)
    ]


def mixed(p, q, sign):
    x, y = [dict(v) for v in p]
    sub(x, q[0], sign)
    sub(y, q[1], sign)
    for v in (x, y):
        assert (
            Basis().include(
                [{i % 4: a for i, a in v.items() if i // 4 == j} for j in range(4)]
            )
            == 2
        )
    return multiply(x, y)


def run(times, inputs):
    S = vectors()
    old = [
        multiply(outer(a, x), outer(b, y)) for (a, b), (x, y) in product(S, repeat=2)
    ]
    new = [
        (outer(a, x), outer(b, y))
        for a, b in S
        for x, y in (rotate(*S[k]) for k in (0, 1, 2, 5))
    ]
    original = [multiply(*pair) for pair in new]

    def target(turn):
        return [outer(a, b, 16) for a, b in product(requested(False), requested(turn))]

    assert Basis().include(old + target(False)) == 49
    assert Basis().include(old + target(True)) == 65
    full = [
        {16 * i + k: x for k, x in row.items()}
        for i in range(16)
        for row in [outer(a, b) for a, b in S] + requested(True)
    ]
    assert Basis().include(full) == 176
    out = []
    for d in (0, 1, 2):
        plus = []
        minus = []
        for i in range(d):
            a, b = S[i + 1]
            x, y = S[6]
            ref = (outer(a, x), outer(b, y))
            left = mixed(new[i], ref, -1)
            right = mixed(new[i], ref, 1)
            identity = dict(left)
            sub(identity, right, -1)
            sub(identity, original[i], 2)
            sub(identity, multiply(*ref), 2)
            assert not identity
            plus.append(left)
            minus.append(right)
        stages = []
        for t in range(d + 1):
            added = original[d:] + plus + minus[:t]
            installed = old + added
            X = Basis().include(installed) - 49
            Y = Basis().include(installed + target(True)) - 65
            external = Basis().include(full + added) - 176
            stages.append([len(added), X, Y, external, X - Y])
        assert stages[-1] == [28 + d, 28 + d, 12 + d, d, 16]
        out.append(stages)
    return out
