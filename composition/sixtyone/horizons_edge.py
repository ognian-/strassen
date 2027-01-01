"""A single physical slot through all scalar and alternating budgets at edge 3."""

from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from subprocess import run as invoke
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftynine._pivotrows import rank
from .horizons import emit
from .horizons_meta import base, script, state, target


def menus():
    args = script(3).splitlines()
    for i in range(1, 16):
        args.append(
            " ".join(
                map(str, [3, i - 1, 1, 1, *[base.scalar(i)[1 << j] for j in range(4)]])
            )
        )
    for i in range(1, 16):
        q = base.skew(i)
        args.append(
            " ".join(
                map(str, [3, i + 14, 3, 3, *[r for j in range(4) for r in q[1 << j]]])
            )
        )
    args.append("3 -1 0 0")
    labels = defaultdict(list)
    full = np.array([base.scalar(i)[1:] for i in range(1, 16)], int)
    for leaves, z in base.allocation(3, 2):
        labels[leaves].append(z)
    for leaves, counts in labels.items():
        samples = np.array(counts, dtype=int)
        W, H = base.probes(3, leaves)
        compare = np.hstack(
            [
                samples @ full.T - [v[2] for v in W.values()],
                2 * (18 - samples) - [v[1] for v in H.values()],
            ]
        )
        ok = np.flatnonzero(compare.min(1) >= 0)
        args.append(str(len(ok)))
        theta = [leaves.count(i) for i in range(4)]
        labels[leaves] = [counts[i] for i in ok]
        for i in ok:
            z = counts[i]
            w = target(3, theta, 3, z)
            m = sum(1 << j for j, t in enumerate(z, 1) if t)
            args.append(" ".join(map(str, [w % (1 << 64), w >> 64, m, *compare[i]])))
        pos = []
        for t in product(range(5), repeat=4):
            if all((0, 1, 1, 1, 2)[x] <= n for x, n in zip(t, theta, strict=True)):
                pos.append(sum(y * 5**j for j, y in enumerate(t)))
        args.append(" ".join(map(str, [len(pos), *pos])))
    return labels, "\n".join(args) + "\n"


def literal(leaves, example, z):
    from ..sixty.horizons_subtract import visible

    s, m, counts, _key, u, v = state(example)

    def padded(x):
        j = 4 + 2 * m
        w = x & ((1 << j) - 1)
        for i, t in enumerate(leaves, 10):
            if counts[t]:
                w |= (x >> j & 1) << i
                counts[t] -= 1
                j += 1
        return w

    old = counts.copy()
    u = padded(u)
    counts = old
    v = padded(v)
    for k in base.old(58, "horizons")["pivots"]["3"]["probes"]:
        if k % 9 in (4, 5):
            assert visible(3, leaves, k)[2](s, u, v)
    W, H = base.probes(3, leaves)
    a, b = base.slack(3, leaves, z)
    for q, (l, r, d, L, R) in W.items():
        if not base.scalar(q)[s]:
            continue
        row, col = u & l, v & r
        p = base.solve(L, row)
        assert (
            a[q] >= 2
            or (a[q] == 1 and (p >= 0 or base.solve(R, col) >= 0))
            or (p >= 0 and base.solve(R, col) >= 0 and (p & col).bit_count() % 2)
        )
    for q, (L, d, P, Q, M) in H.items():
        if s == q:
            continue

        def dot(y, x, L=L):
            return sum((L[s][j] & y).bit_count() for j in range(3) if x >> j & 1) % 2

        image = [
            w
            ^ sum(
                dot(y, x) << i
                for i, (l, x) in enumerate(P)
                if u >> l & 1 and v >> h & 1
            )
            for w, (h, y) in zip(M, Q, strict=True)
        ]
        assert rank(image) <= d + b[q] - 2
    return [s, u, v]


def run():
    tables, data = menus()
    with TemporaryDirectory() as d:
        path = Path(d) / "edge"
        invoke(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(path),
            ],
            check=True,
        )
        stream = invoke(
            [str(path)], input=data, text=True, capture_output=True, check=True
        ).stdout
    votes = iter([list(map(int, l.split())) for l in stream.splitlines()])
    out = []
    for leaves, counts in tables.items():
        *e, h = next(votes)
        assert e[0] != 0
        test = literal(leaves, e, counts[h])
        sums = [0] * 3
        status = []
        ranks = Counter()
        for z in counts:
            a, b, r, ok = next(votes)
            assert a & ~b == 0
            sums[0] += not a
            sums[1] += not b
            sums[2] += ok and not b
            status.append([a, b, r, ok])
            if not b and ok:
                ranks.setdefault(r, z)
        out.append(
            {
                "leaves": leaves,
                "count": len(counts),
                "passing": sums,
                "example": [h, e, test, counts[h]],
                "ranks": ranks,
                "obstructions": status,
            }
        )
    assert next(votes, None) is None
    return out


if __name__ == "__main__":
    emit(run)
