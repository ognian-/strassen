"""LXV. Count rights retained by simultaneous delivery from two-loss stock."""

from collections import Counter
from itertools import combinations as choose

from ..sixty.calibrationskits import (
    P,
    names,
    signature,
)
from ..sixtyfour.calibrationsrows import certificates, old
from ..sixtyone.calibrationsrights import mask
from ._write import emit


def kits(C):
    P = {0}
    for V in sorted({r for _, _, r, _ in C}, key=int.bit_count):
        P = {
            s | mask(r)
            for s in P
            if (n := max(0, 2 - (s & V).bit_count())) + s.bit_count() <= 7
            for r in choose(names(V & ~s), n)
        }
    assert len(P) == 360
    return sorted(P)


def study(base, prior):
    A = prior["start"]
    choices = kits(certificates(A))
    _, single, _ = signature(A)
    rights = {
        tuple(p): mask(a[0])
        for (_, W, _), a in zip(base["leaves"], prior["rows"], strict=True)
        for p in W
    }
    assert sum(x.bit_count() for x in rights.values()) == 90
    stockproof = []
    for cap in (3377, 3611, 3612, 3613):
        slots = mask(i for i, v in enumerate(P) if v <= cap)
        losers = [
            (
                sum(1 << j for j, s in enumerate(choices) if not s & r & slots),
                pair,
                names(r & slots),
            )
            for pair, r in single.items()
        ]
        lost = 0
        cert = []
        while (a := max(losers, key=lambda z: (z[0] & ~lost).bit_count()))[0] & ~lost:
            lost |= a[0]
            cert.append(a[1:])
        stockproof.append([cap, len(choices) - lost.bit_count(), cert])
    print("screen", [(z[0], z[1], len(z[2])) for z in stockproof], flush=True)
    assert all(v == 0 and len(c) == 1 and c[0][0] == (4, 6) for p, v, c in stockproof)
    return [
        A,
        stockproof,
        names(rights[4, 7]),
        sorted(Counter(tuple(names(r & rights[4, 7])) for r in choices).items()),
        names(mask(i for i in range(len(P)) if any(r >> i & 1 for r in choices))),
    ]


def run():
    return [
        study(b, p)
        for b, p in zip(
            old(58, "calibrations_spares"), old(59, "cohort")["spares"], strict=True
        )
    ]


if __name__ == "__main__":
    emit(run)
