"""Conditioning diagnostic for uniformly identifiable frequency panels."""

import argparse
import json
from itertools import combinations_with_replacement
from pathlib import Path

import numpy as np

from .instruments_freq import BLIND, COMMON, geometry, pivots, readings, sparse


def extend(start):
    a = list(start)
    sizes = [13, 17]
    for j in a:
        sizes[j % 2] -= 1
    while sum(sizes):
        choices = (j for j in range(1, 129) if sizes[j % 2] and j not in a)
        x = max(choices, key=lambda j: min(abs(j - w) for w in [0, *a, 129]))
        a.append(x)
        sizes[x % 2] -= 1
    return np.array(a)


def threshold(U, I):
    Q, R = np.linalg.qr(U[I - 1], mode="complete")
    k = U.shape[1]
    d = np.linalg.svd(R[:k], compute_uv=False)[-1]
    V = Q[:, k:]
    W = V @ V.T
    i, j = np.triu_indices(30, 1)
    a, b, c = W[i, i], W[j, j], W[i, j]
    high = (a + b + np.hypot(a - b, 2 * c)) / 2
    low = np.maximum((a * b - c * c) / high, 0)
    z = low.argmin()
    return float(d * np.sqrt(low[z])), float(d), int(i[z]), int(j[z])


def run():
    data = geometry()
    cols = {k: sparse(H) for k, (_, H) in data.items()}
    T = {k: readings(x) for k, (x, _) in data.items()}
    plan = [extend(s) for s in ([], COMMON, BLIND)]
    scores = [[] for _ in plan]
    for a, b in combinations_with_replacement(data, 2):
        k = len(pivots(cols[a] + cols[b]))
        U, s, _ = np.linalg.svd(np.hstack((T[a], T[b])), full_matrices=False)
        assert s[k - 1] > 1e-6
        for seq, out in zip(plan, scores, strict=True):
            z, d, i, j = threshold(U[:, :k], seq)
            out.append((z, d, i, j, a, b, k))
    records = []
    for seq, out in zip(plan, scores, strict=True):
        z, d, i, j, a, b, k = min(out)
        U, s, _ = np.linalg.svd(np.hstack((T[a], T[b])), full_matrices=False)
        check = np.linalg.svd(U[np.delete(seq, [i, j]) - 1, :k], compute_uv=False)[-1]
        records.append(
            {
                "plan": seq.tolist(),
                "min": z,
                "clean": d,
                "median": float(np.median([r[0] for r in out])),
                "remove": [int(seq[i]), int(seq[j])],
                "case": [a, b, k],
                "check": float(check),
            }
        )
    return records


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(
        json.dumps(run(), sort_keys=True, indent=2, allow_nan=False) + "\n"
    )
