"""Recover the extended Jones edit box with a unit-edit panel or one new value."""

from collections import Counter
from itertools import combinations, product

import numpy as np
import sympy as sp

from .. import jones_degree as jd
from ..fiftythree.atlas import memory, program
from ..liv_pilot.edits import base, read
from ._boxes import AXES, DELTA, NAMES, SIZE, arrays, codes, merge, single


def cubic_gate(k=2, two=False):
    a, u, c, d = jd.a, jd.u, jd.c, jd.d
    Z, W, V = sp.symbols("Z W V")
    gates = {Z: u * (u - 1) ** 2 + k * c + d}
    encoded = Z - k * c - d
    if two:
        gates = {Z: u * (u - 1) ** 2 + c, W: u * (u - 1) ** 2 + d}
        encoded = Z - c
    f = list(jd.ORIGINAL)
    e = (a + u**4 - a * u**2) ** 2 - 1
    small = sp.collect(sp.rem(e, u * (u - 1) ** 2 - V, u), u)
    f[10] = small.xreplace({V: encoded}) * jd.T0**2 + 1 - (jd.x + c * u) ** 2
    assert jd.total_degree(small) == 4
    assert max(map(jd.total_degree, [*gates.values(), *f])) == 8
    assert sp.expand(f[10].xreplace(gates) - jd.ORIGINAL[10]) == 0
    return gates, f


def cover(k):
    X = range(32 + k)
    Y = range(2 + k)
    P = {(c, d) for c, d in product(X, Y) if max(0, c - 31) + max(0, d - 1) <= k}

    def z(i, j):
        return i * (k + 2) + j

    assert len(P) == 32 * (k + 2) + (k * k + 3 * k) // 2
    cap = max(z(*p) for p in P)
    assert cap == (31 + k) * (2 + k) + 1 and len(P) == len({z(*p) for p in P})
    for p in P:
        assert divmod(z(*p), k + 2) == p
    # Legal shrinking for the fixed-width encoding.
    fork = sorted([p for p in P if p[1] == k + 1])
    return [k, len(P), (len(P) - 1).bit_length(), cap, cap.bit_length(), len(fork)]


def matrix(values):
    return np.stack([np.broadcast_to(z, (SIZE,)) for z in values], axis=1)


def probes():
    g = arrays()
    B = matrix(read(g))
    rank = codes(B)
    tables = {}
    for op in NAMES:
        s, t = DELTA[op]
        update = g | {s: g[s] + t}
        ok = np.broadcast_to(update[s] >= 0, (SIZE,))
        val = matrix(read(update))
        # A separate flag avoids identifying an illegal word with a legal zero.
        raw = codes(np.column_stack((ok, np.where(ok[:, None], val, 0))))
        tables[op] = merge(rank, raw)
    sizes = {op: int(v.max()) + 1 for op, v in tables.items()}
    useful = [k for k in tables if sizes[k] > int(rank.max()) + 1]
    fits = []
    for a, b in combinations(useful, 2):
        if merge(tables[a], tables[b]).max() == SIZE - 1:
            fits.append([a, b])
    assert fits == [["a-", "u+"], ["a+", "u+"], ["d-", "u+"]]
    # The current vector determines five input values and leaves c and/or d.
    q3, q5, q6, q7, q8, q11 = [B[:, i - 1] for i in [3, 5, 6, 7, 8, 11]]
    n = ((q3 + 288) // 32) ** 0.5 - 1
    h = (q5 - 1) // (32**3 * 34)
    a = h**0.5 - 1
    u = (1 - q7) ** 0.5
    y = 3 + n - q8
    x = ((a * a - 1) * y * y + 1 - q6) ** 0.5
    assert all(
        np.array_equal(g[s], v) for s, v in zip("anuxy", [a, n, u, x, y], strict=True)
    )
    m = Counter(Counter(map(int, rank)).values())
    assert m == {2: 2592, 32: 108, 64: 27}
    # All settings satisfy Q5>0. Reconstruct both c and d by actual probes.
    assert min(q5) > 0
    costs = Counter()
    for i in range(SIZE):
        state = single(g, i)
        ca = state["c"]
        up = read(state | {"u": state["u"] + 1})[10]
        if state["u"] == 0:
            assert 1 - up == (state["x"] + ca) ** 2
            if state["a"] == 1:
                h = read(state | {"a": 2})[10]
                assert (
                    h - 1 + state["x"] ** 2
                    == 3 * (state["n"] + 4 * state["d"] * state["y"]) ** 2
                )
                costs[2] += 1
            else:
                costs[1] += 1
        else:
            assert 1 - q11[i] == (state["x"] + ca) ** 2
            assert (
                up - 1 + (state["x"] + 2 * ca) ** 2
                == ((16 - 3 * state["a"]) ** 2 - 1)
                * (state["n"] + 4 * state["d"] * state["y"]) ** 2
            )
            costs[1] += 1
        assert divmod(2 * ca + state["d"], 2) == (ca, state["d"])
    assert costs == {1: 8640, 2: 1728}
    return {
        "current": len(set(map(int, rank))),
        "class_sizes": sorted(m.items()),
        "one": sizes,
        "two": fits,
        "visits": sorted(costs.items()),
        "adaptive": sum(k * v for k, v in costs.items()),
    }


def run(times, inputs):
    z = []
    for k, two in [(2, False), (3, False), (4, False), (2, True)]:
        prog = cubic_gate(k, two)
        G, R, A = program(*prog)
        vals = G.run(arrays())
        assert np.array_equal(matrix([vals[j] for j in R]), matrix(read(arrays())))
        stats = []
        samples = base(31)
        for t in (samples, samples | {"u": 1, "d": 1}, samples | {"c": 33, "d": 3}):
            y = G.run(t)
            assert all(y[j] >= 0 for j in A) and tuple(y[j] for j in R) == read(t)
            stats.append([memory(G, R + A, t)[:3], [y[j] for j in A]])
        z.append([k, two, [str(x) for x in prog[0].values()], str(prog[1][10]), stats])
    p = probes()
    return {
        "axes": AXES,
        "probes": p,
        "gates": z,
        "rolling": [cover(k) for k in range(31)],
    }
