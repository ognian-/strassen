"""Physical replacements with arbitrary request departures but retaining private rows."""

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
                    needed = [t for t in held if b.free[h][t] and t & ~m]
                    return (
                        len(needed)
                        if all(b.options[t].bit_count() > 1 for t in needed)
                        else 17
                    )

                C.append(min(removed(m) for m in leg))
            out.append(C)
        seats.append(out)
    P = []
    for g in combinations(range(16), 4):
        costs = []
        exceptions = []
        for c in range(6):
            m = [tuple(seats[i][c][j] for i in g) for j in range(3)]
            costs.append(min(map(sum, m)))
            exceptions.append(min(sum(z) - max(z) for z in m))
        hard = max(costs)
        easy = min(max([*costs[:k], exceptions[k], *costs[k + 1 :]]) for k in (0, 1))
        if easy <= 16:
            P.append((sum(1 << j for j in g), hard, easy))
    byindex = [[p for p in P if p[0] >> j & 1] for j in range(16)]

    @cache
    def solve(rest, replace):
        if not rest:
            return 0, []
        val = 17, []
        for g, c, d in byindex[(rest & -rest).bit_length() - 1]:
            if g & ~rest:
                continue
            for r in range(replace + 1):
                y = d if r else c
                if y >= val[0]:
                    continue
                a, t = solve(rest ^ g, replace - r)
                if y + a < val[0]:
                    val = (y + a, [[g, y, r], *t])
        return val

    return {"lower": solve(65535, 1), "lost_by_seat": seats, "small": len(P)}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
