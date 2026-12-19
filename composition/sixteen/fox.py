"""Exclude rationally split quadrics by a projective height sieve."""

from math import gcd, isqrt
from fractions import Fraction
from itertools import product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from ..fourteen.fox import hessian, clock_rows, kernel, determinant
from ..nine.matrix import build


def quadratic(b, c, d):
    a = 8 * b * d + c * c + 14 * c * d + d * d
    h = (
        -2 * b * b * c
        + 8 * b * b * d
        - 4 * b * c * c
        + 4 * b * c * d
        + 64 * b * d * d
        - 6 * c * c * c
        - 8 * c * c * d
        + 170 * c * d * d
        - 92 * d * d * d
    )
    k = (
        b**4
        + 4 * b**3 * c
        + 12 * b**3 * d
        + 10 * b * b * c * c
        + 64 * b * b * c * d
        + 62 * b * b * d * d
        + 12 * b * c**3
        + 76 * b * c * c * d
        - 64 * b * c * d * d
        - 552 * b * d**3
        + 9 * c**4
        - 48 * c**3 * d
        - 542 * c * c * d * d
        - 904 * c * d**3
        + 541 * d**4
    )
    return a, h, k


def pencil():
    types, rs, rows, _ = clock_rows(5)
    ks = kernel(rows[: 2 * len(rs)])

    def matrix(a, b, c, d):
        return hessian(types, [a * x + b * y + c * z + d * w for x, y, z, w in zip(*ks)])

    return matrix


def analyze(records):
    matrix = pencil()
    out = []
    split = []
    for b, c, d, s in records:
        if gcd(b, c, d) != 1 or d < 1:
            raise ArithmeticError("normalization")
        A, B, C = quadratic(b, c, d)
        if B * B - 4 * A * C != s * s:
            raise ArithmeticError("discriminant")
        if A:
            roots = {Fraction(-B + h, 2 * A) for h in (s, -s)}
        elif B:
            roots = {Fraction(-C, B)}
        elif C:
            continue
        else:
            raise ArithmeticError("whole pencil")
        for a in sorted(roots):
            q = a.denominator
            mat = matrix(a.numerator, q * b, q * c, q * d)
            if determinant(mat):
                raise ArithmeticError("determinant")
            for j in range(5):
                v = determinant([r[:j] + r[j + 1 :] for r in mat[:j] + mat[j + 1 :]])
                if v:
                    break
            row = [a.numerator, q, b, c, d, j, v]
            if v >= 0 and isqrt(v) ** 2 == v:
                split.append(row)
            out.append(row)
    return dict(
        pencils=len(records),
        roots=len(out),
        negative=sum(r[-1] < 0 for r in out),
        small=sum(max(abs(r[2]), abs(r[3]), r[4]) <= 32 for r in out),
        split=split,
        records=out,
    )


def run(times, inputs):
    # Both sides have total degree five. Check on a unisolvent simplex.
    matrix = pencil()
    for a, b, c, d in product(range(6), repeat=4):
        if a + b + c + d > 5:
            continue
        A, B, C = quadratic(b, c, d)
        if determinant(matrix(a, b, c, d)) != -12 * d * (A * a * a + B * a + C):
            raise ArithmeticError("quartic")
    with TemporaryDirectory() as d:
        lines = check_output([build(d, "fox", Path(__file__).parent)], text=True).splitlines()
    m, s, t = map(int, lines.pop().split())
    return dict(
        bound=m,
        triples=m * (2 * m + 1) ** 2,
        residues=s,
        squares=t,
        **analyze([list(map(int, r.split())) for r in lines]),
    )
