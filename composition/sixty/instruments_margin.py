"""Dyadic error bounds for the original fourteen extended on the spread design."""

import argparse
import json
import subprocess
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations_with_replacement
from math import factorial
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from .instruments_freq import COMMON, geometry, pivots, sparse
from .instruments_spread import extend


def grid():
    def atan(t, k):
        return sum(Q((-1) ** i, (2 * i + 1) * t ** (2 * i + 1)) for i in range(k))

    unit = 2**80
    pi0 = 16 * atan(5, 22) - 4 * atan(239, 7)
    assert abs(pi0 - (16 * atan(5, 23) - 4 * atan(239, 8))) < Q(1, unit)
    S = 1 << 55
    assert (Q(4, unit) + Q(2**33, factorial(32))) * S < 1
    C = []
    for h in range(129):
        v = (pi0 * unit * h) // 257
        assert 0 <= v <= 2 * unit
        # Exact polynomial at v / unit.
        denom = factorial(30)
        t = sum(
            (-1) ** j
            * v ** (2 * j)
            * unit ** (30 - 2 * j)
            * (denom // factorial(2 * j))
            for j in range(16)
        )
        C.append((2 * S * t) // (denom * unit**30))
    c = C + [-v for v in C[::-1]]
    assert len(c) == 258
    return np.array(c + c[-2:0:-1], dtype=np.int64)


def serialize(data, plan):
    z = grid()[(plan[:, None] * np.arange(144)) % 514]
    z[:, 0] = 1 << 55
    C = {k: sparse(h) for k, (_, h) in data.items()}
    for _, h in data.values():
        assert abs(h).sum(axis=0).max() <= 16
    B = {k: z @ H for k, (_, H) in data.items()}
    rows = []
    for a, b in combinations_with_replacement(data, 2):
        select = pivots(C[a] + C[b])
        X = np.hstack((B[a], B[b]))[:, select]
        # SVD only proposes approximate witnesses.
        U, s, V = np.linalg.svd(X / float(1 << 55), full_matrices=True)
        k = len(select)
        inv = (V.T / s) @ U[:, :k].T
        Q0 = U[:, k:]

        def fmt(Y):
            return " ".join(map(str, Y.ravel().tolist()))

        rows.extend(
            [
                str(k),
                fmt(X),
                fmt(np.rint(inv * (1 << 28)).astype(np.int64)),
                fmt(np.rint(Q0 * (1 << 53)).astype(np.int64)),
            ]
        )
    return "\n".join(rows) + "\n"


def run():
    data = geometry()
    plan = extend(COMMON)
    body = serialize(data, plan)
    with TemporaryDirectory() as work:
        exe = Path(work) / "margin"
        subprocess.run(
            [
                "g++",
                "-O3",
                "-std=c++17",
                str(Path(__file__).with_name("instruments_margin.cpp")),
                "-o",
                str(exe),
            ],
            check=True,
        )
        ans = subprocess.run(
            [str(exe)], text=True, capture_output=True, input=body, check=False
        )
        assert ans.returncode == 0, ans.stderr
    rows = [list(map(int, s.split())) for s in ans.stdout.strip().splitlines()]
    assert len(rows) == 595
    totals = [h + q + 15 for h, q in rows]
    top = max(totals)
    return {
        "plan": plan.tolist(),
        "losses": 435,
        "pairs": 595,
        "exponents": sorted(Counter(totals).items()),
        "largest": top,
        "worst": [
            [a, b, h, q]
            for (a, b), [h, q] in zip(
                combinations_with_replacement(data, 2), rows, strict=True
            )
            if h + q + 15 == top
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.parse_args().out.write_text(
        json.dumps(run(), sort_keys=True, indent=2) + "\n"
    )
