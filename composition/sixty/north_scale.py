"""Period and precision checks for the all-strip commitment price."""

import argparse
import json
from itertools import product
from pathlib import Path

from ..fiftynine.ringshift import solve
from .north_long import node


def site(r, i, c):
    x = 1 + 4 * r * r + r * ((-3, -1, 0, 1, 3)[i] + 8 * (i < c))
    return (x, r**3 if i == 2 else 0)


def unit(r):
    i, j = (0, 1) if r % 5 == 2 else (1, 3)
    pair = (site(r, i, 0), site(r, j, 4))
    z, w = [(x - 1) // 5 % 5 for x, y in pair]
    assert z != w
    H = next((x for x, y in pair if (x - 1) % 25 == 0), None)
    u = next(
        u
        for u in range(1, 5)
        if 3 * u % 5 not in (z, w) and (H is None or (H - 1) // 25 % 5 != 4 * u * u % 5)
    )
    marker = 5 * u
    helper = marker if H is not None else 25
    A = site(marker, 2, 0)
    X = site(helper, 4, 0)
    # A and the helper are required in every setting. The two
    # zero variants of residue one cannot be co-located physically.
    for a, c in product(range(5), repeat=2):
        digits = (site(marker, 2, a), X, site(r, i, c), site(r, j, c))
        assert solve(digits, 8) >= 0
    Y = (A, X, *pair)
    assert solve(Y, 3) == 0 and solve(Y, 4) < 0
    return [r, i, j, z, w, marker, helper]


def valuation(k, r, i):
    a = site(r, i, 0)
    b = site(r, i, 4)
    assert b[0] - a[0] == 8 * r
    M = next(
        5 * u
        for u in range(1, 5)
        if all((t[0] - site(5 * u, 2, 0)[0]) % 625 for t in (a, b))
    )
    A = site(M, 2, 0)
    for c, X in product((0, 4), (a, b)):
        assert solve((site(M, 2, c), X), 3 * k + 4) >= 0
    D = (A, a, b)
    lo = solve(D, k + 1)
    assert lo >= 0 and solve(D, k + 2) < 0
    return [k, r, i, M, lo]


def run():
    assert all(
        node(r, j, c) == site(r, j, c)
        for r in range(5, 30)
        for j, c in product(range(5), repeat=2)
    )
    return {
        "units": [unit(r) for r in range(5, 130) if r % 5 in (2, 4)],
        "second": [
            valuation(2, r, i) for r in range(25, 625, 25) if r % 125 for i in range(4)
        ],
        "deep": [
            valuation(k, u * 5**k, i)
            for k in (3, 4, 5, 8, 16, 32)
            for u, i in product(range(1, 5), range(4))
        ],
    }


if __name__ == "__main__":
    cmd = argparse.ArgumentParser()
    cmd.add_argument("--out", type=Path, required=True)
    file = cmd.parse_args().out
    file.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
