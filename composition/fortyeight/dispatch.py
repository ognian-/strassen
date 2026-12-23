"""Seal every row of each installed arm, then count necessary redirect edits."""

from ..fortyfive.dispatch import run as solve_installed
from ..fortyone.common import past


def run(times, inputs):
    old = past(41, "dispatch")[1][-1][-2][1][1]
    out = []
    from .common import old as previous

    independent = previous("dispatch")[0][-1][1]
    for tags in [(4, 64), (16,), (4, 16), (4, 64, 16)]:
        original = (
            old
            if tags == (4, 64)
            else [x for x in old if x[0] != 16] + [x for x in independent if x[0] == 16]
        )
        frozen = [next(t for t in original if t[0] == k) for k in tags]
        for n in range(13):
            z = solve_installed(
                times, inputs, deviation=set(), installs=frozen, edits=n, seal_all=True
            )
            if z:
                changes = []
                for k, _, r in frozen:
                    s = next(row[2] for row in z[1] if row[0] == k)
                    changes.extend([k, i, j] for i, j in set(map(tuple, r)) ^ set(s))
                assert len(changes) <= n
                out.append([tags, n, sorted(changes), z])
                break
        else:
            out.append([tags, None])
    return out
