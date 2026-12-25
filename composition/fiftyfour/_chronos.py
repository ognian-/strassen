"""The fixed trajectory and observation conventions shared across LIV."""

from functools import cache
from itertools import accumulate

from ..liv_pilot import chronology as pilot

D = 4096
H = 128
N = D - H + 1
WIDTHS = tuple(2**j for j in range(8))
OBJECTIVES = ("rule", "time", "exponent", "joint", "full")


@cache
def tape():
    return pilot.replay(2 * D)


def block(off):
    x, r, w, a = tape()
    return (
        x[off : off + D + 1],
        r[off : off + D + 1],
        w[off : off + D],
        a[off : off + D],
    )


def observations(w, a):
    # Packed injective alphabet, only for this sealed trajectory.
    assert max(a) * 14 + max(w) <= 255
    return dict(
        zip(
            OBJECTIVES,
            (
                bytes(w),
                bytes(map(bool, a)),
                bytes(a),
                bytes(14 * int(bool(x)) + m for m, x in zip(w, a)),
                bytes(14 * x + m for m, x in zip(w, a)),
            ),
            strict=True,
        )
    )


def work(r, w):
    # Read a register occurrence once per requirement, no short circuit or
    # sharing between different tested rules. Add each register write separately.
    rules = []
    for p, v in zip(r, w):
        reads = 0
        for need in pilot.NEEDS[:v]:
            reads += len(need)
            enabled = all(p[j] for j in need)
            if enabled:
                break
        assert enabled and need == pilot.NEEDS[v - 1]
        writes = sum(bool(d) for d in pilot.DELTA[v - 1])
        rules.append((v, reads, writes))
    tests, reads, writes = zip(*rules)
    return {
        name: list(accumulate(vec, initial=0))
        for name, vec in zip(("tests", "reads", "writes"), (tests, reads, writes))
    }


def word_split(seq, i, j):
    """First unequal answer, one-based. None means the common tape ran out."""
    return next(
        (d for d, (p, q) in enumerate(zip(seq[i:], seq[j:]), 1) if p != q), None
    )
