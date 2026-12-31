"""Finite two-variable cone checks for order three at all nonnegative prices."""

import itertools
from fractions import Fraction
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftythree._serial import compose, graph, paired
from .choicesbase import emit


def scalar(G, p):
    """Select the winning affine term at this price in all below-two-flag games."""
    values = []

    def price(v):
        return p.denominator * v[0] + p.numerator * v[1]

    for f, b, A in G:
        if f == 2 or b >= 0:
            values.append((0, 0))
            continue
        choices = []
        for a, L in A:
            m, n = max((values[j] for j, t in L), key=price)
            choices.append((m + (9, 8, 0)[a], n + int(a == 2)))
        values.append(min(choices, key=price))
    return values


def input_graph():
    G, R = graph(3, True)
    P = sorted({Fraction(a, b) for b in range(1, 9) for a in range(13 * b, 17 * b + 1)})
    rows = []
    for a, b in itertools.pairwise(P):
        z = scalar(G, (a + b) / 2)
        if not rows or rows[-1][1] != z:
            rows.append((a, z))
    z = scalar(G, Fraction(500))
    z0 = scalar(G, Fraction(17))
    assert all(
        not n and c < 500 and c == a + 17 * b
        for (c, n), (a, b) in zip(z, z0, strict=True)
    )
    assert [z[i][0] for i in R[:2]] == [92, 101]
    rows.append((Fraction(17), z))
    s = [(len(G), R[-1])]
    for f, b, A in G:
        s.append((f, b, len(A)))
        s.extend((a, len(L), *(w for pair in L for w in pair)) for a, L in A)
    s.append((len(rows),))
    for p, r in rows:
        s.append((p.numerator, p.denominator, *(x for v in r for x in v)))
    return "".join(" ".join(map(str, row)) + "\n" for row in s), [
        str(t) for t, _ in rows
    ]


def witnesses():
    g1, g3 = graph(1, True), graph(3, True)
    examples = []
    for p, u, v, d in [
        (45, 60, 8, 50),
        (35, 0, 10, 45),
        (35, 0, 10, 42),
        (20, 10, 40, 28),
        (17, 0, 0, 2),
    ]:
        Q, S, H, parts = compose(g1, g3, (p, u, v), d)
        examples.append([[p, u, v, d], Q, S, H, parts])
    floors = []
    for p in (10, 13, 17):
        opt = paired(g3, (p * 4, 0, 0), 9, 4)
        floors.append([p, opt[2]])
    return examples, floors


def run():
    data, prices = input_graph()
    cases = []
    with TemporaryDirectory() as td:
        prog = Path(td) / "cones"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(prog),
            ]
        )
        for i in [3, 0, 1, 2]:
            result = check_output(
                [str(prog), str(i)], input=data, text=True
            ).splitlines()
            cases.append([i, result])
            print(i, result[-1], flush=True)
    return {"graph": prices, "cones": cases, "witnesses": witnesses()}


if __name__ == "__main__":
    emit(run)
