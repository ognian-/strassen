"""Admissible paths on raw integer clocks, using exact intervals for all odd steps."""

from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import product

from ..fiftyfive.ringhistory import observations
from ..lv_pilot.radius import word

HALF = Q(1, 2)
FULL = ((-HALF, HALF),)
SYMBOLS = tuple(range(4))


def shifts(i, j):
    return [k for k in range(-2, 3) if (k + 3 * i - 2 * j) % 4 == 0]


def union(parts):
    out = []
    for a, b in sorted(parts):
        if a >= b:
            continue
        if out and out[-1][1] > a:
            l, r = out.pop()
            out.append((l, max(b, r)))
        else:
            out.append((a, b))
    return tuple(out)


@cache
def next_state(source, h, j):
    return union(
        (max(-HALF, (3 * a + d) / 2), min(HALF, (3 * b + d) / 2))
        for a, b in source
        for d in shifts(h, j)
    )


def possible(request):
    steps = []
    for item in request:
        row = {}
        for j in SYMBOLS if item is None else (item,):
            cell = (
                FULL
                if not steps
                else union(
                    I for h, old in steps[-1].items() for I in next_state(old, h, j)
                )
            )
            if cell:
                row[j] = cell
        if not row:
            return None
        steps.append(row)
    v = min(steps[-1])
    a, b = steps[-1][v][0]
    theta = (a + b) / 2
    r = v
    bits = [v]
    for k, row in enumerate(steps[-2::-1], 3):
        q = 2**k
        prev = next(
            (i, d, (2 * theta - d) / 3)
            for i, parts in row.items()
            for d in shifts(i, v)
            if any(a < (2 * theta - d) / 3 < b for a, b in parts)
        )
        v, d, theta = prev
        r = (2 * r - d) * pow(3, -1, q) % q
        assert r % 4 == v
        bits.append(v)
    return list(reversed(bits)), r, theta


def realize(request):
    bits, r, theta = possible(request)
    L = len(bits)
    mod = 4**L
    h = L + 2
    while True:
        S = r + 2**h - theta
        n = int(4 * S * S // mod + 1) * mod - 1
        assert all(word(n, 2 * L))
        if all(
            list(observations(n, step * (L - 1), ordinary, c, 4)[::step]) == bits
            for ordinary, c in product((False, True), (1, 2))
            for step in [4 if ordinary else 2]
        ):
            return n
        h += 1


def critical(n):
    q = -HALF
    w = []
    out = []
    for j in range(n):
        if q > 0:
            failed = [*w, 3, 1]
            assert not possible(failed)
            if possible(failed[1:]) and possible(failed[:-1]):
                for i in range(len(failed)):
                    prev = failed[i]
                    failed[i] = None
                    if possible(failed):
                        failed[i] = prev
                out.append((len(failed), sum(x is not None for x in failed), failed))
        w.append(1 if q > 0 else 3)
        q = (3 * q + (-1 if q > 0 else 1)) / 2
    return out


def traces(depth):
    # Every active endpoint through this test is a multiple of 1/H.
    H = 1 << (depth + 6)
    allowed = [[shifts(i, j) for j in (0, 1)] for i in SYMBOLS]

    @cache
    def advance(source, i, j):
        return union(
            (max(-H, (3 * a + d * 2 * H) // 2), min(H, (3 * b + d * 2 * H) // 2))
            for a, b in source
            for d in allowed[i][j]
        )

    db = {}

    @cache
    def right(state, h, future):
        if not state:
            return -1
        if future == 1:
            return sum(
                1 << j
                for j in (0, 1)
                if any(
                    3 * a + 2 * d * H < 2 * H and 3 * b + 2 * d * H > -2 * H
                    for a, b in state
                    for d in allowed[h][j]
                )
            )
        x = advance(state, h, 0)
        y = advance(state, h, 1)
        sig = (
            right(x, 0, future - 1),
            right(y, 1, future - 1),
            right(x, 2, future - 1),
            right(y, 3, future - 1),
        )
        names = db.setdefault(future, {})
        return names.setdefault(sig, len(names))

    rows = Counter({(((-H, H),), h): 1 for h in SYMBOLS})
    record = []
    for i in range(1, depth + 1):
        traces = [len({right(cell, h, f) for cell, h in rows}) for f in (1, 2, 4, 6)]
        record.append([i, sum(rows.values()), len(rows), traces])
        after = Counter()
        for (cell, h), n in rows.items():
            for j in SYMBOLS:
                v = advance(cell, h, j % 2)
                if v:
                    after[v, j] += n
        rows = after
    right.cache_clear()
    advance.cache_clear()
    return record


def run(times, inputs):
    tests = critical(48)
    size, n, pattern = max(tests, key=lambda x: (x[1], -x[0]))
    hits = []
    for i, h in enumerate(pattern):
        if h is None:
            continue
        t = pattern.copy()
        t[i] = None
        hits.append([i, realize(t)])
    return {
        "size": size,
        "arity": n,
        "assignment": pattern,
        "delete": hits,
        "cores": [v[:2] for v in tests],
        "rights": traces(10),
    }
