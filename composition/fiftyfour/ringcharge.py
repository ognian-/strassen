"""Verify every prefix, full board, transfer table and finite excess certificate."""

import json
from pathlib import Path

from ..liv_pilot.shells import index, point
from ._ringgraph import bits, charge, colour, graphs, largest, mask, valid
from ._ringmax import first_merge, lift
from ._ringmax import largest as maximum
from ._ringplans import (
    arm,
    beyond,
    check_board,
    check_small,
    check_upper,
    global_name,
    initial,
    lower,
)


def summary(G, C, A, stars):
    k = charge(G, A)
    assert valid(G, C)
    assert all(len({A[i] for i in bits(T)}) == T.bit_count() for T in stars)
    return [max(T.bit_count() for T in stars), C.bit_count(), k, list(bits(C)), A]


def prefixes():
    out = []
    for n in range(1, 33):
        for r, stars, G in graphs(n):
            C = largest(G) or stars[0]
            vals = summary(G, C, colour(G, C), stars)
            assert vals[1] == vals[2]
            out.append([n, r, *vals])
    return out


def boards():
    W = json.loads(Path(__file__).with_name("_boardnames.json").read_text())
    out = []
    inserted = []
    joined = None
    for R in range(1, 13):
        N = (2 * R + 1) ** 2
        for r, stars, G in graphs(N):
            # Even with no bound on the height of the turn.
            assert (
                charge(G, [global_name(r, *point(i + 1)) for i in range(N)])
                <= 2 * (r + 2) ** 2
            )
            calls = 0
            if r >= R:
                C, A = beyond(R, r)
            else:
                C = mask(range((2 * r - 1) ** 2, (2 * r + 1) ** 2))
                for t in range(1, min(r, R - r + 1)):
                    U = mask(index(x, y) - 1 for x, y in lower(r, t))
                    assert valid(G, U)
                    inserted.append([R, r, t, U.bit_count()])
                    if U.bit_count() > C.bit_count():
                        C = U
                if r <= 2 or R <= r + 2 or (r == 3 and R == 6):
                    A = [initial(r, i + 1) for i in range(N)]
                else:
                    C, calls = maximum(G, C)
                    A = W.pop(f"{R}.{r}")
            row = summary(G, C, A, stars)
            if not calls:
                assert row[1] == row[2]
            lo = row[1]
            if (R, r) == (12, 4):
                joined = first_merge(G, lo)
                joined["lift"] = lift(G, lo, joined)
                lo += 1
            assert row[2] >= lo
            out.append([R, r, row[0], row[1], lo, row[2], calls, row[3], A])
    assert not W and joined
    return out, inserted, joined


def run(times, inputs):
    # The variable-length arm argument reduces to r<=14.
    arms = [check_board(r, r + 2, arm) for r in range(5, 15)]
    small = [check_small(r) for r in (1, 2)]
    upper = [check_upper(r) for r in range(1, 65)]
    pref = prefixes()
    full, cuts, merge = boards()
    return {
        "small": small,
        "arms": arms,
        "upper": upper,
        "prefixes": pref,
        "full": full,
        "triangles": cuts,
        "joined": merge,
        "exact": sum(t[4] == t[5] for t in full),
    }
