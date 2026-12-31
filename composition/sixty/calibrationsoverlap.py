"""Propagate the connected ten-row read obstruction across actual receiver lists."""

import argparse
import json
from collections import Counter
from itertools import combinations
from pathlib import Path

from ..fiftynine.ninetransfer import control, mask, panel
from ..fiftysix.threebanks import worlds


def witness(demands, start):
    # Maximal lists suffice for every foreign-letter implication.
    I = mask(range(9, 25))
    known = [start, I ^ start]
    active = [{start}, {I ^ start}]
    initial = []
    for a in range(2):
        v = (start, I ^ start)[a]
        for x in demands:
            if x & v == v:
                known[1 - a] |= x ^ v

    # Compute simultaneous LIX closure without substituting new columns.
    def fail():
        return bool(known[0] & known[1]) or any(
            (x & k).bit_count() > 8 for x in demands for k in known
        )

    if fail():
        return [0]
    for j in range(1, 8):
        u = 1 << (j + 8)
        a = int(not start & u)
        known[a] |= u << 16
        if fail():
            return [j]
        w = I << j
        for h in range(2):
            new = w & known[h]
            assert new.bit_count() == 8 and any(
                (new & t).bit_count() >= 7 for t in active[h]
            )
            active[h].add(new)
    initial = known.copy()
    for r in range(1, 33):
        previous = (known.copy(), list(map(len, active)))
        for x in demands:
            for a in range(2):
                new = x & known[a]
                if new.bit_count() != 8:
                    continue
                if new not in active[a]:
                    if not any((new & t).bit_count() >= 7 for t in active[a]):
                        continue
                    active[a].add(new)
                known[1 - a] |= x ^ new
        if fail():
            return [7 + r]
        if previous == (known, list(map(len, active))):
            return [-1, *known, *(len(C) for C in active), *initial]
    raise AssertionError


def run():
    T = set(worlds()[1])
    assert len(T) == 703
    panel()
    I = mask(range(9, 25))
    group = sorted({mask(t) for t in T if len(t) >= 9})
    assert all(I << j in group for j in range(8))
    demands = tuple(u for u in group if not any(u != v and u & v == u for v in group))
    rows = []
    for rest in combinations(range(10, 25), 7):
        a = mask((9, *rest))
        rows.append([a, *witness(demands, a)])
    hist = Counter(z[1] for z in rows)
    assert hist[0] == 198 and len(rows) == 6435
    return {
        "hist": sorted(hist.items()),
        "supersets": demands,
        "records": rows,
        "control": control(T),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
