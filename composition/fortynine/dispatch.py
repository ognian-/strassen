"""Binary search on sealed row prefixes at budget nine."""

from ..fortyfive.dispatch import run as solve
from .common import old, past


def run(times, inputs):
    base = past(41, "dispatch")[1][-1][-2][1][1]
    add = past(47, "dispatch")[0][-1][1]
    out = []
    for tags, n, _, _ in old("dispatch"):
        if n != 10:
            continue
        frozen = [
            next(t for t in (base if k != 16 else add) if t[0] == k) for k in tags
        ]
        lo, hi = 0, max(t[2] for t in past(32, "fold")["literal"])
        log = []
        while hi - lo > 1:
            h = (lo + hi) // 2
            z = solve(
                times, inputs, deviation=set(), installs=frozen, edits=9, seal_prefix=h
            )
            log.append([h, bool(z)])
            if z:
                lo = h
            else:
                hi = h
        witness = solve(
            times, inputs, deviation=set(), installs=frozen, edits=9, seal_prefix=lo
        )
        assert witness and not solve(
            times, inputs, deviation=set(), installs=frozen, edits=9, seal_prefix=hi
        )
        out.append([tags, hi, log, witness])
    return out
