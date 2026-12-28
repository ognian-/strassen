"""LVI. Branch-dependent register installation and independent replay."""

from collections import Counter
from functools import cache
from time import perf_counter

from ..fiftyfour._warmplans import inherited, source
from ..fiftythree._warm import options
from ..fortyseven.common import past


def le(s, t):
    return all(x <= y for x, y in zip(s, t, strict=True))


def compact(Q):
    R = set(Q)
    return tuple(sorted(s for s in R if not any(t != s and le(s, t) for t in R)))


def keep(P, row):
    def dominates(s, t):
        return (
            s[0] <= t[0]
            and s[1] <= t[1]
            and not s[2] & ~t[2]
            and all(any(le(x, y) for y in t[3]) for x in s[3])
        )

    if not any(dominates(r, row) for r in P):
        P[:] = [r for r in P if not dominates(row, r)]
        P.append(row)


def fork(P, Q):
    R = []
    for a, e, f, L, K in P:
        for b, g, h, W, Y in Q:
            if a + b <= 6:
                keep(R, (a + b, e + g, f | h, compact(L + W), K + Y))
    return R


def add(L, u):
    return tuple(tuple(i + j for i, j in zip(v, u, strict=True)) for v in L)


def cash(x, y, live, b):
    if (x & y) != y and ((x & y) != x or (x ^ y) & (b | b >> 1)):
        return False
    return (x ^ y).bit_count() < x.bit_count() and not (x ^ y) & ~live and x != y


def branch(states, S, x, bit):
    D = Counter()
    root = states[(S & -S).bit_length() - 1]
    live = bit >> 1
    for i, z in enumerate(states):
        if S >> i & 1:
            live |= root ^ z
            D[(x & z).bit_count()] |= 1 << i
    assert len(D) >= 2 and not x & ~live
    return live, [D[j] for j in sorted(D)]


def register(sc, d, read=True):
    if read and d == 2 and sc & 24 == 24:
        return None
    if d == 3 and (sc & 56).bit_count() > 1:
        sc |= 64
    if d == 3 and sc & 24 == 24:
        sc |= 128
    return sc


def writebit(sc, d):
    return int(bool(d == 3 and sc & 8 or d == 2 and sc & 16))


def replay(game, word):
    it = iter(word)
    states, bit, _ = game[0]
    reused = Counter()

    def visit(S, i, history, reset, used, warm, c, due):
        a = next(it)
        done = any(S & ~g == 0 for g in game[i][2])
        if i == 2 and (done or any(S & ~g == 0 for g in game[3][2])):
            assert a == -2
            A, B = [visit(S, j, history, reset, used, warm, c, due) for j in (0, 1)]
            return (
                A[0] + B[0],
                A[1] + B[1],
                register(A[2] | B[2], 4 - len(history), False),
                compact(A[3] + B[3]),
            )
        if i < 2 and done:
            assert a == 0
            return (0, 0, 0, ((0, 0, 0, 0, 0, 0, 0),))
        d = 4 - len(history)
        assert d > 0 and a > 0
        slot, code = divmod(a, 4096)
        x, k = divmod(code, 4)
        live, D = branch(states, S, x, bit)
        collide = bool(x & used)
        assert not collide or d <= 2
        base, q, e, f, c1, r = options(x, warm, c, due, collide, d, bit, k, 0)
        if slot:
            assert reset and collide and d == 1 and 1 <= slot <= 3
            y = history[slot - 1]
            assert cash(x, y, live, bit)
            z = x ^ y
            _, Z = branch(states, S, z, bit)
            assert D == (Z if x > y else Z[::-1])
            t = {(v & y).bit_count() for l, v in enumerate(states) if S >> l & 1}
            assert len(t) == 1
            base += z.bit_count() - x.bit_count()
            reused[slot, x > y] += 1
        fee = (base, f & 1, f >> 1 & 1, e - (f & 1) - (f >> 1 & 1), int(bool(slot)))
        f |= 4 << slot if slot else 0
        m = q.bit_count()
        L = ()
        for child in D:
            u, v, h, P = visit(
                child, i, history + (x,), collide, x if collide else used | x, k, c1, r
            )
            m += u
            e += v
            f |= h
            L += P
        f = register(f, d)
        assert f is not None
        return m, e, f, add(compact(L), fee + (writebit(f, d), int(slot == 3)))

    Z = visit((1 << len(states)) - 1, 2, (), False, 0, 1, 0, 3)
    assert next(it, None) is None
    return Z, reused


