"""Two erasures, a signed obstruction at 30 and integer certificates at 31."""

import argparse
import ctypes
import json
import subprocess
from collections import Counter
from itertools import combinations_with_replacement
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from composition.sixty.instruments_freq import BLIND, COMMON, geometry, pivots, sparse
from composition.sixty.instruments_margin import grid
from composition.sixty.instruments_spread import extend

S = 1 << 55
PLAN = np.r_[BLIND, extend(COMMON)[14:25]]
assert np.array_equal(PLAN[:30], extend(BLIND))


def right(A):
    U, s, V = np.linalg.svd(A / float(S), full_matrices=True)
    k = len(s)
    inv = (V.T / s) @ U[:, :k].T
    return np.rint(inv * (1 << 18)).astype(np.int64, order="C"), U[:, k:]


def bad(F):
    mask = np.array([i - 1 for i in PLAN[:30] if i not in (53, 70)])
    _, _, V = np.linalg.svd(F[mask] / float(S))
    z = np.rint(V[-1] * (1 << 54)).astype(np.int64).tolist()
    exact = F.astype(object) @ np.array(z, dtype=object)
    err = 32 * sum(map(abs, z))
    den = sum(max(abs(x) - err, 0) ** 2 for x in exact)
    num = sum((abs(x) + err) ** 2 for x in exact[mask])
    assert den > num * (1 << 90)
    return {
        "pair": ["2_4/1/1", "2_4/4/1"],
        "removed": [53, 70],
        "witness": z,
        "numerator": num,
        "denominator": den,
    }


def verify(lib):
    data = geometry()
    s = {k: sparse(h) for k, (x, h) in data.items()}
    T = grid()[(np.arange(1, 129)[:, None] * np.arange(144)) % 514]
    T[:, 0] = S
    assert all(abs(h).sum(axis=0).max() <= 16 for x, h in data.values())
    Z = {k: T @ h for k, (x, h) in data.items()}
    direct = Counter()
    first = Counter()
    i, j = np.tril_indices(31, -1)
    doubtful = np.zeros(len(i), dtype=np.int64)
    num = largest = 0
    worst = None
    for a, b in combinations_with_replacement(data, 2):
        select = pivots(s[a] + s[b])
        F = np.ascontiguousarray(np.hstack((Z[a], Z[b]))[:, select])
        k = len(select)
        assert sum((abs(x) + 32) ** 2 for x in F.ravel().tolist()) < (S * 384) ** 2
        if [a, b] == ["2_4/1/1", "2_4/4/1"]:
            obstruction = bad(F)
        B = np.ascontiguousarray(F[PLAN - 1])
        R, V = right(B)
        Q = np.rint(V * (1 << 53)).astype(np.int64, order="C")
        code = lib.flag(k, B, R, Q, doubtful)
        assert code >= 0, (a, b, code)
        first[code] += 1
        for p in np.flatnonzero(doubtful):
            M = np.ascontiguousarray(np.delete(B, [i[p], j[p]], axis=0))
            A, _ = right(M)
            h = lib.direct(29, k, M, A)
            assert h >= 0, (a, b, i[p], j[p])
            if h > largest:
                largest = h
                worst = [a, b, int(PLAN[i[p]]), int(PLAN[j[p]])]
            direct[h] += 1
        num += 1
    assert num == 595 and len(i) == 465
    return {
        "sequence": PLAN.tolist(),
        "comparisons": num * len(i),
        "full": dict(first),
        "direct": dict(direct),
        "hardest": worst,
        "floor": 45,
        "failure": obstruction,
    }


def run():
    with TemporaryDirectory() as work:
        obj = Path(work) / "bounds.so"
        subprocess.run(
            [
                "g++",
                "-O3",
                "-std=c++17",
                "-fPIC",
                "-shared",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(obj),
            ],
            check=True,
        )
        lib = ctypes.CDLL(str(obj))
        arr = np.ctypeslib.ndpointer(np.int64, flags="C_CONTIGUOUS")
        lib.flag.argtypes = [ctypes.c_int, arr, arr, arr, arr]
        lib.direct.argtypes = [ctypes.c_int, ctypes.c_int, arr, arr]
        return verify(lib)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, separators=(",", ":")) + "\n")
