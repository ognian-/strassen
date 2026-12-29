"""The cyclic test after removing one measurement and installing two."""

from math import comb, gcd
from pathlib import Path
from subprocess import check_call, check_output

import gmpy2 as gm
import numpy as np

from ..fiftyfive import _oddminor as om
from ..fiftyfive import diagonalorders as old
from ..fiftyfour import _addresses as ad
from ..fortyseven.common import past
from ..lv_pilot import diagonals as dl


def native(root):
    exe = Path(root) / "puncture"
    check_call(
        [
            "g++",
            "-std=c++17",
            "-O3",
            "-Wall",
            "-Wextra",
            Path(__file__).with_suffix(".cpp"),
            "-lgmpxx",
            "-lgmp",
            "-o",
            exe,
        ]
    )
    return exe


def present(p):
    _, H, M = ad.panel(p)
    prior = past(56, "binpairs")[str(p)]["physical"]
    labels = prior["omitted"]
    forms = list(old.measured(p, dl.representatives(p), H, M, False))
    W = np.vstack([u for _, u in forms[: 2 + (p == 8)]])
    base = om.binary(W)[0]
    assert labels == sorted(set(range(len(W))) - set(base))
    d = prior["determinant"]
    assert d % 2
    return d, W, base, labels, prior["append_bin"]


def scaled(A, V, d):
    for den, words in om.lifted(A, V, d):
        assert d % den == 0
        yield [a * (d // den) for a in words]


def readings(p):
    d, W, base, extra, first = present(p)
    n = len(base)
    Q = list(scaled(W[base], np.vstack([np.eye(n, dtype=int), W[extra]]), d))
    y = Q[n + extra.index(first)]
    j = next(i for i, v in enumerate(y) if gcd(v, d) == 1)
    inv = pow(y[j], -1, d)
    t = [r[j] * inv % d for r in Q]
    assert all(
        all((a - v * b) % d == 0 for a, b in zip(row, y, strict=True))
        for row, v in zip(Q, t, strict=True)
    )
    return W, base, extra, Q, t, d


def screening(exe, n, Q, t, d):
    rows = [f"{n} {len(Q) - n} {d}"] + [
        " ".join(map(str, [z, *row])) for z, row in zip(t, Q, strict=True)
    ]
    lines = iter(
        check_output([exe], input=("\n".join(rows) + "\n").encode())
        .decode()
        .splitlines()
    )
    lower, ruled, ok, both, partial = map(int, next(lines).split())
    assert ok + ruled + lower == n * comb(len(Q) - n, 2)
    result = {
        "singular": lower,
        "nonunit": ruled,
        "admissible": ok,
        "neither_alone": both,
        "needs_second_test": partial,
    }
    for target in ["population", "catalogue"]:
        steps, completed, hi = map(int, next(lines).split())
        vals = [list(map(int, x.split())) for x in iter(lambda: next(lines), "end")]
        result[target] = {
            "evaluations": steps,
            "completed": completed,
            "upper": hi,
            "finalists": vals,
        }
    assert next(lines, None) is None
    return result


def normalized(Q, t, d, key):
    """Return all requested projections on a frame, in old catalogue order."""
    n = len(Q[0])
    H = [*Q, []]
    if len(key) == 1:
        u = key[0] + n
        z = pow(t[u], -1, d)
        for v, r in zip(t, Q, strict=True):
            yield v * z % d, r
        yield d, Q[u]
        return
    j, w, u = key
    w += n
    u += n
    a = Q[w][j]
    D = abs(a)
    A = Q[u][j]

    def cross(x, y):
        h, r = divmod(x * a - t[w] * y, d)
        assert not r
        return h

    g, P, _ = gm.gcdext(A, D)
    e, z, B = gm.gcdext(g, cross(t[u], A))
    assert e == 1
    P = int(P * z)
    B = int(B)
    for i, r in enumerate(H):
        row = r or [d * int(i == j) for i in range(n)]
        s = row[j]
        coeff = (P * s + B * cross(t[i] if r else 0, s)) % D
        transformed = [(a * x - s * y) // d for x, y in zip(row, Q[w], strict=True)]
        transformed[j] = s
        if a < 0:
            transformed = [-x for x in transformed]
        if i == u:
            assert coeff == 1 % D
            gvec = transformed
        yield coeff, transformed
    yield D, gvec


def solve(Q, t, d, key):
    """Keep the exact minimizers of both norms for all desired readouts."""
    terms = list(normalized(Q, t, d, key))
    D, g = terms.pop()
    r = max(D, *map(abs, g))
    s = D + sum(map(abs, g))
    assert gcd(*g, D) == 1
    for z, b in terms:
        options = []
        for x in [z, z - D]:
            v = [u - x * a for u, a in zip(b, g, strict=True)]
            assert all(y % D == 0 for y in v)
            v = [y // D for y in v] + [x]
            options.append((max(map(abs, v)), sum(map(abs, v)), v))
        # The distance to the next representative is at least D.
        # Also compare the lower bound in each norm independently.
        best = min(options)
        total = min(v[1] for v in options)
        assert r * D - max(map(abs, b)) > D * best[0]
        assert s * D - sum(map(abs, b)) > D * total
        yield (best[0], total, best[1]), best[2]
    yield (D, 0, 0), [-v for v in g] + [D]
