"""LV independent replay on every candidate and restricted mask trees."""

from collections import Counter
from functools import cache
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfour._warmplans import inherited, trials
from ..fiftythree._warm import options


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
            return (A[0] + B[0], A[1] + B[1], A[2] | B[2], compact(A[3] + B[3]))
        if i < 2 and done:
            assert a == 0
            return (0, 0, 0, ((0, 0, 0, 0, 0),))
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
        f |= (8 if slot else 0) | (16 if 0 < slot < 3 else 0)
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
        return m, e, f, add(compact(L), fee)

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
            return [(0, 0, 0, ((0, 0, 0, 0, 0),), (0,))]
        if a == -2:
            A, B = [visit(i, S, warm, c, due, used, h, history, reset) for i in L[0][1]]
            return [(m, e, f, V, (-2,) + w) for m, e, f, V, w in fork(A, B)]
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
                    (pos, 8 if pos == 3 else 24, x.bit_count() - (x ^ y).bit_count())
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
                        keep(best, (m, u, g, add(Y, fees), w))
        return best

    Q = visit(0, (1 << len(states)) - 1, 1, 0, 3, 0, 18, (), False)
    visit.cache_clear()
    return sorted(Q)


def parse(text):
    head, *rows = text.splitlines()
    out = []
    for row in rows:
        a, e, f, n, *v = map(int, row.split())
        L = tuple(sorted(tuple(v[j : j + 5]) for j in range(0, n * 5, 5)))
        out.append((a, e, f, L, tuple(v[n * 5 :])))
    return list(map(int, head.split())), sorted(out)


def full(game):
    with TemporaryDirectory() as d:
        path = Path(d)
        old = Path(trials.prior.__file__).with_suffix(".cpp")
        thermal = old.parents[1] / "fiftythree/renewals.cpp"
        for p, q in ((old, "base_marks.hpp"), (thermal, "thermal.hpp")):
            (path / q).write_text(p.read_text().split("int main()")[0])
        exe = path / "program"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                "-I",
                path,
                Path(__file__).with_name("_receipts.cpp"),
                "-o",
                exe,
            ]
        )
        return parse(check_output([exe], text=True, input=trials.encode([game]) + "\n"))
