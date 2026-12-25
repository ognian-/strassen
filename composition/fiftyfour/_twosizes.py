"""Replay both length optimizers. Validate each selected width independently."""

from functools import cache
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..fiftythree._packing import fits
from ..fortyseven.common import get
from .pascaldata import unpack


def raw(L):
    yield str(len(L))
    for a, b, v in L:
        yield f"{a} {b} {v}"


def build(path):
    check_output(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-march=native",
            "-fopenmp-simd",
            "-Wall",
            "-Wextra",
            Path(__file__).with_name("splitstream.cpp"),
            "-o",
            path,
        ]
    )


@cache
def crosses(width, offset):
    M = [0]
    for i in range(64):
        M.append(M[-1] + ((offset + i * width) % 64 + width > 64))
    return M


def extra(width, count, offset=0):
    q, r = divmod(count, 64)
    M = crosses(width, offset)
    return q * M[64] + M[r]


def cost(n, k, w, p):
    return (
        4
        + 8 * ((n * w + 22 * k + 63) // 64)
        + p * (2 * n + k + extra(w, n) + extra(22, k, n * w % 64))
    )


def verify(L, T, p):
    import numpy as np

    # Histograms of exact required signed widths. No native prefix table.
    a, b, Q, H = T
    assert 0 < a <= b <= len(L)
    assert sum(h for h, *_ in H) == len(L)
    assert all(h in (a, b) for h, *_ in H[:-1]) and 0 < H[-1][0] <= b
    i = charge = 0
    for h, u, v, k in H:
        V = L[i : i + h]
        assert k == sum(not fits(x, y, u, v) for x, y, _ in V) <= 2**v
        tab = np.zeros((13, 13), dtype=int)
        for x, y, _ in V:
            tab[1 + abs(x).bit_length(), 1 + (y if y >= 0 else ~y).bit_length()] += 1
        counts = h - tab.cumsum(axis=0).cumsum(axis=1)
        value, miss, r, t = min(
            (cost(h, int(counts[r, t]), r + t, p), int(counts[r, t]), r, t)
            for r in range(1, 13)
            for t in range(1, 13)
            if counts[r, t] <= 1 << t
        )
        assert [miss, r, t] == [k, u, v]
        charge += value
        i += h
    assert Q == charge


def solve(L, exe, p):
    lines = check_output(
        [exe, str(p)], text=True, input="\n".join(raw(L)) + "\n"
    ).splitlines()
    info, A, B = ([int(i) for i in line.split()] for line in lines)
    data = []
    for X in (A, B):
        a, b, Q = X[:3]
        H = [X[j : j + 4] for j in range(3, len(X), 4)]
        T = [a, b, Q, H]
        verify(L, T, p)
        data.append(T)
    assert info[0] <= B[2] <= info[1] <= A[2] and A[0] == A[1]
    return [info, *data]


def run(times, inputs, p):
    results = []
    with TemporaryDirectory() as d:
        path = Path(d) / "split"
        build(path)
        for n, m, L in unpack(get("pascaldata", inputs)):
            start = perf_counter()
            results.append([n, m, len(L), *solve(L, path, p)])
            times[f"{n}-{m}"] = perf_counter() - start
    return results
