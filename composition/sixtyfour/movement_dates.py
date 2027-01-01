"""Two late slots, a hidden renewal and the tariff for revealing the first set."""

from itertools import product

import numpy as np

from ..sixtythree import movement_last as old
from ._write import emit

r = old.r


def ordered():
    # If old, a supplier occupies its last position continuously from packing.
    # Otherwise its earlier occurrence has to be handed off.
    # The four suffix positions tested are B,G,H,E at their respective last visits.
    blocked = []
    for keep_B, keep_H in ((False, False), (True, False), (False, True)):
        fail = []
        for b, g, h, e in product((79, 80), repeat=4):
            if keep_B:
                # Earlier F must introduce 78, so B has to be at 80.
                if b == 79:
                    fail.append("F blocked")
                    continue
                if g < b:
                    fail.append("G before B")
                    continue
            elif b >= g:
                # From the first early handoff G cannot move until its last visit.
                fail.append("B blocked")
                continue
            assert g == 80
            if keep_H:
                if h <= g:
                    fail.append("G blocked")
                    continue
            else:
                if e <= h:
                    fail.append("H blocked")
                    continue
                if e == g:
                    fail.append("joint vacancy")
                    continue
            raise AssertionError
        blocked.append([keep_B, keep_H, {q: fail.count(q) for q in sorted(set(fail))}])
    return blocked


def route():
    # Preserve the old costs rather than duplicating a pre-packing charge
    # when moving to the two-slot control.
    sources, rosters = r.sources()
    ledger = []
    for k, res in enumerate(rosters):
        service = r.Routes(sources, res)
        p, _, u = r.supplies(service)

        def options(j, p=p, u=u):
            return [sorted(t) for t in p + u if j in t]

        supply = {j: options(j) for j in (0, 78, 211, 157)}
        assert set(map(tuple, supply[211])) == {(211,), (0, 211), (78, 84, 211)}
        assert set(map(tuple, supply[157])) == {
            (157,),
            (0, 157, 184),
            (32, 157, 170),
            (157, 191),
        }
        assert p[32] == r.CUTS[5] and p[75] == r.CUTS[3]
        assert all(
            (s in [p[32], p[75]])
            for s in p + u
            if s & {157, 211} and s & set(r.INDEPENDENT)
        )
        bounds = []
        for j, (end, price, rows) in enumerate(
            r.read("movement_backwards", 61)["owner"][k]["cases"]
        ):
            bounds.append([end, price, []])
            for b, m, x, n, bill in rows:
                assert r.ledger(price, end, b, m, x)[-1] == bill
                if m == 1:
                    # At 170 on the tight row one repeat before packing and two
                    # after for one slot. Or two extra displacement charges and
                    # the two-slot obstruction. At 214 allow the prepayment.
                    bound = min(bill + 2 + (end == 170), bill + 2 + 1)
                else:
                    bound = bill + 1
                bounds[-1][2].append(bound)
        assert min(min(v[2]) for v in bounds) == 131
        ledger.append([supply, bounds])
    return ledger


def message(T):
    one = int(T.max(0).min())
    full = int(T.min(1).max())
    cost = np.minimum(T[:, r.PAIR[:, 0]], T[:, r.PAIR[:, 1]]).max(0)
    named = min(
        (int(max(T[a].max(0).min(), T[~a].max(0).min())), j)
        for j, a in enumerate(r.MEMBER.T)
    )
    return [one, *named, int(cost.min()), full, r.PAIR[cost.argmin()].tolist()]


def dates():
    V = r.prices()
    result = []
    for mode in ("flip", "move", "reset"):
        X, Y = np.nonzero(r.joined(mode))

        def push(A, t, f, mode=mode, X=X, Y=Y):
            a = np.minimum(A, A[:, t:].min(1)[:, None] + f)
            if mode == "reset":
                return np.broadcast_to(a.max(0), a.shape)
            q = np.zeros_like(A)
            np.maximum.at(q, X, a[Y])
            return q

        for f in (0, 1, 7, 11):
            ends = {v: push(V[:, v:].max(1), v, f) for v in range(2, 15)}
            for a in range(1, 14):
                pool = []
                known = []
                opts = []
                for b in range(a + 1, 15):
                    post = np.maximum(ends[b], V[:, a:b].max(1))
                    pool.append(post)
                    first = np.maximum(V[:, :a].max(1), push(post, a, f))
                    known.append(message(first)[:5])
                    # The time is announced after the irreversible choice at zero
                    # but before the first replacement.
                    opts.append(first)
                hidden = np.maximum(
                    V[:, :a].max(1), push(np.maximum.reduce(pool), a, f)
                )
                later = message(np.maximum.reduce(opts))
                worst = np.max(known, axis=0).tolist()
                hid = message(hidden)
                assert all(worst[j] <= later[j] <= hid[j] for j in (0, 1, 3, 4))
                # Seller identity depends on the date in this granted control.
                worst[2] = None
                result.append([mode, f, a, worst, later, hid])
    return result


def run():
    D = dates()
    return {"ledger": route(), "order": ordered(), "hidden": D}


if __name__ == "__main__":
    emit(run)
