"""Directed receipt readings on scripts with a bounded veto."""

import argparse
import json
from pathlib import Path


def emit(run):
    p = argparse.ArgumentParser(description=run.__doc__)
    p.add_argument("--out", type=Path, required=True)
    arg = p.parse_args()
    arg.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")


def lanes(n):
    from ..fiftyseven import horizons_purchases as receipt

    matrix = receipt.increments(n, 1).tolist()

    def reply(a, b, q):
        scores = {
            i: a * row[0] + b * row[1]
            for i, row in enumerate(matrix)
            if i.bit_count() <= q
        }
        return [i for i, s in scores.items() if s == max(scores.values())]

    first = reply(1, 0, 1)
    final = [reply(2, 0, q) for q in (1, 2)]
    assert first == [1] and final == [[1], [1, 3, 5]]
    # Split disclosed. A fixed channel sees no difference in the other lane.
    flags = []
    for c0 in (0, 1):
        for c1 in (0, 1):
            reports = {}
            for lane, ch in enumerate((c0, c1)):
                for q, word in enumerate(final, 1):
                    reports.setdefault((lane, q if lane == ch else 0), set()).add(
                        tuple(word)
                    )
            flags.append(
                [
                    c0,
                    c1,
                    all(len(r) == 1 for r in reports.values()),
                    all(len({min(w) for w in r}) == 1 for r in reports.values()),
                ]
            )
    path = []
    for j in (1, 2, 4, 8):
        a, b = (n - 1) * j, n * j
        row = [reply(a, b - 1, 1), reply(a, b, 1), reply(a, b + 1, 1), reply(a, b, 2)]
        assert row == [[1], [1, 2], [2], [3]]
        path.append([j, *row])
    # At the Nth receipt a once-only open exit changes the answer.
    # Banning the sole exit at the initial split leaves only the A-loop.
    return {
        "scale": n,
        "gates": flags,
        "crossovers": path,
        "delayed": len({tuple(i + j >= n for j in range(n + 1)) for i in range(n + 1)}),
        "vetoed": [reply(0, 0, 0), first],
    }


def guard(t, n):
    """Finite control for a decrementation forced by a zero test."""
    x = t
    path = []
    for _ in range(t + 1):
        chosen = int(x > 0)
        feasible = []
        for edge in (0, 1):
            # Two copies per kind remain indistinguishable after any one veto.
            tags = [int(edge != chosen) * tag for tag in (0, 0, 1, 1)]
            feasible.append(
                any(len(set(tags[:i] + tags[i + 1 :])) == 1 for i in range(4))
            )
        assert feasible == [not chosen, bool(chosen)]
        path.append([x, chosen, int(len(path) >= n)])
        if not chosen:
            break
        x -= 1
    return path


def run():
    return {
        "lanes": [lanes(n) for n in (2, 3, 9, 21, 100)],
        "veto_tests": [guard(7, n) for n in (3, 7, 8)],
    }


if __name__ == "__main__":
    emit(run)
