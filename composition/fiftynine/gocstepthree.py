"""Carry X304 to a later group to avoid both a cancellation and a fourth register."""

from collections import Counter

from ..fiftyseven.choicesbase import normalized, past
from .gocsteplifts import decode


def schedule():
    from ..fiftyseven.rightsets_rank import ORDER

    return ORDER[: ORDER.index(("x", 0, 4, 256))] + [
        ("x", 0, 32, 256),
        ("y", 1, 8, 64),
        ("p", 1, 12, 8),
        ("x", 0, 288, 16),
        ("y", 1, 8, 128),
        ("p", 1, 13, 0),
        ("x", 2, 16, 32),
        ("p", 2, 3, 18),
        ("s", 1, 2, 8),
        ("x", 2, 304, 128),
        ("p", 2, 14, 0),
        ("s", 1, 2, 128),
        ("y", 2, 1, 64),
        ("y", 2, 65, 128),
        ("p", 2, 10, 8),
        ("s", 1, 2, 65),
        ("x", 1, 4, 256),
        ("y", 2, 64, 256),
        ("p", 2, 11, 1),
        ("x", 0, 304, 260),
        ("x", 1, 52, 2),
        ("y", 2, 16, 32),
        ("p", 1, 5, 2),
        ("y", 2, 48, 128),
        ("p", 0, 4, 34),
        ("y", 2, 176, 256),
        ("x", 0, 4, 32),
        ("p", 0, 2, 32),
    ]


def run(times=None, inputs=None):
    W = [decode(v[1:]) for v in past(56, "sevenlabels")["packed"] if v[0] == 7][26]
    assert past(56, "sevenprice")["scores"][26][2] == 34
    cells = [None] * 3
    live = set()
    paid = Counter()
    pushed = [0] * 15
    trace = []
    for side, d, a, b in schedule():
        paid[side] += 1
        if side in ("x", "y"):
            assert all(q.bit_count() == 1 or (side, q) in cells for q in (a, b))
            cells[d] = (side, a ^ b)
        else:
            if side == "p":
                assert a not in live
                live.add(a)
                assert all(
                    q.bit_count() == 1 or (j, q) in cells
                    for j, q in zip(("x", "y"), W[a][:2], strict=True)
                )
                mask = 1 << a
            else:
                assert side == "s" and cells[d][0] == cells[a][0] == "p"
                mask = cells[d][1] ^ cells[a][1]
            cells[d] = ("p", mask)
            paid["push"] += b.bit_count()
            for j in range(15):
                if mask >> j & 1:
                    assert not pushed[j] & b and b & ~W[j][2] == 0
                    pushed[j] |= b
        trace.append(cells.copy())
    assert len(live) == 15 and pushed == [v[2] for v in W]
    bill = sum(paid.values()) - 15 - 8
    assert bill == 41
    return normalized(
        {"bill": bill, "fees": dict(paid), "moves": schedule(), "registers": trace}
    )
