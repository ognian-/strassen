"""Last contacts of two return cuts. Charge a renewal only on the renewed branch."""

import numpy as np

from ..sixtyone import movement_backwards as r
from ._write import emit


def sellers():
    V = r.prices()
    panel = {}
    for mode in ("flip", "move", "reset"):
        x, y = np.nonzero(r.joined(mode))
        rows = []
        for a, b in [(8, 11), (6, 11), (9, 12)]:
            for fee in (0, 1, 7):
                future = V[:, b:].max(1)
                for d, l in ((b, a), (a, 0)):
                    retain = future
                    pay = future[:, d:].min(1)[:, None] + fee
                    option = np.minimum(retain, pay)
                    after = np.zeros_like(future)
                    np.maximum.at(after, x, option[y])
                    future = np.maximum(after, V[:, l:d].max(1))
                two = np.minimum(future[:, r.PAIR[:, 0]], future[:, r.PAIR[:, 1]]).max(
                    0
                )
                one = int(future.max(0).min())
                all_sets = int(future.min(1).max())
                named = []
                for j, u in enumerate(r.MEMBER.T):
                    named.append([int(max(future[f].max(0).min() for f in (u, ~u))), j])
                assert (
                    len(future) == 136 and one >= min(named)[0] >= two.min() >= all_sets
                )
                rows.append(
                    [
                        a,
                        b,
                        fee,
                        one,
                        min(named),
                        int(two.min()),
                        r.PAIR[two.argmin()].tolist(),
                        all_sets,
                    ]
                )
        panel[mode] = rows
    return panel


def transfers():
    p, rosters = r.sources()
    proofs = []
    for j, w in enumerate(rosters):
        A = r.Routes(p, w)
        U, _, R = r.supplies(A)
        all_masks = U + R
        pack = set(r.INDEPENDENT)
        assert not {211, 157} & pack
        assert A.H[A.P[75]] not in A.unused or not A.unused[A.H[A.P[75]]]
        assert A.H[A.P[32]] not in A.unused or not A.unused[A.H[A.P[32]]]
        assert U[19] == {114, 208} and {62, 114, 208} in R
        rows = []
        for owner, date, later in ((211, 75, [r.CUTS[4]]), (157, 32, r.FORK)):
            assert all_masks.count(U[date]) == 1 and owner in U[date]
            supply = [s for s in all_masks if owner in s and s != U[date]]
            assert all(not (s & pack) for s in supply)
            assert all(s in later or s == {owner} for s in supply)
            rows.append([owner, date, sorted(U[date]), [sorted(s) for s in supply]])
        assert all(not {211, 157} <= s for s in all_masks)
        price = []
        for row, (_, _, bounds) in zip(
            r.read("firstvacancy")[j]["rows"],
            r.read("movement_backwards", 61)["owner"][j]["cases"],
            strict=True,
        ):
            path, _, _, _, C = row
            if path[-1] == 170:
                assert not {0, 211, 32, 157, 170, 191} & set(C[-1])
            price.append(
                [
                    q[-1] + (2 if path[-1] == 170 and q[:3] == [1, 1, 1] else 0)
                    for q in bounds
                ]
            )
        assert min(map(min, price)) == 130
        proofs.append({"roster": j, "suppliers": rows, "limits": price})
    return proofs


def run():
    return {"proof": transfers(), "advice": sellers()}


if __name__ == "__main__":
    emit(run)
