"""Replay all minimal supports, including all live-bit errors and all cap changes."""

from collections import Counter

from ..fortyseven.common import get
from ._armbook import Repairs
from ._armrestore import certify


def run(times, inputs):
    panel = get("armchoices", inputs)
    q = Repairs()
    assert q.addresses == list(map(tuple, panel["addresses"]))
    masks = [sum(1 << j for j in row) for row in panel["masks"]]
    fams = [tuple(masks[j] for j in row) for row in panel["families"]]
    steps = [[fams[j] for j in row] for row in panel["ladders"]]
    seen = set()
    counts = Counter()
    targets = {}
    secondary = q.pack(a for a in q.addresses if a[0] == 4 and q.p.where[a][1] != 319)
    for I, vers in panel["sources"]:
        force, w, Y, live = q.source(I)
        for e, p, f in vers:
            assert e < 0 or live >> e & 1
            W = Y if e < 0 else Y ^ (1 << e)
            used = set()
            for b, (P, F) in enumerate(zip(steps[p], steps[f], strict=True), 1010):
                if (P, F) not in seen:
                    # Every prefix support has a full witness, and every full
                    # support pays one of the recorded minimal prefix prices.
                    seen.add((P, F))
                    assert all(any(v & u == v for v in P) for u in F)
                    assert set(P) <= {z & q.prefix for z in F}
                counts["full"] += len(F)
                counts["prefix"] += len(P)
                for z in F:
                    if z in used:
                        continue
                    used.add(z)
                    assert not W & z
                    v = z & secondary
                    j = force or (
                        q.p.where[q.addresses[(v & -v).bit_length() - 1]][1]
                        if v
                        else 243
                    )
                    assert targets.setdefault((j, w, W | z), b) == b
    return {
        "supports": sorted(counts.items()),
        "distinct": len(targets),
        "physical": certify(q, targets),
    }
