"""Path lower bound and sibling reconstructions on the game-14 count tree."""

from functools import cache
from itertools import product

from ..fiftyseven.rightsets_marks import branch, cash, instance, options


def marks():
    states, bit, done, _tree = instance(1)
    S = (1 << len(states)) - 1
    for z, j in ((516, 1), (129, 0)):
        S = branch(states, S, z, bit)[1][j]
    T = branch(states, S, 768, bit)[1][1]
    V = branch(states, T, 556, bit)[1][1]
    assert V.bit_count() == 7
    masks = sorted(range(1, 1024), key=lambda x: (x.bit_count(), x))

    @cache
    def live(s):
        w = states[(s & -s).bit_length() - 1]
        r = bit >> 1
        while s:
            r |= w ^ states[(s & -s).bit_length() - 1]
            s &= s - 1
        return r

    @cache
    def bins(z):
        d = [0] * (z.bit_count() + 1)
        for i, k in enumerate(states):
            d[(k & z).bit_count()] |= 1 << i
        return d

    def ask(s, z):
        if z & ~live(s):
            return ()
        a = tuple(g & s for g in bins(z) if g & s)
        return a if len(a) > 1 else ()

    def disclosed(s):
        return done(s, 2) or done(s, 3)

    def finished(s):
        return disclosed(s) and done(s, 0) and done(s, 1)

    @cache
    def choices(m):
        return tuple(v for v in masks if not v & ~m)

    @cache
    def solves(s, z):
        return not disclosed(s) and (A := ask(s, z)) and all(finished(g) for g in A)

    @cache
    def bills(a, b, y):
        used = 516 | 129
        r3 = bool(used & a)
        r4 = bool((a if r3 else used | a) & b)
        r5 = bool((b if r4 else (a if r3 else used | a) | b) & y)

        def ch(x):
            return x & (bit | (bit >> 1))

        cost = sum((u ^ ch(u)).bit_count() for u in (a, b, y))
        return prices(ch(a), ch(b), ch(y), r3, r4, r5), r3, r4, r5, cost

    @cache
    def prices(a, b, y, r3, r4, r5):
        cases = {}
        for i, j, k in product(range(4), repeat=3):
            c = w = m = e = 0
            h = 5
            d = 3
            bill = []
            for step, (x, r, z) in enumerate(((a, r3, i), (b, r4, j), (y, r5, k))):
                p, t, u, _, c, d = options(x, w, c, d, r, 3 - step, bit, z, 0)
                h += p
                m += t.bit_count()
                e += u
                w = z
                bill.append((h, m, e))
            cases.setdefault((h, m, e), ((i, j, k), bill))
        return cases

    @cache
    def solve_side(s, depth, warm, cert, due, used, room):
        if finished(s):
            return 0
        if disclosed(s):
            return None
        for z in masks:
            if z.bit_count() > room:
                break
            if not solves(s, z):
                continue
            for k in range(4):
                t, m, u, *_ = options(
                    z, warm, cert, due, bool(used & z), depth, bit, k, 0
                )
                if t <= room and not m and not u:
                    return [z, k]
        return None

    @cache
    def flexible(s, stage, depth, warm, cert, due, used, room):
        if stage == 2 and disclosed(s):
            both = [flexible(s, i, depth, warm, cert, due, used, room) for i in (0, 1)]
            if None in both:
                return None
            return [sum(r[0] for r in both), [-2, *[r[1] for r in both]]]
        if stage != 2 and done(s, stage):
            return [0, 0]
        if not depth:
            return None
        best = None
        for z in masks:
            if z.bit_count() > room:
                break
            parts = ask(s, z)
            if not parts:
                continue
            if depth == 1 and not all(
                (finished(g) if stage == 2 else done(g, stage)) for g in parts
            ):
                continue
            r = bool(used & z)
            for k in range(4):
                t, m, u, _, c, d = options(z, warm, cert, due, r, depth, bit, k, 0)
                if m or t > room or (best and u >= best[0]):
                    continue
                need = u
                record = [z, k]
                for g in parts:
                    b = flexible(
                        g, stage, depth - 1, k, c, d, z if r else used | z, room - t
                    )
                    if b is None:
                        break
                    need += b[0]
                    record.append(b[1])
                else:
                    if best is None or need < best[0]:
                        best = [need, record]
                    if not need:
                        return best
            if best and depth == 2:
                return best
        return best

    def proof(a, b, y, A, B, K, pay, cap, full=False):
        c = w = 0
        used = 516 | 129
        d = 3
        arms = []
        additional = 0
        for i, (z, U, J) in enumerate(((a, S, A), (b, A, B))):
            r = bool(used & z)
            _, _, _, _, c, d = options(z, w, c, d, r, 3 - i, bit, K[i], 0)
            used = z if r else used | z
            w = K[i]
            side = []
            for g in ask(U, z):
                if g == J:
                    side.append(-1)
                    continue
                if full:
                    t = flexible(g, 2, 2 - i, w, c, d, used, cap - pay[i][0])
                    if not t:
                        return None
                    additional += t[0]
                    side.append(t[1])
                else:
                    side.append(solve_side(g, 2 - i, w, c, d, used, cap - pay[i][0]))
            if None in side:
                return None
            arms.append(side)
        return [additional, arms]

    rows = []
    for y in (596, 636):
        groups = [{}, {}, {}]
        witnesses = [{}, {}, {}]
        counts = [0, 0, 0]
        exact = {}
        for a in masks:
            for A in ask(S, a):
                if disclosed(A) or y & ~live(A):
                    continue
                for b in choices(live(A)):
                    for B in ask(A, b):
                        if not solves(B, y):
                            continue
                        menus, r3, r4, r5, cost = bills(a, b, y)
                        extra1 = (a & ~(bit | (bit >> 1))).bit_count()
                        extra2 = extra1 + (b & ~(bit | (bit >> 1))).bit_count()
                        h = (516, 129, a, b)
                        use4 = [(0, 0)]
                        use5 = [(0, 0)]
                        for use, z, U, k, enabled in (
                            (use4, b, A, 3, r3 and r4),
                            (use5, y, B, 4, r4 and r5),
                        ):
                            if enabled:
                                for j, x in enumerate(h[:k], 1):
                                    if cash(z, x, live(U), bit):
                                        assert branch(states, U, z ^ x, bit)[1] == list(
                                            ask(U, z) if z > x else reversed(ask(U, z))
                                        )
                                        use.append(
                                            (j, z.bit_count() - (z ^ x).bit_count())
                                        )
                        gains = {}
                        for (i, p), (j, q) in product(use4, use5):
                            if i and j and j not in (4, i):
                                continue
                            w = len({i, j} - {0})
                            gains.setdefault(w, (0, 0, 0, 0))
                            if sum(gains[w][:2]) < p + q:
                                gains[w] = (p, q, i, j)
                        for pos, match in enumerate((True, B.bit_count() == 7, B == V)):
                            if not match:
                                continue
                            counts[pos] += 1
                            for (h, m, e), (K, bill) in menus.items():
                                for writes, (p, q, i, j) in gains.items():
                                    k = (h + cost - p - q, m, e, writes)
                                    if k[0] > 18:
                                        continue
                                    rec = [a, b, y, A, B, K, i, j]
                                    groups[pos].setdefault(k, rec)
                                    fees = [
                                        (bill[0][0] + extra1,),
                                        (bill[1][0] + extra2 - p,),
                                        bill[2],
                                    ]
                                    if pos == 2 and k not in exact:
                                        result = proof(
                                            a, b, y, A, B, K, fees, max(k[0], 15), True
                                        )
                                        if result is not None:
                                            exact[k] = [rec, result]
                                    if k in witnesses[pos] or m:
                                        continue
                                    arm = proof(a, b, y, A, B, K, fees, max(k[0], 15))
                                    if arm is not None:
                                        witnesses[pos][k] = [rec, arm]

        def pareto(d):
            return [
                [k, d[k]]
                for k in sorted(d)
                if not any(
                    j != k and all(x <= z for x, z in zip(j, k, strict=True)) for j in d
                )
            ]

        rows.append(
            {
                "mask": y,
                "paths": counts,
                "lower": list(map(pareto, groups)),
                "exact": pareto(exact),
                "trees": list(map(pareto, witnesses)),
            }
        )
        bills.cache_clear()
    return {"mask": S, "first": T, "seven": V, "results": rows}
