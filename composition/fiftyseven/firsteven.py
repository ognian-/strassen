"""Literal later omissions for the first surviving length classes."""

from pathlib import Path
from subprocess import check_call
from tempfile import TemporaryDirectory

from ..fortyseven.common import get
from .omissions import parity

REQUIRES = ("omissions",)


def multiply(x, y, m):
    a, b, c, d = x
    p, q, r, s = y
    return (
        (a * p + b * r) % m,
        (a * q + b * s) % m,
        (c * p + d * r) % m,
        (c * q + d * s) % m,
    )


def trace(k, m):
    A = (1, -4, 1, 0)
    B = (1, 0, 0, 1)
    while k:
        if k % 2:
            B = multiply(A, B, m)
        A = multiply(A, A, m)
        k //= 2
    return (B[0] + B[3]) % m


def test(exe, k, b):
    m = 1 << (b + 2)
    U = [trace(k - i, m) for i in range(b + 1)]
    assert all(U[i] == (U[i + 1] - 4 * U[i + 2]) % m for i in range(b - 1))
    terms = [((2 * U[i + 1] - U[i]) << i) % m for i in range(b)]
    return parity(exe, b, terms, [1])[0]


def run(times, inputs):
    panel = get("omissions", inputs)
    candidates = panel["waves"][-1][-1][1:21]
    record = []
    with TemporaryDirectory() as h:
        exe = Path(h) / "omit"
        check_call(
            [
                "g++",
                "-std=c++17",
                "-DWIDER",
                "-O3",
                "-march=native",
                Path(__file__).with_name("_omissions.cpp"),
                "-o",
                exe,
            ]
        )
        for k in candidates:
            first = next((b for b in range(28, 35) if test(exe, k, b)), None)
            record.append([k, first])
            if not first:
                break
    return {
        "columns": record,
        "first_open": record[-1][0]
        if not record[-1][1]
        else panel["waves"][-1][-1][21],
    }
