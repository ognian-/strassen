"""A new denominator on the whole gain square, and sharing physical pole repairs."""

from fractions import Fraction as Q
from functools import cache
from types import FunctionType

import numpy as np

from ..fiftyfive.polechoice import I, J, code
from ..fiftyfour import _principal as original
from ..fiftyseven.calibrations_poles import decode
from ..fortyseven.common import past


def denominators():
    lib = past(56, "foxhold")
    d = past(58, "calibrations_fox")
    q = Q(d["price"])
    # LVI stores floor(10^18 b), floor(10^18 /(b M)) for the
    # designated control gain b. Carry rounding in both inputs.
    m = 10**18
    table = []
    for a, b in [(23, 35), (35, 23)]:
        row = next(x for x in lib["controls"] if x[:6] == [a, b, 90, 1, 1, 0])
        event = next(x for x in lib["events"] if x[:5] == [a, b, 1, 1, 0])
        gain, Y = row[8], row[10]
        floor = Q(gain * Y, m * m)
        ceil = Q((gain + 1) * (Y + 1), m * m)
        assert Q(1001, 1000) < floor
        table.append(
            [
                a,
                b,
                event[5],
                event[6],
                str(floor),
                str(ceil),
                str(floor / q),
                str(ceil / q),
            ]
        )
    assert int(Q(table[0][6])) == int(Q(table[0][7])) == 119
    assert d["loss"] == [4, 35]
    return {
        "proof": table,
        "control": d["loss"],
        "denom": d["caps"],
        "corners": d["boundary"],
    }


def registers():
    # Bound leading digits with a single outward integer rounding per summand.
    moment = FunctionType(
        original.moment.__code__, dict(vars(original), bounds=cache(original.bounds))
    )
    X = np.asarray(original.lists(6), np.int64) - 1
    R = []
    for j, k in original.SENSORS:
        a = original.N if not j or not k else 0
        bounds = [tuple(v - a for v in moment(x, j, k)) for x in original.BASE]
        p = (6 * bounds[-1][1]).bit_length()
        assert p == (6 * bounds[-1][0]).bit_length()
        s = 1 << (p - 48)
        lo = np.array([x // s for x, y in bounds], np.int64)
        hi = np.array([-(-y // s) for x, y in bounds], np.int64)
        v = lo[X].sum(axis=1) >> 44
        w = hi[X].sum(axis=1) >> 44
        for i in np.flatnonzero(v != w):
            a0, b0 = (sum(bounds[x][t] for x in X[i]) >> (p - 4) for t in (0, 1))
            assert a0 == b0
            v[i] = a0
        R.append(v)
    return R, tuple(tuple(code((v >> j) & 1) for j in (3, 2, 1, 0)) for v in R)


def blocks(X):
    if not X:
        yield ()
        return
    for p in blocks(X[1:]):
        yield ((X[0],), *p)
        for i, h in enumerate(p):
            yield (*p[:i], (X[0], *h), *p[i + 1 :])


def select(lib):
    # Every old installation frontier plus the first representative
    # of each distinct clean-size, repair-size and pointer record.
    chosen = {}
    groups = {}
    top = Q(0)

    def cost(row):
        (c, _, _, _, D, F, U), _n, _s = row
        return c + 1 + min((c - 2) // 9 + D, F + U)

    for row in sorted(lib, key=lambda r: (cost(r), -Q(r[0][2], r[0][1]), r[-1])):
        (c, u, v, h, D, F, U), _n, s = row
        k = (c, h, D, F, U)
        rate = Q(v, u)
        if k not in groups or rate > top:
            chosen[s] = row
        groups[k] = True
        top = max(top, rate)
    return chosen


def study(T, X, Y, lib):
    @cache
    def solve(states, d):
        # A word must work simultaneously on all live masks, with each
        # invocation retaining its own advanced register counters.
        if not any(x for x, y, p in states):
            return "01"
        if not any(y for x, y, p in states):
            return "00"
        if not d:
            return None
        best = None
        for j, L in enumerate(T):
            lower = []
            upper = []
            for x, y, p in states:
                z = L[p.count(j)]
                u = x & z
                v = y & z
                npth = p + (j,)
                if u or v:
                    upper.append((u, v, npth))
                if x != u or y != v:
                    lower.append((x ^ u, y ^ v, npth))
            if not d - 1:
                if not any(x for x, y, p in lower) and not any(y for x, y, p in upper):
                    return f"1{j:06b}0100"
                if not any(y for x, y, p in lower) and not any(x for x, y, p in upper):
                    return f"1{j:06b}0001"
                continue
            left = solve(tuple(lower), d - 1)
            if left:
                right = solve(tuple(upper), d - 1)
                if right:
                    w = f"1{j:06b}" + left + right
                    best = min(best or w, w, key=lambda z: (len(z), z))
                    if len(best) == 11:
                        break
        return best

    def trial(row):
        (c, _, _, h, D, F, U), _n, s = row
        root, tail = decode(s)
        assert not tail
        table = []

        def visit(t, x, y, p):
            if isinstance(t, int):
                assert not x if t else not y
                return
            j, L, R = t
            q = p + (j,)
            z = T[j][p.count(j)]
            assert x and y
            table.append((x, y, q))
            visit(L, x & ~z, y & ~z, q)
            visit(R, x & z, y & z, q)

        visit(root, X, Y, ())
        P = len(table)
        assert c == 9 * P + 2
        sizes = {}
        for i, S in enumerate(table):
            if i and len(S[2]) < 4:
                w = solve((S,), 4 - len(S[2]))
                if w:
                    sizes[i] = len(w)
        # The previous exact census prices all individual repairs.
        # The unique first repair is the only term with three future reads.
        z = D - sum(sizes.values())
        if z:
            assert z % 9 == 2 and 11 <= z <= 65
            sizes[0] = z
        assert len(sizes) == h

        def piece(B):
            if len(B) == 1:
                return sizes[B[0]], "individual"
            d = 4 - max(len(table[j][2]) for j in B)
            if max(sizes[j] for j in B) > 9 * ((1 << d) - 1) + 2:
                return None
            w = solve(tuple(table[j] for j in B), d)
            if w:
                return len(w), w

        old = F + U
        tied = longer = None
        for B in blocks(tuple(sorted(sizes))):
            terms = [piece(H) for H in B]
            if any(w is None for w in terms):
                continue
            val = sum(t[0] for t in terms) + P * len(B).bit_length() + P.bit_length()
            entry = (val, B, terms)
            longer = min(longer or entry, entry)
            if all(
                all(sizes[j] == t[0] for j in H) for H, t in zip(B, terms, strict=True)
            ):
                tied = min(tied or entry, entry)
        assert longer[0] <= tied[0] <= old
        return [s, sorted(sizes.items()), P + D, old, tied, longer]

    W = [trial(v) for v in select(lib).values()]
    solve.cache_clear()
    return W


def run(times, inputs):
    hist = past(58, "calibrations_poles")
    R, T = registers()
    a, b, c = (R[j] >> 2 for j in (J, I, 0))
    return {
        "contact": denominators(),
        "programs": {
            k: study(T, code(~z), code(z), hist[k]["plans"])
            for k, z in (("A", a > b), ("C", c > a))
        },
    }
