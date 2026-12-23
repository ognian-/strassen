"""PYTHONPATH=. python -B /path/to/closure.py"""

import json
from pathlib import Path

from _records import R

from composition.twentyeight.double import exchange, freeze

rows = json.loads(Path("artifacts/campaign44/lift.json").read_text())
cleared = json.loads((R / "contractions.json").read_text())


def explore(row, rec, limit):
    i, a, v, move, (_, _, terms) = row
    b, c = (a + 1) % 3, (a + 2) % 3
    block = [t[:] for t in terms[:-1]]
    for t in block:
        if t[a] & (v & -v):
            t[a] ^= v
    states = [freeze(block)]
    seen = set(states)
    tests = kept = internal = 0
    profile = set()
    for current in states:
        for (j, k, leg), new in exchange(current):
            if leg == a:
                tests += 1
                pair = current[k][b], current[j][c]
                profile.add(pair)
                if list(pair) in rec["hits"]:
                    kept += 1
            else:
                internal += 1
                y = freeze(new)
                if y not in seen:
                    states.append(y)
                    seen.add(y)
                    if len(seen) > limit:
                        return [i, a, len(seen), None]
    return [i, a, len(states), internal, tests, kept, sorted(profile)]


if __name__ == "__main__":
    print(
        json.dumps(
            [explore(q, x, 5000) for q, x in zip(rows, cleared["details"], strict=True)]
        )
    )
