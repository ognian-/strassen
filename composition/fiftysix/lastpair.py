"""All unequal marks in minimal rational X(7,7) solutions."""

import itertools as it
import subprocess
from collections import Counter
from fractions import Fraction as Q
from functools import cache
from pathlib import Path
from tempfile import TemporaryDirectory

import sympy as sp

from ._crosspairs import h, linear


def orbits(p):
    for A in {3: [(0, 1, 2)], 4: [(0, 1, 2, 3), (0, 1, 2, 4)], 5: [(0, 1, 2, 3, 4)]}[p]:
        L = [
            linear(A)
            for A in it.permutations(range(1, 8), 3)
            if len(set(linear(A))) == 8
        ]
        K = [
            (u, a, b)
            for u in L
            for a, b in it.product(range(8), repeat=2)
            if {u[x] ^ a for x in A} == set(A)
        ]
        B = set(it.permutations(range(8), p))
        while B:
            g = min(B)
            W = {
                tuple(
                    y
                    for x, y in sorted(
                        (u[i] ^ a, u[j] ^ b) for i, j in zip(A, g, strict=True)
                    )
                )
                for u, a, b in K
            }
            B -= W
            yield tuple(zip(A, g, strict=True))


def decode(m):
    return [i + 1 + (i >= 7) for i in range(14) if m >> i & 1]


@cache
def weights(A, t, m):
    D = decode(m)
    H = sp.Matrix(
        [
            [a * h(x, y) + b * h(z | 8, y) for y in D]
            for x, z in A
            for a, b in [((1 + t) / 2, (1 - t) / 2)]
        ]
    )
    u = H.gauss_jordan_solve(sp.ones(4, 1))[0]
    assert not u.free_symbols and all(u)
    return tuple(sum(h(i, j) * v for j, v in zip(D, u, strict=True)) for i in range(16))


def extend(A, t, S, counts):
    pp = set(range(8)) - {x for x, y in A}
    nn = set(range(8, 16)) - {8 + y for x, y in A}
    a, b = (1 + t) / 2, (1 - t) / 2
    rows = [weights(A, t, m) for m in S]
    counts["selections"] += 1
    for P, N, u, v in [(pp, nn, a, b), (nn, pp, b, a)]:
        for (x, y), z in it.product(it.combinations(sorted(P), 2), sorted(N)):
            w = None
            counts["attempts"] += 1
            for R in rows:
                r = R[x] - R[y]
                s = 1 - u * R[y] - v * R[z]
                if not r:
                    if s:
                        counts["inconsistent"] += 1
                        break
                elif s == 0 or s / r == u:
                    counts["zero"] += 1
                    break
                elif w is not None and s / r != w:
                    counts["different"] += 1
                    break
                else:
                    w = s / r
            else:
                raise AssertionError((A, t, S, x, y, z, w))


def native(layouts):
    s = "".join(
        " ".join(map(str, [len(v), i, *[u for x in v for u in x]])) + "\n"
        for i, v in enumerate(layouts)
    )
    with TemporaryDirectory() as d:
        exe = Path(d) / "marks"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                str(Path(__file__).with_name("_lastpair.cpp")),
                "-o",
                str(exe),
            ],
            check=True,
        )
        return subprocess.run(
            [str(exe)], input=s, text=True, capture_output=True, check=True
        ).stdout.splitlines()


def run(times, inputs):
    layouts = [*orbits(3), *orbits(4), *orbits(5)]
    assert len(layouts) == 77
    total = Counter()
    archive = []
    for row in native(layouts):
        tag, *data = row.split()
        data = list(map(int, data))
        if tag == "L":
            (j,) = data
            assert j == len(archive)
            A = layouts[j]
            archive.append({"pairs": A, "tests": []})
        elif tag == "V":
            a, b, nb = data
            t = Q(a, b)
            residual = []
            counts = Counter()
        elif tag == "S":
            *S, U = data
            assert len(A) == 4 and t in (2, 3)
            extend(A, t, S, counts)
            residual.append([sorted(S), U])
        else:
            assert tag == f"{a}/{b}"
            assert sum(data) == len(residual)
            total.update(counts)
            archive[-1]["tests"].append([str(t), nb, data, sorted(residual), counts])
    assert len(archive) == len(layouts)
    return {"panels": archive, "triple": total}
