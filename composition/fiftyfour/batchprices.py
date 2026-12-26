"""Exact price of buying extra evaluations under a batched issue constraint."""

import json
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftythree._loads import MASK, physical, table
from ..fiftytwo._torus import graph
from .common import old
from .tripleslots import audit, expand, stock

MINIMA = [
    [
        [8, 5, 5, 3, 3, 2, 2, 1, 1, 0],
        [8, 5, 5, 3, 3, 2, 1, 1, 0, 0],
        [8, 5, 5, 3, 2, 2, 1, 1, 0, 0],
    ],
    [
        [8, 8, 5, 5, 3, 2, 2, 1, 1, 0],
        [8, 8, 5, 5, 3, 3, 2, 1, 1, 0],
        [8, 8, 5, 5, 3, 2, 2, 1, 1, 0],
    ],
]


def challenge(exe, A, E, w, tests):
    assert A == [A[0]] * 4 + [A[4]] * 4 and list(MASK) == [768, 49, 3123]
    assert all(list(table(a)[0]) == [0, 2, 3, 4, 4, 3, 2, 0] for a in [A[0], A[4]])
    n = sum(map(len, A)) + 12
    data = [w, len(A[0]), *A[0], len(A[4]), *A[4], *(v for e in E for v in e)]
    for B, b in tests:
        r = (n + b) % w
        data.extend([B, b, w + r if r else 0])
    out = check_output([str(exe)], input=" ".join(map(str, data)) + "\n", text=True)
    stats = []
    for key, line in zip(tests, out.splitlines(), strict=True):
        g, B, b, r, ok, count, attempts, accepted, _, _ = map(int, line.split())
        assert (g, B, b, ok) == (w, *key, int(tests[key]))
        # Count only complete negative searches. An early success may
        # depend on the iteration order of an unordered map.
        stats.append([B, b, r, ok, [] if ok else [count, attempts, accepted]])
    return stats


def certificate(p, w, B, b, T, E, prior, seeds):
    k = 7 if b == 8 else B
    if (p, w, k) in seeds:
        paid, pi = seeds[p, w, k]
        slots = expand(T, 8, paid, E)
        W = sorted(m for m in slots for _ in slots[m])
        assert sorted(pi) == list(range(len(W)))
        order = [W[j] for j in pi]
        src = "new"
    elif not b and w == 3:
        paid = []
        pi = next(
            q
            for j, k, q in json.loads(
                Path(__file__).with_name("_triple_orders.json").read_text()
            )
            if (j, k) == (p, 1)
        )
        slots = expand(T, 8, paid, E)
        W = sorted(m for m in slots for _ in slots[m])
        order = [W[j] for j in pi]
        src = "triples"
    elif not b:
        paid = []
        _, _, _, order = next(r for r in prior["twice"]["upper"] if r[:2] == [p, 1])
        src = "pairs"
    else:
        _, _, cost, _, order = prior["exact"][p][B - w - 5]
        assert b == cost
        paid = [
            e
            for e, (i, j, c) in enumerate(E)
            if ((MASK[c] << (12 * i)) | (MASK[c] << (12 * j))) not in order
        ]
        src = "singles"
    assert len(paid) == b
    fees = audit(T, 8, paid, E, order, w)
    assert fees[2] <= B
    return [B, b, src, paid, fees]


def run(times, inputs):
    prev = old("barriers")
    sides, E = graph(1)
    assert [list(e) for e in E] == prev["graph"]
    seeds = {
        (p, w, B): (paid, pi)
        for p, w, B, paid, pi in json.loads(
            Path(__file__).with_name("_copy_orders.json").read_text()
        )
    }
    assert len(seeds) == 14
    combined = []
    with TemporaryDirectory() as d:
        src = Path(__file__).with_name("batchflow.cpp")
        exe = Path(d) / "flow"
        check_output(["g++", "-std=c++20", "-O3", str(src), "-o", str(exe)])
        for p in range(3):
            T = stock(sides, E, p)
            A = physical(sides, E, p)
            assert [list(a) for a in A] == prev["orders"][p][1]
            for w in [2, 3]:
                floor = MINIMA[w - 2][p]
                # Prior proof for width one, plus the no-copy thresholds
                # from LIII pairs and LIV triples. Test the highest still
                # disputed capacity at each fixed *exact* copy count.
                lower = {r[0] + 1: r[2] for r in prev["exact"][p]}
                assert lower[6] is None
                tests = {}
                upper = []
                for B, b in enumerate(floor, 7):
                    assert b >= lower.get(B, 0)
                    assert (b == 0) == (B >= 16 - int(w == 2 and p > 0))
                    upper.append(certificate(p, w, B, b, T, E, prev, seeds))
                for b in range(1, max(floor)):
                    open_caps = [
                        B for B, k in enumerate(floor, 7) if k > b >= lower.get(B, 0)
                    ]
                    if open_caps:
                        tests[max(open_caps), b] = False
                tests[7, 8] = True
                tests[
                    11 if w == 2 and p == 2 else 12 if w == 2 or p != 1 else 13, 2
                ] = True
                stats = challenge(exe, A, E, w, tests)
                combined.append(
                    {
                        "policy": p,
                        "width": w,
                        "upper": upper,
                        "proof": stats,
                        "price": floor,
                    }
                )
    return {"results": combined}
