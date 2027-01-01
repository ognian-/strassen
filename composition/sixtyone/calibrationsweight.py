"""LXI. Reprice the complete Pascal length graph inside every stock bound."""

from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations, pairwise
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import numpy as np

from test_composition59_sharedlengths import packwords, rankword

from .calibrations import old, save

T = (
    (1, 0),
    (64, 1),
    (32, 1),
    (24, 1),
    (16, 1),
    (8, 1),
    (4, 1),
    (2, 1),
    (1, 1),
    (1, 2),
    (0, 1),
)
V = 1 << 24


def split(k, t):
    b, w = T[k]
    x, y = divmod(int(t), V)
    if not b:
        return y, x
    assert (x - w * y) % b == 0
    return (x - w * y) // b, y


def compare(k, P):
    b, w = T[k]
    W = [p[0] * b + p[1] * w for p in P]
    low = max(Q(W[4] - z, i - 4) for i, z in enumerate(W) if i > 4)
    high = min(Q(W[4] - z, i - 4) for i, z in enumerate(W) if i < 4)
    return [str(max(Q(0), low) / (b or w)), str(high / (b or w))]


def dispatch(p, pairs):
    def flips(a):
        return sum(
            x != y
            for i, j in pairwise(a)
            for x, y in zip(pairs[p[i]], pairs[p[j]], strict=True)
        )

    return [flips(range(12)), flips(sorted(range(12), key=lambda j: j % 3))]


def run():
    base = old(59, "sharedlengths")
    pairs = list(combinations(base["widths"], 2))
    raw = old(54, "pascaldata")
    files = [
        np.frombuffer(bytes.fromhex(X), dtype="<i2").astype(np.int64).reshape(-1, 2)
        for _, _, n, X, _ in raw
    ]
    with TemporaryDirectory() as d:
        path = Path(d) / "w"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                "-o",
                path,
                Path(__file__).with_suffix(".cpp"),
            ]
        )

        def solve(show=None):
            data = [
                str(len(pairs)),
                *[f"{a} {b}" for a, b in pairs],
                str(int(show is not None)),
            ]
            for i, X in enumerate(files):
                if show is not None and not show[i]:
                    data.append("0")
                    continue
                data.extend([str(len(X)), " ".join(map(str, X.ravel().tolist()))])
                if show:
                    data.append(str(len(show[i])))
                    data.extend(f"{l} {k}" for l, k in sorted(show[i]))
            return check_output([path], text=True, input="\n".join(data) + "\n")

        d = solve()
        W = np.fromstring(d, sep=" ", dtype=np.int64)
        n = 12 * len(pairs) * len(T)
        grid = W[:n].reshape(12, len(pairs), len(T))
        baseline = grid[:, :, 0]
        np.testing.assert_array_equal(
            np.where(baseline == 1 << 60, -1, baseline // V).T, base["grid"]
        )
        results = []
        show = [set() for _ in range(12)]
        for k, M in enumerate(W[n:].reshape(len(T), 12, 13)):
            R = []
            for j, (w, *p) in enumerate(M.tolist()):
                assert len(set(p)) <= j + 1
                assert w == sum(int(grid[i, l, k]) for i, l in enumerate(p))
                B, Y = split(k, w)
                R.append([B, Y, len(set(p)), p, dispatch(p, pairs)])
                if j == 4 or (k == 2 and j in (3, 5)):
                    for i, l in enumerate(p):
                        show[i].add((l, k))
            if k == 0:
                assert [v[:2] for v in R[:11]] == old(60, "calibrationsties")["menus"][
                    2
                ][0]
            print(k, R[4][:3], compare(k, R), flush=True)
            results.append([T[k], R, compare(k, R)])
        physical = []
        digests = []
        rows = iter(solve(show).splitlines())
        for i, S in enumerate(show):
            for l, k in sorted(S):
                a, b = pairs[l]
                cost, *v = map(int, next(rows).split())
                assert grid[i, l, k] == cost
                blocks = [v[j : j + 5] for j in range(0, len(v), 5)]
                rank = rankword(blocks, a, b)
                blob, z, _ = packwords(files[i], a, b, blocks, rank[2])
                assert (len(blob), z + 1 + (rank[1] + 4) // 5) == split(k, cost)
                h = sha256(blob).hexdigest()
                digests.append([i, l, k, h])
                if k == 2:
                    physical.append([i, l, blocks, rank])
        assert next(rows, None) is None
    return {
        "fingerprint": sha256(grid.astype("<i8").tobytes()).hexdigest(),
        "plans": results,
        "physical": physical,
        "digests": digests,
    }


if __name__ == "__main__":
    save(run())
