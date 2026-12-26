"""Three nonnegative prices. Exact comparison with pure and partially disclosed rules."""

from fractions import Fraction as F

from ..fortyseven.common import get
from ._warmfees import (
    bill,
    change,
    compare,
    prices,
    pure,
    replay_vertices,
    shortlist,
    strict_rows,
    types,
)
from ._warmplans import source


def families(inputs):
    T = {k: Z[1] for k, Z in get("partitions", inputs).items()}
    T["full"] = get("changes", inputs)[1]
    return T


def run(times, inputs):
    T = families(inputs)
    game, _ = source()
    archive = {}
    for key, L in T.items():
        Q, n = replay_vertices(game, L)
        H = shortlist(L)
        cap = pure(L)
        strict = strict_rows(L)
        A = []
        for m in range(6):

            def losses(b, m=m, L=L, H=H):
                return change(L, m, lambda c: not c & b, H)

            flags = {b: losses(b) for b in (1, 2, 4, 8, 16, 32, 7, 56)}
            need = sum(b for b in (1, 2, 4, 8, 16, 32) if flags[b])
            # Minimal sufficient lists across the whole fee space.
            family = []
            for b in range(64):
                if need & ~b or any(not v & ~b for v in family):
                    continue
                if losses(b ^ 63) is None:
                    family.append(b)
            A.append(
                {
                    "marks": m,
                    "limits": [str(cap(m, 1000, i)) for i in range(3)],
                    "bans": sorted(flags.items()),
                    "permissions": family,
                    "pure": change(L, m, lambda c: types(c).bit_count() <= 1, H),
                    "pair": change(L, m, lambda c: types(c).bit_count() <= 2, H),
                }
            )
            assert bool(A[-1]["pure"]) == any(r[0] == m for r in strict)
        examples = []
        for P in [
            (1, 4, 0),
            (1, 4, 1),
            (3, 6, 1),
            (2, 6, 2),
            (1, 1, 0),
            (1, 0, 0),
            (F(3, 4), F(3, 2), F(1, 4)),
            (F(7, 4), F(1, 2), F(5, 4)),
            *[
                (3, W, 2)
                for W in [
                    F(10, 3),
                    F(7, 2),
                    F(11, 3),
                    F(15, 4),
                    5,
                    F(21, 4),
                    6,
                    F(25, 4),
                ]
            ],
        ]:
            examples.append(
                [
                    list(map(str, P)),
                    [prices(L, P, m) for m in range(8)],
                    prices(L, P, ban=56),
                    bill(L, P),
                ]
            )
        archive[key] = {
            "vertices": sorted([list(map(str, P)) for P in Q]),
            "tested": n,
            "short": [i for i, *_ in H],
            "strict": strict,
            "permit": A,
            "examples": examples,
        }
    return {"inheritance": compare(T), "regions": archive}
