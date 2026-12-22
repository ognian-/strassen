"""One-sided quotients. The other factor does not need to be projected."""

from ..thirtyfour.ranks import close
from ..thirtythree.components import run as controls
from .common import past


def run(times, inputs):
    # For rank r, d basis terms and m total slots. Record the entire
    # dimension split including all complementary identity ranks.
    tables = []
    for n, ceiling in [(7, 1), (8, 2)]:
        for retained in range(1, n):
            r = n - retained
            for m in range(r, 17):
                floor = []
                for d in range(r, m + 1):
                    covered = 0 if m == d else min(d, 2 * (d - r) + m - d)
                    floor.append([d, max(0, r - covered)])
                tables.append(
                    [n, retained, m, min(v for _, v in floor), ceiling, floor]
                )
    # In a simultaneous two-sided quotient the rank may fall all
    # the way to zero. Test the one-sided argument on permutation matrices.
    from itertools import combinations

    examples = []
    for n in (7, 8):
        for S in combinations(range(n), n - 4):
            examples.append([n, S, len(set(S) & set(range(4, n))), len(S)])
    q = [[v, close(v, 4, 4, True)] for v, _ in past(33, "ranks")]
    assert len(q) == 28
    return dict(
        blocks=q, quotients=tables, examples=examples, controls=controls(times, inputs)
    )
