"""Install two earlier arms, then limit prefix changes across both."""

from ..fortyfive.dispatch import run as solve
from .common import past


def run(times, inputs):
    old = past(41, "dispatch")[1][-1][-2][1][1]
    out = []
    for tags in [(64,), (4, 64), (64, 4)]:
        frozen = [next(t for t in old if t[0] == k) for k in tags]
        for n in range(9):
            z = solve(times, inputs, deviation=set(), installs=frozen, edits=n)
            if z:
                changes = []
                for k, _, r in frozen:
                    s = next(row[2] for row in z[1] if row[0] == k)
                    changes.extend(
                        [k, i, j] for i, j in set(map(tuple, r)) ^ set(s) if i < 233
                    )
                assert len(changes) == n
                out.append([tags, n, sorted(changes), z])
                break
        else:
            out.append([tags, None])
    return out
