"""Price fixed and adaptive calibration after the two joined functions coincide."""

import json
from functools import cache
from itertools import combinations, product
from pathlib import Path

from ._write import emit
from .waves_product import run as marks


def run():
    frames = json.loads(Path("artifacts/campaign61/waves_exact.json").read_text())[
        "groups"
    ][0][:8]
    panel = {}
    for i in range(243):
        mask = sum(1 << j for j, z in enumerate(frames) if max(z["codes"][i]) == "1")
        if mask < 255:
            panel.setdefault(mask, i)
    assert len(panel) == 6 and [v for v in panel if v.bit_count() == 4] == [101]
    A, B = marks()["cuts"]
    moves = {"A": A, "B": B}
    start = tuple(range(8))

    def turn(seats, a):
        return tuple(moves[a][j] for j in seats)

    def read(w):
        s = start
        out = []
        for a in ("", *w):
            if a:
                s = turn(s, a)
            out.append(s)
        return out

    def fixed(n, m):
        for w in product("AB", repeat=m):
            seen = {}
            for t, order in enumerate(read(w)):
                for p, i in panel.items():
                    if n == 3 and i:
                        continue
                    yes = sum(((p >> j) & 1) << z for z, j in enumerate(order))
                    seen.setdefault(min(yes, 255 ^ yes), (t, i))
            for masks in combinations(seen, n):
                if len({tuple((p >> k) & 1 for p in masks) for k in range(8)}) == 8:
                    return ["".join(w), sorted(seen[p] for p in masks)]
        return []

    def best(n):
        for m in range(10):
            if v := fixed(n, m):
                return v
        raise AssertionError

    @cache
    def adaptive(S, k, m):
        if S.bit_count() == 1:
            return [S.bit_length() - 1]
        if S.bit_count() > 2**k:
            return []
        for p, i in panel.items():
            a, b = S & p, S & ~p
            if (
                a
                and b
                and (yes := adaptive(a, k - 1, m))
                and (no := adaptive(b, k - 1, m))
            ):
                return [i, yes, no]
        if m:
            for a, pos in moves.items():
                target = sum(1 << v for j, v in enumerate(pos) if S >> j & 1)
                if z := adaptive(target, k, m - 1):
                    return [a, z]
        return []

    def variable(n):
        for m in range(10):
            if v := adaptive(255, n, m):
                return [m, v]
        raise AssertionError

    return {
        "menu": sorted(panel.items()),
        "fixed": [best(n) for n in (3, 4, 5)],
        "adaptive": variable(3),
    }


if __name__ == "__main__":
    emit(run)
