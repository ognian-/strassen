"""One bit about the price is enough, even with no later disclosure."""

import argparse
import json
from functools import cache
from pathlib import Path

from ..fiftyseven.rightsets import read
from .movement_cohort import bits, cap, planner, records


@cache
def good(h, k, b):
    # The last five steps only. A 7 means uncharged for this entire subgame.
    if b < 0:
        return None
    if not k:
        return ()
    if any(bits(a) > u for a, u in h) or records(tuple(a for a, _ in h), k) > 1 << b:
        return None
    if k == len(h):
        return () if sum(bits(a) for a, _ in h) <= b else None
    for i in reversed(range(len(h))):
        p, q = h[i]
        r = h[:i] + h[i + 1 :]
        for m in range(p, 0, -1):
            t = tuple(sorted(r + (((p - m, q - 1),) if p > m else ())))
            if (
                bits(m) + 1 <= q
                and good(r, k - 1, b - 1 - bits(m)) is not None
                and good(t, k, b - 1) is not None
            ):
                return i, m
    return None


def run(x):
    _, d = planner(x["game"])

    def marked(board, mask):
        return tuple(sorted((a, q if mask >> i & 1 else 7) for a, q, i in board))

    def check(board, k, b, mask):
        return good(marked(board, mask), k, b) is not None

    # Bit and its complement represent the same signal. Fix position zero.
    sol = [i * 2 for i in range(1024)]
    bad = []
    hot = set()

    @cache
    def trace(h, k, b):
        action = good(h, k, b)
        assert action is not None
        if not action:
            return
        i, m = action
        hot.add((h, k, b, i, m))
        s, q = h[i]
        r = h[:i] + h[i + 1 :]
        trace(r, k - 1, b - 1 - bits(m))
        trace(tuple(sorted(r + (((s - m, q - 1),) if s > m else ()))), k, b - 1)

    @cache
    def traverse(u, k, b):
        if k == 0 or k == len(u):
            assert b >= 0
            if k:
                assert sum(bits(s) for s, _, _ in u) <= b and all(
                    bits(s) <= q for s, q, _ in u
                )
            return
        if b <= 5:
            trace(marked(u, 16), k, b)
            trace(marked(u, 2047 - 16), k, b)
            if check(u, k, b, 2047):
                return

            def ok(i):
                return check(u, k, b, i) and check(u, k, b, 2047 - i)

            sol[:] = [i for i in sol if ok(i)]
            alts = [j for _, _, j in u if ok(1 << j)]
            bad.append((u, k, b, alts))
            return
        board = tuple(8 * s + q for s, q, _ in u)
        i, m = d[board, k, b, b - 5]
        s, q, j = u[i]
        assert 0 < m <= s and 1 + bits(m) <= q
        v = u[:i] + u[i + 1 :]
        traverse(v, k - 1, b - 1 - bits(m))
        traverse(tuple(sorted(v + (((s - m, q - 1, j),) if m < s else ()))), k, b - 1)

    w = tuple(
        sorted((s, cap(s), i) for i, (_, s, _) in enumerate(x["archive"]["physical"]))
    )
    traverse(w, 6, 29)
    assert sol == [
        a
        for a in range(0, 2048, 2)
        if ((a >> 4) ^ (a >> 2)) & 1 and ((a >> 4) ^ (a >> 7)) & 1
    ]
    return {
        "signals": sol,
        "clashes": bad,
        "tree": sorted(hot),
        "visited": traverse.cache_info().currsize,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    a = p.parse_args()
    Path(a.out).write_text(
        json.dumps(
            run(read("movement_cohort2", 60)), sort_keys=True, separators=(",", ":")
        )
        + "\n"
    )
