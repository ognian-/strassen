"""Binary block test for a rational difference of two five-mode products."""

from fractions import Fraction
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from math import isqrt
from itertools import product
from ..sixteen.fox import quadratic, pencil, analyze, build


def block(a, b, c, d):
    x = (
        -4 * a * b * d
        + 24 * a * d * d
        + 2 * b * b * c
        - 5 * b * b * d
        - 12 * b * c * d
        - 44 * b * d * d
        + 336 * d**3
    )
    z = (
        -2 * a * c * d
        - 14 * a * d * d
        + 2 * b * b * d
        + 2 * b * c * c
        + 5 * b * c * d
        - 3 * b * d * d
        - 6 * c * c * d
        - 40 * c * d * d
        - 106 * d**3
    )
    y = (
        8 * a * d * d
        + 4 * b * c * d
        + 12 * b * d * d
        + 2 * c**3
        + 15 * c * c * d
        + 36 * c * d * d
        + 27 * d**3
    )
    return x, z, y


def square(v):
    return v >= 0 and isqrt(v.numerator * v.denominator) ** 2 == v.numerator * v.denominator


def reduction():
    h = pencil()
    for b, c in product(range(7), repeat=2):
        for a in range(7 - b - c):
            A, B, C = quadratic(b, c, 1)
            x, z, y = block(a, b, c, 1)
            if x * y - z * z != -4 * (A * a * a + B * a + C):
                raise ArithmeticError("quartic")
            q = h(a, b, c, 1)
            v = [1, 2, 3, 4, 5]
            r = [0, 2, 0, b, 0]
            s = [0, 0, 2, c + 3, 0]

            def dot(u, w):
                return sum(i * j * t for i, row in zip(u, q) for j, t in zip(w, row))

            def project(u, w):
                return dot(u, w) + Fraction(dot(u, v) * dot(w, v), 12)

            if [project(r, r), project(r, s), project(s, s)] != [x, z, y]:
                raise ArithmeticError("block")


def run(times, inputs):
    reduction()
    with TemporaryDirectory() as d:
        rows = check_output([build(d, "fox", Path(__file__).parent)], text=True).splitlines()
    m, n, q = map(int, rows.pop().split())
    answer = analyze([list(map(int, r.split())) for r in rows])
    split = []
    for row in answer["records"]:
        v, w, b, c, d, *_ = row
        a = Fraction(v, w)
        x, z, y = block(a, b, c, d)
        if x * y != z * z:
            raise ArithmeticError("rank")
        if square(3 * d * x) and square(3 * d * y):
            split.append(row)
    if split != answer["split"]:
        raise ArithmeticError("minor")
    return dict(bound=m, triples=m * (2 * m + 1) * (4 * m + 1), residues=n, squares=q, **answer)
