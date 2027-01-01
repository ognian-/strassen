"""Minimum reassigned requests in the paid four-by-four game, ignoring their new homes."""

import argparse
import json
from functools import cache
from itertools import combinations
from pathlib import Path

from composition.sixty.seatcode import MASKS, Board


def run():
    b = Board()
    seats = []
    for i in range(16):
        held = [t for t in MASKS if b.first[t] == i]
        out = []
        for c, h in enumerate(b.active):
            C = []
            for leg in b.legs[c]:

                def removed(m, held=held, h=h):
                    return sum(1 for t in held if b.free[h][t] and t & ~m)

                C.append(min(removed(m) for m in leg))
            out.append(C)
        q = b.allowed(held)
        assert all(
            sum(1 << j for j, z in enumerate(a) if z == 0) == x
            for x, a in zip(q, out, strict=True)
        )
        seats.append(out)
    P = []
    for n in (3, 4, 5):
        for g in combinations(range(16), n):
            costs = []
            exceptions = []
            for c in range(6):
                m = [tuple(seats[i][c][j] for i in g) for j in range(3)]
                costs.append(min(map(sum, m)))
                exceptions.append(min(sum(z) - max(z) for z in m))
            hard = max(costs)
            easy = min(
                max([*costs[:k], exceptions[k], *costs[k + 1 :]]) for k in (0, 1)
            )
            if easy <= 16 and (n == 4 or hard <= 16):
                P.append((sum(1 << j for j in g), hard, easy))
    byindex = [[p for p in P if p[0] >> j & 1] for j in range(16)]

    @cache
    def solve(rest, groups, replace, write):
        if not groups:
            return (0, []) if not rest else (17, [])
        if not rest:
            return (17, [])
        val = 17, []
        for g, c, d in byindex[(rest & -rest).bit_length() - 1]:
            w = max(0, g.bit_count() - 4)
            if g & ~rest or write < w:
                continue
            for r in range(replace + 1):
                y = d if r else c
                if y >= val[0]:
                    continue
                a, t = solve(rest ^ g, groups - 1, replace - r, write - w)
                if y + a < val[0]:
                    val = (y + a, [[g, y, r], *t])
        return val

    outcomes = [solve(65535, 4, 1, 0), solve(65535, 4, 0, 1)]
    return {"lower": outcomes, "lost_by_seat": seats, "small": len(P)}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
