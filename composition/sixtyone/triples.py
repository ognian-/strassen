"""LXI. Three disclosed erasures in the signed Jones installations."""

import subprocess
from collections import Counter
from functools import cache
from itertools import combinations
from math import gcd
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import sympy as sp

from composition.sixty.joint import (
    ADVANCED,
    FIRST,
    ROLES,
    STATES,
    dimensions,
    jones,
    section,
)

from ._write import emit

PANEL = [
    "o0267 7026 2016 6012 o2567 6527 2517 7512",
    "o0136 3016 1026 6012 o1346 1436 3467 6437",
]


def base(ws):
    return _base(tuple(ws))


@cache
def _base(ws):
    b = jones([w[1:] for w in ws])
    o = dimensions()
    l, v, _, _ = section(b, o[0, :])
    trade = [1 if w[0] == "+" else -1 for w in ws] + [-1, 1]
    measured = b.col_join(o[[0, -1], :])
    L = sp.Matrix(l).row_join(sp.zeros(70, 1))
    first = sp.Matrix([trade, v.tolist() + [0]])
    assert first * measured == sp.zeros(2, 70) and L * measured == sp.eye(70)
    return o, measured, L, first


def readings(words, o):
    return sp.Matrix.vstack(
        *[o[STATES.index(w[1:]), :] if w.startswith("o") else jones([w]) for w in words]
    )


def checks(ws, items):
    words = items.split()
    o, m, l, q = base(ws)
    a = readings(words, o)
    g = len(words)
    H = q.row_join(sp.zeros(2, g)).col_join((a * l).row_join(-sp.eye(g)))
    assert H * m.col_join(a) == sp.zeros(2 + g, 70)
    return [[int(t) for t in row] for row in H.tolist()], int(max(map(abs, l)))


def scan(H):
    n = len(H[0])
    cols = list(zip(*H, strict=True))
    dim = len(H)
    failures = []
    used = Counter()
    for i, j, k in combinations(range(n), 3):
        if i >= 72:
            used[0] += 1
            continue

        def reduce(z, i=i):
            return [
                x - y * z[0] * cols[i][0]
                for x, y in zip(z[1:], cols[i][1:], strict=True)
            ]

        u, v = reduce(cols[j]), reduce(cols[k])
        g = 0
        for cnt, (a, b) in enumerate(combinations(range(dim - 1), 2), 1):
            g = gcd(g, u[a] * v[b] - u[b] * v[a])
            if g == 1:
                break
        else:
            failures.append((i, j, k, g))
        used[cnt] += 1
    return failures, dict(sorted(used.items()))


def search(path, ws):
    # Old readings are annullable by the two rows of first.
    o, _, l, first = base(ws)
    groups = [[i for i in range(72) if first[1, i] % 2 == r] for r in range(2)]
    words = ["o" + w for w in STATES[1:-1]] + [
        w for w in ROLES if w not in [s[1:] for s in ws]
    ]
    items = np.array(o[1:-1, :].col_join(jones(words[68:])).tolist(), dtype=np.int64)
    sig = items @ (np.array(l.tolist(), dtype=np.int64) % 2) % 2

    def pack(row, grp):
        return sum(int(row[i]) << j for j, i in enumerate(grp))

    values = [[pack(row, g) for g in groups] for row in sig]
    assert len(set(map(tuple, values))) == 838
    s = list(map(len, groups))
    stream = " ".join(map(str, s)) + "\n" + "".join(f"{u} {v}\n" for u, v in values)
    line = subprocess.check_output([path], text=True, input=stream).splitlines()
    assert len(line) == 1 and line[0].startswith("stages ")
    totals = list(map(int, line[0].split()[1:]))
    assert len(totals) == 8 and totals[-1] == 0
    return {"widths": s, "stages": totals}


def revisit(H, ws, failures):
    """Test 910 possible postinstallations on every old obstruction."""
    o, _, l, _ = base(ws)
    words = ["o" + w for w in STATES] + ROLES
    r = np.array(o.col_join(jones(ROLES)).tolist(), dtype=np.int64) @ np.array(
        l.tolist(), dtype=np.int64
    )
    assert 561 * max(map(abs, l)) < 2**62
    h = np.array(H, dtype=np.int64)
    masks = np.ones(len(r), dtype=bool)
    for i, j, k, p in failures:
        assert p in [3, 5] and j < 72
        u, v, w = h[:, i] % p, h[:, j] % p, h[:, k] % p
        hits = [
            (a, b, c)
            for a in range(p)
            for b in range(p)
            for c in range(p)
            if (a or b or c) and not ((a * u + b * v + c * w) % p).any()
        ]
        assert len(hits) == p - 1
        a, b, c = hits[0]
        masks &= (a * r[:, i] + b * r[:, j] + (c * r[:, k] if k < 72 else 0)) % p != 0
    return [words[j] for j in np.flatnonzero(masks)]


def retire(H):
    """Every old address in a four-term binary dependence?"""
    cols = [
        sum((x & 1) << j for j, x in enumerate(col)) for col in zip(*H, strict=True)
    ]
    inv = {x: i for i, x in enumerate(cols)}
    witness = {}
    for i, j, k in combinations(range(len(cols)), 3):
        l = inv.get(cols[i] ^ cols[j] ^ cols[k], -1)
        if l > k:
            for a in (i, j, k, l):
                if a < 72:
                    witness.setdefault(a, [i, j, k, l])
    return witness


def verify(ws, items):
    from composition.sixty.upgrade import failure

    h, m = checks(ws, items)
    failures, _terms = scan(h)
    assert failures and all(g % 2 for i, j, k, g in failures)
    assert all(sum(x) % 2 == 0 for x in zip(*[row[:72] for row in h[2:]], strict=True))
    settings = revisit(h, ws, failures)
    pair = failure(h)
    hypothesis = items + " " + settings[0]
    h, m = checks(ws, hypothesis)
    bad, counts = scan(h)
    assert bool(bad) == bool(pair)
    if bad:
        assert len(bad) == 1 and bad[0] == (*pair[:2], 80, pair[2])
        hypothesis += " " + settings[1]
        h, m = checks(ws, hypothesis)
        later, counts = scan(h)
        assert not later
    peak = max(abs(u) for row in h for u in row)
    n = (len(h) - 1) * (len(h) - 2) // 2
    height = 2 * m + 256 * n * m * peak**4
    return {
        "binary": items,
        "failures": failures,
        "old_pair": pair,
        "candidates": settings,
        "one_later": bad,
        "final": hypothesis,
        "minor_tests": counts,
        "peak": peak,
        "section": m,
        "height": height,
        "retirement": retire(h),
        "checks": h,
    }


def run():
    data = {}
    with TemporaryDirectory() as tmp:
        binary = Path(tmp) / "old"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(binary),
            ],
            check=True,
        )
        for key, w, f in zip(
            ("first", "advanced"), (FIRST, ADVANCED), PANEL, strict=True
        ):
            data[key] = {"search": search(binary, w), "panels": verify(w, f)}
    return data


if __name__ == "__main__":
    emit(run)
