"""One product moved inside a mixture measurement. Restore a count separately."""

from fractions import Fraction as Q
from functools import reduce
from itertools import combinations
from operator import or_

from ..fiftyseven.movement import read
from ..sixtythree.waves_height import angle, counts
from ._write import emit


def primitive():
    m = 180
    C = [len(counts(n)) // 4 for n in range(1, m + 1)]

    def undo(x):
        c, t = {}, {1: Q(0)}
        for n in range(1, m + 1):
            d = [i for i in range(1, n) if n % i == 0]
            c[n] = x[n - 1] - sum(n // i * c[i] for i in d)
            # log(H) from the identity z H'(z)=H(z)(z log(H)'(z))
            # with z marking total prime degree Omega.
            q = omega[n]
            if n > 1:
                t[n] = x[n - 1] - sum(t[i] * omega[i] * x[n // i - 1] for i in d) / q
        return c, t

    omega = {1: 0}
    for n in range(2, m + 1):
        p = next(x for x in range(2, n + 1) if n % x == 0)
        omega[n] = 1 + omega[n // p]
    c, t = undo(C)
    answer = []
    for h in (5, 6, 7, 9, 10, 11, 12, 15, 18, 30):
        x = C.copy()
        delta = h - x[h - 1]
        x[h - 1] = h
        u, w = undo(x)
        row = []
        for n in range(1, m + 1):
            assert u[n] - c[n] == (delta * (n // h) * c[n // h] if n % h == 0 else 0)
            if n % h:
                assert t[n] == w[n]
            else:
                row.append([n, u[n] - c[n], str(w[n] - t[n])])
        answer.append([h, delta, row])
    assert angle(6) != angle(2) * angle(3)
    return answer


def panel():
    A, B = read("waves_product", 62)["cuts"]
    codes = [v["codes"] for v in read("waves_exact", 61)["groups"][0]]
    old = read("waves_cut", 63)
    assert old["edges"] == 116
    mix = (2, 5)
    assert {q for i in mix for q in (i, 8 - i)} == {2, 3, 5, 6}
    menu = {}
    for name, p in zip("IAB", (list(range(8)), A, B), strict=True):
        for j in range(1, 6) if name != "I" else [6]:

            def visible(x, t, j=j, p=p):
                return int("1" in (codes[x][t][:j] + codes[p[x]][t][j:]))

            masks = [sum(visible(x, t) << x for x in range(8)) for t in range(243)]
            ref = next(r for n, h, c, r in old["labels"] if (n, h) == (name, j))
            assert sorted(set(masks) - {0, 255}) == [i for i, t in ref]
            menu[name, j] = masks

    def split(m, p):
        a, b = p
        return ((m >> a) ^ (m >> b)) & 1

    def minimum(tasks):
        choices = {}
        for i in range(243):
            m = sum(split(menu[n, j][i], p) << k for k, (n, j, p) in enumerate(tasks))
            if m:
                choices.setdefault(m, i)
        allmask = (1 << len(tasks)) - 1
        e = reduce(or_, choices, 0)
        if e != allmask:
            return [None, [k for k in range(len(tasks)) if not (e >> k) & 1]]
        opt = [x for x in choices if all(x == y or x & ~y for y in choices)]
        for d in range(1, len(opt) + 1):
            for row in combinations(opt, d):
                if reduce(or_, row, 0) == allmask:
                    return [d, [choices[k] for k in row]]
        raise ValueError

    P = [(i, i + 4) for i in range(4)]
    out = {}
    for name in "AB":
        for i, p in enumerate(P):
            tasks = [(name, j, p) for j in range(1, 6)]
            current = tuple((A if name == "A" else B)[t] for t in p)
            fresh = minimum(tasks)
            post = minimum([("I", 6, current)])
            timeline = [0] * 5
            for j in range(5):
                timeline[j] = sum(split(m, p) for m in menu[name, j + 1])
            out[name + str(i)] = [fresh, post, timeline]
        out[name + "all"] = minimum([(name, j, p) for j in range(1, 6) for p in P])
    # Can a panel serve any two such histories and still fail on three?
    tests = []
    for n in "AB":
        T = [(n, j, p) for p in P for j in range(1, 6)]
        masks = [
            sum(split(u, p) << i for i, u in enumerate(menu[a, b])) for a, b, p in T
        ]
        for x, y, z in combinations(range(len(T)), 3):
            a, b, c = masks[x], masks[y], masks[z]
            if a & b and b & c and c & a and not a & b & c:
                tests.append(
                    [
                        T[x],
                        T[y],
                        T[z],
                        [((k & -k).bit_length() - 1) for k in (a & b, b & c, c & a)],
                    ]
                )
    return {"cuts": out, "triple": tests[:5], "count": len(tests)}


def run():
    return {"primitive": primitive(), "panel": panel()}


if __name__ == "__main__":
    emit(run)
