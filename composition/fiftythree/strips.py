"""Directed branch inversion, bounded distortion and pressure of guarded addresses."""

from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from subprocess import check_output
from subprocess import run as compile_cpp
from tempfile import TemporaryDirectory

import numpy as np

from ..collatz_guard_dimension import log_interval
from ._balls import U, ceil, first

R = 1 << 64
M = 10**8
SCALE = 128
MEM = 3
ROUNDS = 320


def evaluate(i, name):
    return first(i * (U // R), 0, name)


def inverse(name, b, t):
    lo, hi = (17 + 4 * b) * R // 4, (19 + 4 * b) * R // 4

    def before(x):
        a, _ = evaluate(x, name)
        d = a.x - t * (U // R)
        assert abs(d) > a.r
        return (d < 0) ^ bool(b)

    assert before(lo) and not before(hi)
    while hi - lo > 1:
        p = (lo + hi) // 2
        if before(p):
            lo = p
        else:
            hi = p
    return lo, hi


def bounds(name, l, r):
    # Real |f''| <= pi + pi^2*13/4 < 36 on [4,6].
    c = (l + r) // 2
    _, a = evaluate(c, name)
    e = a.r + 36 * (r - c) * (U // R)
    return (abs(a.x) - e) * M // U, ceil((abs(a.x) + e) * M, U)


def branches(name, depth=7):
    G = {"": (4 * R, 6 * R)}
    data = []
    for k in range(1, depth + 1):
        widths = []
        for seq in product("01", repeat=k):
            w = "".join(seq)
            b = int(w[0])
            s, t = G[w[1:]]
            if b:
                s, t = t, s
            l = inverse(name, b, s)[0]
            r = inverse(name, b, t)[1]
            p, q = G[w[:-1]]
            assert p < l < r < q and 3 * (r - l - 2) <= abs(s - t)
            for x, y in ((l, s), (r, t)):
                a, _ = evaluate(x, name)
                assert abs(a.x - y * (U // R)) + a.r <= 14 * (U // R)
            G[w] = l, r
            low, high = bounds(name, l, r)
            assert high > low
            widths.append([w, l, r, low, high])
        for a, b in zip(
            sorted(widths, key=lambda t: t[1]), sorted(widths, key=lambda t: t[1])[1:]
        ):
            assert a[2] < b[1]
        data.append(widths)
    return data


def pressure(layer, limit, inner, d):
    L = 1 << MEM
    A = (limit - 1) * SCALE + 1
    # Reading backwards, prepend b to the next MEM bits of the address.
    # Only the final cross products and interval logs certify a bound.
    cap = np.array([v[4 if inner else 3] for v in layer], dtype=np.int64)
    assert len(cap) == 2 * L and np.all(cap > 3 * M)
    w = np.array([round(10**6 * (M / int(y)) ** d) for y in cap], dtype=np.int64)
    assert max(w) <= 10**6
    q = np.arange(A, dtype=np.int64)
    t0 = np.minimum(A, 2 * q + SCALE)
    t1 = (2 * q + (2 if inner else 0)) // 3
    v = np.full((L, A + 1), 1 << 38, dtype=np.int64)
    v[:, A] = 0

    def mv():
        h = np.arange(L)[:, None] // 2
        return w[:L, None] * v[h, t0] + w[L:, None] * v[h + L // 2, t1]

    for _ in range(ROUNDS):
        e = mv()
        div = max(0, int(e.max()).bit_length() - 40)
        v[:, :A] = np.maximum(1, e >> div)
    values = mv()
    best = None
    for j in range(L):
        for i in range(A):
            # Rebuild targets and rows with Python integers.
            z = (2 * i + 2 * inner) // 3
            a = int(w[j + L]) * int(v[j // 2 + L // 2, z])
            if 2 * i + SCALE < A:
                a += int(w[j]) * int(v[j // 2, 2 * i + SCALE])
            b = int(v[j, i])
            assert int(values[j, i]) == a and a > 0 and b > 0
            if best is None or (
                a * best[1] < best[0] * b if inner else a * best[1] > best[0] * b
            ):
                best = a, b, j, i
    r = Q(*best[:2])
    loc = []
    for p, t in zip(cap, w, strict=True):
        a, b = log_interval(r / int(t))
        c, e = log_interval(Q(int(p), M))
        loc.append(a / e if inner else b / c)
    val = min(loc) if inner else max(loc)
    edge = loc.index(val)
    val = (val * M).__floor__() if inner else (val * M).__ceil__()
    return {
        "bound": val,
        "ratio": str(r),
        "location": best[2:],
        "edge": edge,
        "weights": w.tolist(),
    }


def trial(exe, scale, mem, steps, limit, inner, w):
    p = [scale, mem, steps, limit, int(inner), *w]
    reply = check_output([exe], input=" ".join(map(str, p)) + "\n", text=True)
    hi, lo, y, row, pos, low, high = map(int, reply.split())
    return Q((hi << 64) + lo, y), row, pos, low, high


def refine(exe, layer, limit, inner, d):
    member = 4 if inner else 3
    cap = [t[member] for t in layer]
    w = [round(10**9 * (M / p) ** d) for p in cap]
    assert len(w) == 128
    r, j, i, low, high = trial(exe, 8192, 6, 320, limit, inner, w)
    assert 0 < low <= high < 2**42
    loc = []
    for p, t in zip(cap, w, strict=True):
        a, b = log_interval(r / t)
        c, e = log_interval(Q(p, M))
        loc.append(a / e if inner else b / c)
    val = min(loc) if inner else max(loc)
    edge = loc.index(val)
    bound = (val * M).__floor__() if inner else (val * M).__ceil__()
    return {
        "bound": bound,
        "edge": edge,
        "ratio": str(r),
        "location": [j, i],
        "weights": w,
        "range": [low, high],
    }


def fine(records):
    rows = []
    with TemporaryDirectory() as td:
        exe = Path(td) / "pressure"
        compile_cpp(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-fopenmp",
                "-Wall",
                Path(__file__).with_name("precision.cpp"),
                "-o",
                exe,
            ],
            check=True,
        )
        # Rounding seeds are proposals from the first high resolution run.
        for (name, G, coarse), seeds in zip(
            records, ((0.281558, 0.284438), (0.281565, 0.284444)), strict=True
        ):
            for (limit, a, b), d in zip(coarse, seeds, strict=True):
                inner = refine(exe, G[6], limit, True, d)
                outer = refine(exe, G[6], limit, False, d)
                assert a["bound"] < inner["bound"] < outer["bound"] < b["bound"]
                rows.append([name, limit, inner, outer])
        for i in (0, 1):
            assert rows[i][3]["bound"] < rows[i + 2][2]["bound"]
    return {"qScale": 8192, "memory": 6, "rounds": 320, "rows": rows}


def run(times, inputs):
    result = []
    for name in ("F", "Fc"):
        G = branches(name)
        rows = []
        for limit in (70, 94):
            p = G[MEM]
            first = pressure(p, limit, True, 0.30)
            d = first["bound"] / M
            a = pressure(p, limit, True, d)
            b = pressure(p, limit, False, d)
            assert 0 < a["bound"] < b["bound"] < M
            rows.append([limit, a, b])
        assert rows[0][2]["bound"] < rows[1][1]["bound"]
        result.append([name, G, rows])
    return {
        "coordinateScale": R,
        "derivativeScale": M,
        "qScale": SCALE,
        "memory": MEM,
        "rounds": ROUNDS,
        "records": result,
        "fine": fine(result),
    }
