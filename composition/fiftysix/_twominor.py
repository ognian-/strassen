"""Simultaneous changes of two physical rows. Odd determinants only."""

import json
import struct
from math import comb, gcd
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np
from scipy.sparse import csr_matrix

from ..fiftyfive import _oddminor as om
from ..fiftyfive.eightorders import schedule
from ..fiftyfour import _addresses as ad

MASK = (1 << 60) - 1
PRIOR = Path(__file__).resolve().parents[2] / "artifacts" / "campaign55"


def residues(A, V, d):
    """Compute |det A| V A^{-1} modulo 2^60."""
    b = om.adjugate_residues(A, d)
    n = len(A)
    m = 1 << 20
    delta = (
        om.exact(A, b & (m - 1))
        + (om.exact(A, b >> 20) << 20)
        - (d & MASK) * np.eye(n, dtype=np.int64)
    )
    assert n * int(abs(A).max()) < 1 << 20
    assert not np.any(delta % (m * m))
    # One more correction in a 20-digit block.
    low = (pow(d, -1, m) * (b & (m - 1))) & (m - 1)
    correction = om.exact(low, delta >> 40) & (m - 1)
    b = (b - (correction << 40)) & MASK
    Y = csr_matrix(V.astype(np.uint64)) @ b.astype(np.uint64)
    return Y & np.uint64(MASK)


def classify(Y, d):
    n, m = Y.shape
    header = struct.pack("=iiQ", n, m, d & MASK)
    with TemporaryDirectory() as loc:
        exe = Path(loc) / "pairs"
        check_call(
            [
                "g++",
                "-march=native",
                "-O3",
                "-std=c++20",
                "-Wall",
                "-Wextra",
                Path(__file__).with_suffix(".cpp"),
                "-o",
                exe,
            ]
        )
        lines = check_output(
            [exe], input=header + Y.astype("=u8").tobytes()
        ).splitlines()
    return {
        "size": [n, m],
        "exchanges": comb(n, 2) * comb(m, 2),
        "pass16": int(lines[-1]),
        "pass60": [list(map(int, r.split())) for r in lines[:-1]],
    }


def proof(A, V, w, d):
    h = om.size_bound(A)
    denominator, y = next(om.lifted(A, w[None, :], h))
    assert denominator == d and h < 2 * d
    k = min((abs(x), i) for i, x in enumerate(y) if x)[1]
    u = min((abs(x), i) for i, x in enumerate(y) if gcd(x, d) == 1)[1]
    peak = max(map(abs, y))
    return {
        "determinant": d,
        "append_min": [k, abs(y[k])],
        "coprime_min": [u, abs(y[u])],
        "append_max": peak,
        "append_zero": y.count(0),
        "all_pairs": classify(residues(A, V, d), d),
    }


def words(times, name):
    t = perf_counter()
    _, H, M = ad.panel(8)
    word = schedule(name)
    orders, W = ad.route(8, word)
    used = {min(w, 65535 - w) for w in W}
    assert len(used) == 1430
    rest = sorted(set(M[:6435]) - used)
    prior = json.loads((PRIOR / "eightorders.json").read_text())[name]
    step = prior["final_move"]
    extra = ad.permute(orders[-1], step)
    w = ad.observe(extra)[int(step, 16) % 8]
    assert w == prior["new_mask"]
    physical = ad.physical(8, [extra])
    times["basis"] = perf_counter() - t
    t = perf_counter()
    result = proof(H[W], H[rest], H[w], prior["minors"]["det_abs"])
    times["pairs"] = perf_counter() - t
    return {"route": name, "positive": physical, "extra": w, **result}
