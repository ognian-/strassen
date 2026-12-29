"""Fixed versus reactive literal winding probes at the two new lengths."""

from ..fortyseven.common import get
from .reflected import exact, moves

REQUIRES = ("reflected",)


def terminals(k, q, R):
    a, b = q
    if k % 2 == 0:
        yield (b, a), ()
        return
    for d in (-1, 1):
        m = k + b - 2 * a - d
        if not m % 2 and (m // 2, b) in R:
            yield (m // 2, b), (d,)


def unique_hole(k, j):
    # First restrict individual paths to records with some possible partner.
    h = k // 2
    R = [{(0, 0)}]
    for _ in range(h):
        R.append({t for q in R[-1] for d, t in moves(k, q)})
    last = {q: [(t, m) for t, m in terminals(k, q, R[h]) if t in R[h]] for q in R[h]}
    good = {q for q, L in last.items() if L}
    book = [None] * h
    for i in reversed(range(h)):
        P = {q: [(d, t) for d, t in moves(k, q) if t in good] for q in R[i]}
        book[i] = {q: row for q, row in P.items() if row}
        good = set(book[i])
    dead = set()

    def descend(i, l, r):
        if i == h:
            return next((d for target, d in last[l] if target == r), None)
        if (i, l, r) in dead:
            return None
        for a, p in book[i].get(l, []):
            for b, q in book[i].get(r, []):
                if i < j and a != b:
                    continue
                if (abs(a - b) == 2) != (i == j):
                    continue
                tail = descend(i + 1, p, q)
                if tail is not None:
                    return (a,) + tail + (b,)
        dead.add((i, l, r))
        return None

    d = descend(0, (0, 0), (0, 0))
    return d, len(dead)


def expand(k, d, pay):
    x = [0] * k
    y = x.copy()
    for i in range(k // 2):
        j = k - 1 - i
        t = next(
            v
            for a in range(16)
            if (v := [a >> e & 1 for e in range(4)])
            if v[1] + v[2] - 1 == d[i] and v[0] + v[3] - 1 == d[j]
            if not (pay >> i & 1 and v[0] != v[1])
            if not (pay >> j & 1 and v[2] != v[3])
        )
        x[i], y[i], x[j], y[j] = t
    if k % 2:
        i = k // 2
        x[i] = y[i] = int(d[i] == 1)
    assert x != y and [x[k - 1 - i] + y[i] - 1 for i in range(k)] == list(d)
    u, a = exact(k, x)
    v, b = exact(k, y)
    assert a == b and u != v
    return ["".join(map(str, w)) for w in (x, y)]


def run(times, inputs):
    result = []
    data = get("reflected", inputs)
    for k, m, lower, cap in data["palindromes"]:
        if lower != cap - 1:
            continue
        j = next(i for i in range(cap) if not m >> i & 1)
        d, n = unique_hole(k, j)
        q = None
        if d:
            h = sum(1 << (k - 1 - i) for i in range(cap) if i != j)
            q = [d, expand(k, d, m), expand(k, d, h)]
        result.append([k, j, n, lower + int(d is not None), q])
    return result
