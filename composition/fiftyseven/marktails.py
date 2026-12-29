"""Optimizing the whole k+1 bit inverse on complete signed mark choices."""

from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ..fiftyfive.returndigits import reading, unit_powers
from ..fiftysix.gainlaw import trace
from ..fiftysix.switchdegree import degree, reducible, values


def menu(t):
    u = trace(1, 2, t)
    V = {}
    for i in range(t):
        a = (u[i] << (t - i)) - u[t]
        for v, pair in ((a, (i, t)), (-a, (t, i))):
            V.setdefault(v % (2 << t), pair)
    return V


def setup(d, k, limit):
    rows = [list(menu(t)) for t in range(1, k + 1)]
    return f"{d} {k} {limit}\n" + "".join(
        " ".join(map(str, [len(row)] + row)) + "\n" for row in rows
    )


def replay(w, d):
    k = len(w)
    pairs = [menu(t)[a] for t, a in enumerate(w[::-1], 1)]
    phases = unit_powers(k)
    x = reading(0, k, pairs, phases)[0]
    y = values(w, k + 1)
    for i in range(1 << k):
        v = reading(int(f"{i:0{k}b}"[::-1], 2), k, pairs, phases)[0]
        assert (v - x) % (1 << k) == 0 and ((v - x) >> k) % (2 << k) == int(y[i])
    v, r = reducible(y, d)
    assert v
    return [pairs, degree(y), r]


def driver(exe, trials):
    data = "".join(setup(*t) for t in trials)
    lines = check_output([exe], input=data, text=True).splitlines()
    result = []
    for d, k, cap in trials:
        exact = True
        stats = []
        for i in range(1, k + 1):
            a, b, N, h, stops, *w = map(int, lines.pop(0).split())
            assert (d, i) == (a, b) and N <= cap
            exact = exact and not stops
            q = replay(w, d) if w else []
            stats.append([i, N, h, stops, exact, w, q])
        result.append([d, k, cap, stats])
    return result


def build(path):
    exe = Path(path) / "tails"
    check_call(
        [
            "g++",
            "-std=c++17",
            "-Wall",
            "-Wextra",
            "-O3",
            "-march=native",
            Path(__file__).with_name("_marktails.cpp"),
            "-o",
            exe,
        ]
    )
    return exe


def run(times, inputs):
    with TemporaryDirectory() as h:
        return driver(
            build(h), [(1, 7, 50000), (2, 9, 100000), (3, 10, 250000), (4, 10, 10000)]
        )
