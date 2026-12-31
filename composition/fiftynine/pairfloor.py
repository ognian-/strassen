"""An exact binary exclusion, with the integer test on every shortest kit."""

from collections import Counter
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyfive import _oddminor as om
from ._binprices import Instrument
from ._binsecond import prices, relations


def prepare(B):
    n = B.n
    sp = sorted(set(range(len(B.U))) - set(B.physical))
    inv = om.inverse(B.U[B.physical[:n]], bits=2)
    S = np.pad(om.exact(B.U[B.physical[n:] + sp], inv) & 1, ((0, 0), (0, 3)))
    S[0, n] = S[1, n + 1] = 1
    xs = om.enc(S.T)
    counts = Counter(a % 4 for a in xs)
    floor = (max(counts.values()) - 1).bit_length()
    T = sorted(
        {(a ^ b) >> 2 for a, b in combinations(xs, 2) if a % 4 == b % 4},
        key=lambda x: (x.bit_count(), x),
    )
    assert T[0] > 0
    return sp, floor, T


def search(exe, m, bits, k):
    raw = [f"{m} {len(bits)} {k}"] + [f"{x % (1 << 64)} {x >> 64}" for x in bits]
    out = check_output([exe], input="\n".join(raw) + "\n", text=True).splitlines()
    runs = [list(map(int, t.split())) for t in out[:-1]]
    assert out[-1].startswith("count ")
    count, *nodes = map(int, out[-1].split()[1:])
    assert count == len(runs) == len({tuple(sorted(x)) for x in runs})
    for w in runs:
        assert len(w) == len(set(w)) == k
        t = sum(1 << j for j in w)
        assert all(t & b for b in bits)
    return nodes, runs


def compiled(path):
    exe = Path(path) / "bins"
    check_output(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-o",
            str(exe),
            str(Path(__file__).with_name("_binpairs.cpp")),
        ]
    )
    return exe


def costs(B, runs, sp):
    if not runs:
        return []
    v = relations(B, sp)
    results = []
    for kit in runs:
        X = [[a[0], a[1]] + [a[j + 2] for j in kit] for a in v]
        curves, errors = prices(X)
        results.append([[sp[j] for j in kit], [k for r, k, q in curves], errors])
    return results


def run(times=None, inputs=None):
    rows = []
    with TemporaryDirectory() as d:
        exe = compiled(d)
        for p in (6, 7):
            B = Instrument(p)
            sp, start, bits = prepare(B)
            assert start == p
            for k in (start, start + 1):
                nodes, runs = search(exe, len(sp), bits, k)
                assert not runs or k == 7 and p == 6
                rows.append([p, k, len(bits), nodes, costs(B, runs, sp)])
    return rows
