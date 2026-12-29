"""Four actual clock addresses, on the line and on the cyclic ring."""

from itertools import product
from math import prod

from ..fiftysix import compasspairs as c
from ..fiftysix import slotguard as guard
from .doublepower import delta, rot


def dwell(w, d):
    return tuple(x for x in w for _ in range(d))


def pattern(w, marks):
    n = len(w)
    return sum((prod(w[(i + j) % n] for j in marks) < 0) << i for i in range(n))


def set_bits(m):
    while m:
        yield (m & -m).bit_length() - 1
        m &= m - 1


def usable(n, I, T):
    P = I
    for j in T:
        P &= rot(I, n, n - j)
    return P


def sufficient(P, D, E, loss):
    for d in D:
        hit = P & d
        if not hit:
            return False
        if loss:
            i = (hit & -hit).bit_length() - 1
            if any(hit & f == 0 for f in E[i]):
                return False
    return True


def exclude(n, T):
    allowed = [~sum(1 << ((u - t) % n) for t in T) for u in range(n)]
    return [[allowed[(i + t) % n] for t in T] for i in range(n)]


def evidence(n, A, B, T, hidden):
    if not hidden:
        return [A ^ B]
    return sorted(
        {rot(A, n, i) ^ rot(B, n, j) for i in range(n) for j in range(n)},
        key=lambda q: (q.bit_count(), q),
    )


def price(n, T, D, loss):
    E = exclude(n, T)
    # The observer pays for all steps. A site loss removes its labelled
    # value for the whole trip. Intermediate visits carry no extra fee.
    line = free = None
    cyc = []
    if not sufficient((1 << n) - 1, D, E, loss):
        return None
    for b in range(n):
        X = usable(n, (2 << b) - 1, T)
        P = X & ((1 << (n - max(T))) - 1)
        if sufficient(P, D, E, loss):
            line = [b, P]
            break
    anonymous = len(D) > 1
    for width in range(n):
        X = usable(n, (2 << width) - 1, T)
        full = width == n - 1
        if anonymous:
            if not sufficient(X, D, E, loss):
                continue
            R = range(width + 1)
        else:
            R = [
                i for i in range(width + 1) if sufficient(rot(X, n, n - i), D, E, loss)
            ]
        for a in R:
            b = width - a
            # Starting at zero, cover [-a,b], then stop or return.
            path = width + min(a, b)
            cost = 2 * width
            if full:
                cost = n
            P = rot(X, n, n - a)
            cyc.append([path, cost, a, b, P])
        if free is None:
            for i in range(1 if anonymous else n):
                P = rot(X, n, i)
                if sufficient(P, D, E, loss):
                    free = [width, i, P]
                    break
        if anonymous and cyc:
            break
    assert cyc
    forward = next(
        (i for i in range(n) if sufficient(usable(n, (2 << i) - 1, T), D, E, loss)),
        None,
    )
    close = min(cyc, key=lambda q: (q[1], q[0], q))
    if close[1] > n:
        # A compulsory full lap is always available.
        close = [n, n, 0, n - 1, (1 << n) - 1]
    return [min(cyc), close, line, free, forward]


def actual(w, v, h, last):
    n = len(w)
    T = (0, 1, h, h + last)
    A, B = [pattern(q, T) for q in (w, v)]
    a, b = [sum(t << i for i, t in enumerate([int(x < 0) for x in z])) for z in (w, v)]
    for x, y in ((a, A), (b, B)):
        q = 0
        for t in T:
            q ^= rot(x, n, n - t)
        assert q == y
    # On a ring with every other position a compulsory 3, charges double.
    for t, X in ((w, A), (v, B)):
        z = [v for x in t for v in (x + 3, 3)]
        assert all(
            prod(z[2 * ((i + p) % n)] - 3 for p in T) == 1 - 2 * (X >> i & 1)
            for i in range(n)
        )
    out = [
        price(n, T, evidence(n, A, B, T, hidden), loss)
        for hidden, loss in product((False, True), repeat=2)
    ]
    return [T, 2 * (B.bit_count() - A.bit_count()), [A, B], out]


def study(w, v):
    n = len(w)
    assert w[-1] == v[-1] == -1 and c.power(w) == c.power(v)
    D = delta(c.power(c.alt(w)), c.power(c.alt(v)))
    h = next(i for i, x in enumerate(D) if x)
    readings = [actual(w, v, p, e) for p, e in ((h, 1), (h, 2), (2 * h, 1))]
    gap = c.formula(D)
    shifts = guard.compare(w, v)
    for k, i in ((h, 0), (2 * h, 2)):
        assert readings[i][1] == D[k]
    # One different endpoint choice and a lost neighbor, counted separately.
    reversed_sign = tuple(-x for x in w)
    assert pattern(reversed_sign, readings[0][0]) == pattern(w, readings[0][0])
    wrong = w[:-1] + (-w[-1],)
    assert sum(wrong) == 2
    shifted = w[-1:] + w[:-1]
    assert c.power(c.alt(shifted)) == c.power(c.alt(w))
    cut = readings[0][0]
    return {
        "size": n,
        "h": h,
        "D": [[i, z] for i, z in enumerate(D) if z],
        "pressure": str(gap),
        "guard": shifts,
        "endpoints": [pattern(x, cut) for x in (shifted, wrong, reversed_sign)],
        "readings": readings,
    }


def run(times, inputs):
    w, v = c.least(16)
    results = [study(dwell(w, d), dwell(v, d)) for d in (1, 3, 4)]
    results.append(study(*c.pair(1)))
    for row, h, sign, gs in zip(
        results, (3, 9, 12, 4), (-1, -1, -1, 1), (1, 1, -1, 1), strict=True
    ):
        assert row["h"] == h and row["pressure"].startswith("-") == (sign == -1)
        assert row["guard"]["difference"] * gs > 0
    return results
