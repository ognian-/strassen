"""The two exceptional periods in the slope-two reconstruction proof."""

from math import gcd


def cut(t, s):
    return set(range(-5 - 2 * t, -s - t)), set(range(-5 - s, 0))


def shifts(t, s):
    I, J = cut(t, s)
    D = {i - j for i in I | {z - 3 * t for z in J} for j in I | J if (i - j) % 2 == 0}
    # p>=96. For t=2 both positive shifts X,Y sum to P-6.
    # For -2 each is at most P+2. Zero steps identify the exchange.
    return sorted(
        y
        for y in D
        if y not in (0, -3 * t) and (y > 0 or y <= -8 if t == 2 else y <= 2 or y >= 4)
    )


def graph(I, J, x, y, lo, hi, cyclic=False):
    a = {k: k for k in range(lo, hi + 1)}

    def root(k):
        while a[k] != k:
            a[k] = a[a[k]]
            k = a[k]
        return k

    for step, holes in ((x, I), (y, J)):
        if cyclic:
            holes = {v % (hi + 1) for v in holes}
        for i in a:
            j = (i + step) % (hi + 1) if cyclic else i + step
            if j in a and i not in holes:
                a[root(j)] = root(i)
    return {i: root(i) for i in a}


def finite(t, s):
    rows = []
    for p in range(12, 96, 6):
        P = p + t
        choices = []
        for Y in range(2, p - t + s + 1, 2):
            X = P - 3 * t - Y
            if not (0 < X <= p - s) or gcd(P, X, Y) != 2:
                continue
            if X % P == 0 or Y % P == 0:
                continue
            v = graph(*cut(t, s), -X, Y, 0, P - 1, True)
            assert all(v[i] == v[i % 2] for i in v)
            choices.append(Y)
        rows.append([p, choices])
    return rows


def line(t, s):
    rows = []
    for y in shifts(t, s):
        x = y + 3 * t
        v = gcd(x, y)
        assert v in (2, 6)
        g = graph(*cut(t, s), x, y, -32, 32)
        missed = [i for i in range(-22, 23) if g[i] != g[i + v]]
        assert len({i % 2 for i in missed}) == len(missed)
        # Away from the omitted arcs use a translated copy of this short path.
        z = graph(set(), set(), x, y, -10, 10)
        assert z[0] == z[v]
        rows.append([y, x, v, missed])
    return rows


def run(times, inputs):
    result = []
    for t in (-2, 2):
        for s in range(-1, t // 2 + 1):
            result.append([t, s, finite(t, s), line(t, s)])
    return result
