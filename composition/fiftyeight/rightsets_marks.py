"""Replan the fourth reading at fixed first three masks, with every query live."""

from functools import cache
from itertools import product

from ..fiftyseven.rightsets_marks import branch, instance, options


def charge(W, bit):
    used = 0
    warm, cert, due = 1, 0, 3
    total = marks = edits = 0
    for i, (x, k) in enumerate(W):
        reset = bool(used & x)
        assert i >= 2 or not reset
        h, m, u, _, cert, due = options(x, warm, cert, due, reset, 5 - i, bit, k, 0)
        warm = k
        total += h
        marks += m.bit_count()
        edits += u
        used = x if reset else used | x
    return total, marks, edits


def audit():
    states, bit, done, tree = instance(1)
    first = []
    records = []
    earlier = []

    @cache
    def live(S):
        k = bit >> 1
        z = states[(S & -S).bit_length() - 1]
        while S:
            k |= z ^ states[(S & -S).bit_length() - 1]
            S &= S - 1
        return k

    @cache
    def bins(x):
        B = [0] * (x.bit_count() + 1)
        for i, z in enumerate(states):
            B[(z & x).bit_count()] |= 1 << i
        return B

    @cache
    def ask(S, x):
        if x & ~live(S):
            return
        Z = [m & S for m in bins(x) if m & S]
        if len(Z) > 1:
            return live(S), Z

    def census(S, i, N, p, h):
        if i == 2 and (done(S, 2) or done(S, 3)):
            assert N[0] == -2
            for j in (0, 1):
                census(S, j, N[j + 1], p, h)
        elif i < 2 and done(S, i):
            assert N[0] == 0
            records.append([p, charge(h, bit)])
        else:
            if len(h) == 2:
                earlier.append((S, i, p, h))
            if p == (1, 0, 1):
                first.append((S, i, h))
            x, k = divmod(N[0], 4)
            assert x and ask(S, x) == branch(states, S, x, bit)
            for j, H in enumerate(ask(S, x)[1]):
                census(H, i, N[j + 1], (*p, j), (*h, (x, k)))

    census((1 << len(states)) - 1, 2, tree, (), ())
    [(S, i, h)] = first

    def done_now(U):
        if i < 2:
            return done(U, i)
        return (done(U, 2) or done(U, 3)) and done(U, 0) and done(U, 1)

    out = {}
    for y in (596, 636):
        ways = []
        for x in range(1, 1024):
            q = ask(S, x)
            if not q:
                continue
            groups = q[1]
            need = [G for G in groups if not done_now(G)]
            if not need or any(
                not (P := ask(G, y)) or not all(map(done_now, P[1])) for G in need
            ):
                continue
            # A compulsory disclosure on a fifth-answer branch needs
            # separate games. Restrict to undivided nodes in this witness.
            if i == 2 and any(done(G, 2) or done(G, 3) for G in need):
                continue
            laws = []
            for l, k in product(range(4), repeat=2):
                stage = (*h, (x, l))
                pay = charge(stage, bit)
                cost = charge((*stage, (y, k)), bit)
                added = len(need)
                m = pay[1] - charge(h, bit)[1] + added * (cost[1] - pay[1])
                e = pay[2] - charge(h, bit)[2] + added * (cost[2] - pay[2])
                laws.append(
                    [cost[0], m, e, x, l, k, [G.bit_count() for G in need], pay[0]]
                )
            ways.extend(laws)
        out[str(y)] = [
            [cap, min((v for v in ways if v[1] <= cap), default=None)] for cap in (0, 1)
        ]

    # A new complete suffix on the original (1,0) and other live branches.
    # Only masks 3 and 4 below size three on the forced path. All other
    # children get a direct completion fitting within the remaining charge.
    masks = sorted(range(1, 1024), key=lambda x: (x.bit_count(), x))

    @cache
    def resolved(B, j):
        if j == 2:
            return (done(B, 2) or done(B, 3)) and done(B, 0) and done(B, 1)
        return done(B, j)

    @cache
    def quick(B, j, n):
        if resolved(B, j):
            return 0
        if j == 2 and (done(B, 2) or done(B, 3)):
            return
        for x in masks:
            if x.bit_count() > n:
                break
            if (Q := ask(B, x)) and all(resolved(t, j) for t in Q[1]):
                return x

    def reroute(y):
        for P, J, path, H in earlier:
            # Release at all later reads, so future overlap incurs no mark.
            for a in masks[:55]:
                h3 = (*H, (a, 0))
                q = ask(P, a)
                if q is None or charge(h3, bit)[1] or charge(h3, bit)[0] > 9:
                    continue
                for pos, R in enumerate(q[1]):
                    if resolved(R, J) or (J == 2 and (done(R, 2) or done(R, 3))):
                        continue
                    for b in masks[:55]:
                        h4 = (*h3, (b, 0))
                        Q = ask(R, b)
                        if not Q:
                            continue
                        if charge((*h4, (y, 1)), bit)[0] > 18:
                            continue
                        selected = next(
                            (
                                k
                                for k, V in enumerate(Q[1])
                                if not resolved(V, J)
                                and not (J == 2 and (done(V, 2) or done(V, 3)))
                                and (M := ask(V, y))
                                and all(resolved(t, J) for t in M[1])
                            ),
                            None,
                        )
                        if selected is None:
                            continue
                        replies = []
                        for U, step in ((q[1], 3), (Q[1], 4)):
                            W = h3 if step == 3 else h4
                            threshold = 18 - charge(W, bit)[0] - 3
                            row = [
                                (b if step == 3 else y)
                                if i == (pos if step == 3 else selected)
                                else quick(V, J, min(4, threshold))
                                for i, V in enumerate(U)
                            ]
                            if None in row:
                                break
                            charges = [charge((*W, (x, 0)), bit) for x in row if x]
                            assert max(t[0] for t in charges) <= 18 and not any(
                                t[1] for t in charges
                            )
                            replies.append([row, charges])
                        else:
                            return [
                                path,
                                H,
                                P,
                                J,
                                a,
                                pos,
                                b,
                                selected,
                                Q[1][selected].bit_count(),
                                replies,
                            ]

    # Same seven survivors. Compare using a prior receipt twice with
    # replacing it before an optional final query.
    from ..fiftyfive._receiptcheck import cash

    actual = branch(states, S, 556, bit)
    V = actual[1][1]
    assert V.bit_count() == 7 and cash(556, 516, actual[0], bit)
    for y, t in [(596, 516), (636, 556)]:
        live_mask, P = branch(states, V, y, bit)
        assert cash(y, t, live_mask, bit) and all(done_now(B) for B in P)
        assert branch(states, V, y ^ t, bit)[1] == P
    out["replacements"] = []
    for keep in (0, 1):
        H = (*h, (556, keep))
        out["replacements"].append(
            [keep, charge(H, bit), *[charge((*H, (q, 1)), bit) for q in (596, 636)]]
        )
    out["forced"] = [reroute(y) for y in (596, 636)]

    return {
        "prefix": h,
        "branch": [S, i],
        "fee": charge(h, bit),
        "old": max(q[0] for _, q in records),
        "marks": max(q[1] for _, q in records),
        "cases": out,
    }


def run(times, inputs):
    return audit()