def restricted(game, seq, mode):
    choices = inherited(game, seq)
    states, bit, _ = game[0]

    @cache
    def visit(j, S, warm, c, due, used, h, history, reset):
        d, _late, a, L = choices[j]
        if a == 0:
            return [(0, 0, 0, ((0, 0, 0, 0, 0, 0, 0),), (0,))]
        if a == -2:
            A, B = [visit(i, S, warm, c, due, used, h, history, reset) for i in L[0][1]]
            return [
                (m, e, z, V, (-2,) + w)
                for m, e, f, V, w in fork(A, B)
                if (z := register(f, d, False)) is not None
            ]
        best = []
        original = a >> 2
        for x, children in L:
            if x != original and (
                mode == "fixed" or mode == "drop" and x != original & ~(bit >> 1)
            ):
                continue
            collide = bool(used & x)
            if d >= 3 and collide:
                continue
            live, D = branch(states, S, x, bit)
            deals = [(0, 0, 0)]
            if reset and collide:
                assert d == 1
                deals.extend(
                    (pos, 4 << pos, x.bit_count() - (x ^ y).bit_count())
                    for pos, y in enumerate(history, 1)
                    if cash(x, y, live, bit)
                )
            for k in range(4):
                cost, mark, e, f, c1, r = options(
                    x, warm, c, due, collide, d, bit, k, 0
                )
                for pos, scope, saved in deals:
                    remainder = h - cost + saved
                    if remainder < 0:
                        continue
                    fees = (
                        cost - saved,
                        f & 1,
                        f >> 1 & 1,
                        e - (f & 1) - (f >> 1 & 1),
                        int(pos > 0),
                    )
                    V = [
                        (mark.bit_count(), e, f | scope, (), (4096 * pos + 4 * x + k,))
                    ]
                    for z, t in zip(children, D, strict=True):
                        side = visit(
                            z,
                            t,
                            k,
                            c1,
                            r,
                            x if collide else used | x,
                            remainder,
                            history + (x,),
                            collide,
                        )
                        V = fork(V, side)
                        if not V:
                            break
                    for m, u, g, Y, w in V:
                        z = register(g, d)
                        if z is not None:
                            keep(
                                best,
                                (
                                    m,
                                    u,
                                    z,
                                    add(Y, fees + (writebit(z, d), int(pos == 3))),
                                    w,
                                ),
                            )
        return best

    Q = visit(0, (1 << len(states)) - 1, 1, 0, 3, 0, 18, (), False)
    visit.cache_clear()
    return sorted(Q)


def lifted(game, plans):
    # LV supplies every unrestricted lower bound. Keep attaining programs
    # at their original ordinal and reconstruct all necessary write dates.
    for i, (m, e, f, V, W) in enumerate(plans):
        labels = {x // 4096 for x in W if x >= 4096}
        if labels - {3}:
            (a, d, scope, R), used = replay(game, W)
            assert m == a and d == e and {s for s, j in used} == labels
        else:
            assert f < 16
            scope = f & 7 | (32 if labels else 0)
            R = [[*v, 0, v[-1]] for v in V]
        yield [m, e, scope, R, i]


def run(times, inputs):
    started = perf_counter()
    game, seq = source()
    old = past(55, "receipts")["rules"]
    data = {k: list(lifted(game, L["plans"])) for k, L in old.items() if k != "drop"}
    times["lift"] = perf_counter() - started
    started = perf_counter()
    Q = restricted(game, seq, "drop")
    for row in Q:
        result, _ = replay(game, row[-1])
        assert result == row[:-1]
    data["drop"] = Q
    times["drop"] = perf_counter() - started
    return {"rules": data}
