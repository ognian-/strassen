"""Directed acquisition on actual displacement classes and annular lag packets."""

import argparse
import json
from itertools import combinations
from pathlib import Path

import numpy as np

from composition.sixty.horizons_lags import populations, setup
from composition.sixty.instruments_return import CLASSES, U, probes, received, twoway

# The four short and one periodic certificates use only literal scalar addresses.
HIDDEN = (
    [59, 46, 73, 67],
    [59, 47, 46, 46, 73, 57, 67],
    [59, 59, 47, 46, 46, 46, 75, 43, 67, 67],
    [59, 59, 47, 46, 46, 46, 46, 73, 75, 43, 57, 67, 67],
)
CAL = [
    28,
    104,
    104,
    104,
    104,
    104,
    104,
    128,
    128,
    128,
    128,
    128,
    128,
    135,
    135,
    109,
    109,
    133,
    133,
    133,
    133,
    160,
    160,
    165,
    165,
    165,
    165,
    165,
    166,
    166,
    166,
    166,
    166,
    158,
    158,
    132,
    131,
    189,
    189,
    189,
    189,
    189,
    189,
    189,
    156,
    191,
    258,
    108,
    108,
    108,
    108,
    108,
    108,
    216,
    216,
    216,
    216,
    216,
    216,
    216,
    103,
    103,
    103,
    103,
]
DUAL = (
    [
        (9, 2),
        (34, 5),
        (35, 5),
        (52, 1),
        (53, 2),
        (78, 5),
        (79, 5),
        (84, 1),
        (116, 2),
        (143, 4),
        (156, 1),
        (175, 1),
        (181, 2),
        (211, 2),
        (220, 4),
        (224, 9),
        (225, 9),
        (228, 2),
        (229, 2),
    ],
    [(0, 1), (8, 1), (11, 2), (15, 1), (24, 1), (28, 1), (31, 2), (33, 4)],
)


def polygon():
    T = probes()
    base = twoway(T)["even"]["questions"]
    m = [next(j for j in T if T[j] == item) for item in base]
    word = [received(base, x) for x in CLASSES]
    pairs = {i ^ j for i, j in combinations(word, 2)}
    assert all(v.bit_count() % 2 == 0 for v in pairs)
    assert all((1 << i) + (1 << j) in pairs for i, j in combinations(range(9), 2))
    native = []
    for i, j in combinations(range(9), 2):
        v = m[i] ^ m[j]
        if min(v, v ^ U) in T:
            native.append((i, j))
    assert native == [(1, 2), (3, 4), (5, 6), (7, 8)]

    def score(E):
        return min(
            v.bit_count() + sum((((v >> i) ^ (v >> j)) & 1) for i, j in E)
            for v in pairs
        )

    path = native + [(2, 3), (6, 7)]
    stars = [(1, 2), (1, 3), (1, 4), (5, 6), (5, 7), (5, 8)]
    rosters = [path, path + [(1, 8), (4, 5)], stars, stars + [(1, 0)]]
    scores = [score(E) for E in rosters]
    assert scores == [3, 4, 3, 4]
    assert max(score(path + [e]) for e in combinations(range(9), 2)) == 3
    return {"base": base, "native": native, "choices": rosters, "distances": scores}


def lag(X, hidden):
    src, T, _, pairs, L, P, _, _ = setup(hidden, X)
    i, j = np.array(pairs).T
    # Compare both orientations of each mixed lag, retaining the ordered lengths.
    tick = np.arange(len(L) * 14)
    back = (tick // 14) * 14 + (-tick) % 14
    V = P.transpose(1, 0, 2).reshape(len(T), -1)
    D = V[i] != V[j]
    certificates = {}
    for mode, cross, Q in [
        ("direct", pairs, D),
        ("reverse", pairs, D[:, back]),
        (
            "hidden",
            pairs + pairs + [(a, b) for a, b in pairs for _ in range(2)],
            np.vstack(
                [
                    D,
                    D[:, back],
                    np.stack(
                        (V[i] != V[j][:, back], V[i][:, back] != V[j]), axis=1
                    ).reshape(-1, len(tick)),
                ]
            ),
        ),
    ]:
        C = np.cumsum(Q, axis=1)
        out = []
        for d in range(1, 5):
            if C[:, -1].min() < d:
                t = int(C[:, -1].argmin())
                out.append(
                    {
                        "last": None,
                        "tie": [T[u] for u in cross[t]],
                        "available": int(C[t, -1]),
                    }
                )
                continue
            r = int(np.argmax(C.min(axis=0) >= d))
            t = int(C[:, r - 1].argmin())
            assert C[t, r - 1] == d - 1
            U0 = Q[:, : r + 1]
            forced = U0[U0.sum(axis=1) == d].any(axis=0)
            a, b = cross[t]
            out.append(
                {
                    "last": r,
                    "labels": [*L[r // 14], r % 14],
                    "source": [src[T[a]], src[T[b]]],
                    "pair": [T[a], T[b]],
                    "forced": np.flatnonzero(forced).tolist(),
                    "cross": t >= 2 * len(pairs),
                }
            )
        certificates[mode] = out
    # Minimize freely addressable scalar reports with repeated purchase allowed.
    v = np.zeros(len(pairs), dtype=int)
    for k, t in DUAL[hidden]:
        v[k] = t
    b = int((v @ D).max())
    schedules = HIDDEN if hidden else [CAL]
    values = []
    for rows in schedules:
        d = int(D[:, rows].sum(axis=1).min())
        assert len(rows) == (d * int(v.sum()) + b - 1) // b
        values.append([d, len(rows), rows])
    answer = {
        "prefixes": certificates,
        "dual": [int(v.sum()), b, DUAL[hidden]],
        "attain": values,
    }
    return answer


def run():
    x = populations()
    return {"polygons": polygon(), "marked": lag(x, False), "unmarked": lag(x, True)}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, separators=(",", ":")) + "\n")
