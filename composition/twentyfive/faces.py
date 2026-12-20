"""Minimum mod-eight corrections and their labelled mod-sixteen extensions."""

import json
from collections import Counter
from functools import cache
from itertools import chain, combinations_with_replacement
from time import perf_counter

from ..campaign24 import ARCHIVE
from ..twelve import union as u
from ..twentyfour import faces as old


def positions(mask):
    while mask:
        t = mask & -mask
        yield t.bit_length() - 1
        mask -= t


def planes(v):
    return u.parity(v), u.parity([t >> 1 for t in v])


def plus(a, b):
    return a[0] ^ b[0], a[1] ^ b[1] ^ (a[0] & b[0])


def solver(columns):
    pivots = {}
    kernel = [0]
    for i, (v, h) in enumerate(columns):
        x = 1 << i
        while v:
            t = v & -v
            if t not in pivots:
                pivots[t] = v, x
                break
            a, b = pivots[t]
            v ^= a
            x ^= b
        else:
            kernel.extend([r ^ x for r in kernel])

    @cache
    def solutions(right):
        x = 0
        while right:
            t = right & -right
            if t not in pivots:
                return ()
            a, b = pivots[t]
            right ^= a
            x ^= b
        vals = [x ^ j for j in kernel]
        c = min(r.bit_count() for r in vals)
        return tuple(sorted(r for r in vals if r.bit_count() == c))

    return solutions, len(pivots), len(kernel)


def swap(m):
    return m ^ ((3 << 25) if (m >> 25) in (1, 2) else 0)


def codes(a, b, base, rhs, solve):
    @cache
    def layer(v):
        out = []
        for s, x in enumerate((0, a[0], b[0], a[0] ^ b[0])):
            out.extend(q | (s << 25) for q in solve(v ^ x))
        if not out:
            return ()
        cost = min(m.bit_count() for m in out)
        return tuple(sorted(m for m in out if m.bit_count() == cost))

    first = layer(rhs[0])
    lifts = []
    for x in first:
        residual = rhs
        for i in positions(x):
            residual = plus(residual, (base[i] if i < 25 else (a, b)[i - 25]))
        if residual[0]:
            raise ArithmeticError("not a lift")
        lifts.extend((x, y) for y in layer(residual[1]))
    if not lifts:
        return first, ()
    floor = min(y.bit_count() for x, y in lifts)
    return first, tuple((x, y) for x, y in lifts if y.bit_count() == floor)


def check(colA, colB, rows, t, examples):
    for x, y in examples:
        vector = [k + 4 * (x >> i & 1) + 8 * (y >> i & 1) for i, k in enumerate(t + [0, 0])]
        for r, a, b in zip(rows, colA, colB):
            if sum(v * w for v, w in zip(vector, (*r, a, b))) % 16:
                raise ArithmeticError("signed lift")


def run(times, inputs):
    t0 = perf_counter()
    oldpanel = json.loads((ARCHIVE / "faces.json").read_text())
    common, loops, bases, args, orders, original, labels = old.blank()
    n = 14
    if loops[n][1] != 4261015:
        raise ArithmeticError("slot")
    h, p = oldpanel["mark"], oldpanel["first"]
    assert ((h | p) >> n) & 1 == 0
    t = [(h >> i & 1) + 2 * (p >> i & 1) for i in range(26) if i != n]
    rows = [v[:n] + v[n + 1 :] for v in original]
    columns = [planes(v) for v in zip(*rows)]
    residual = [sum(x * y for x, y in zip(r, t)) for r in rows]
    if any(x % 4 for x in residual):
        raise ArithmeticError("first lift")
    rhs = planes([v // 4 for v in residual])
    solve, rank, kernel = solver(columns)
    if solve(rhs[0]):
        raise ArithmeticError("old obstruction")
    orders = list(chain.from_iterable(orders))[: len(rows)]
    names = [[] for _ in range(166)]
    for a, i, j, k in oldpanel["members"]:
        names[i].append(a)
        if (
            oldpanel["prices"][j].index(min(oldpanel["prices"][j])) != 9
            or oldpanel["prices"][j].count(min(oldpanel["prices"][j])) != 1
        ):
            raise ArithmeticError("pair")
    actual = [old.column(v[0], orders) for v in names]
    actual.append(tuple(row[n] for row in original))
    names.append([4261015])
    proof = common["proof"]
    signed = []
    for i, c in enumerate(actual):
        v = sum(z * c[labels.index(tuple(k))] for k, z in zip(proof["rows"], proof["dual"]))
        signed.append(v)
        if i < 166 and (v != oldpanel["outcomes"][i][0] or v % 2 != 1):
            raise ArithmeticError("old sign")
        if i == 166 and v % 4:
            raise ArithmeticError("residual")
    directions = list(map(planes, actual))
    if len(set(q[0] for q in directions)) != 167:
        raise ArithmeticError("column")
    single = [codes(a, (0, 0), columns, rhs, solve) for a in directions]
    times["input"] = perf_counter() - t0
    t0 = perf_counter()
    answers = []
    classes = Counter()
    event = [Counter(), Counter()]
    examples = {}
    verified = 0
    for i, j in combinations_with_replacement(range(len(names)), 2):
        mass = len(names[i]) * len(names[j]) if i != j else len(names[i]) * (len(names[i]) - 1) // 2
        if not mass:
            continue
        A, B = directions[i], directions[j]
        forward = codes(A, B, columns, rhs, solve)
        reverse = codes(B, A, columns, rhs, solve)
        if (
            tuple(sorted(swap(x) for x in reverse[0])) != forward[0]
            or tuple(sorted((swap(x), swap(y)) for x, y in reverse[1])) != forward[1]
        ):
            raise ArithmeticError("order")
        if j == 166:

            def original_mask(x):
                return (
                    (x & 16383)
                    | ((x >> 26) << 14)
                    | (((x >> 14) & 2047) << 15)
                    | ((x >> 25 & 1) << 26)
                )

            if sorted(map(original_mask, forward[0])) != oldpanel["outcomes"][i][1][0][1]:
                raise ArithmeticError("one control")
        # Count common optimal completions, checking restriction in each order.
        profile = []
        for d, (prev, other, full) in enumerate(zip(single[i], single[j], forward)):

            def restrict(entry, right):
                def one(x):
                    return (swap(x) if right else x) & ((1 << 26) - 1)

                if d:
                    return tuple(map(one, entry))
                return one(entry)

            left = {v for v in full if restrict(v, False) in prev}
            right = {v for v in full if restrict(v, True) in other}
            detail = (
                len(prev) > 0,
                len(other) > 0,
                len(full) > 0,
                bool(left),
                bool(right),
                bool(left & right),
            )
            profile.append(detail)
            event[d][detail] += mass
            key = (d, detail)
            if key not in examples:
                examples[key] = [d, detail, i, j, prev, other, full]
        if forward[1]:
            check(actual[i], actual[j], rows, t, forward[1])
            verified += len(forward[1])
        classes[
            (
                forward[0][0].bit_count() if forward[0] else -1,
                forward[1][0][1].bit_count() if forward[1] else -1,
            )
        ] += mass
        answers.append([i, j, mass, *forward])
    times["pairs"] = perf_counter() - t0
    return dict(
        remove=[old.F[0], 4261015],
        mark=t,
        rank=rank,
        kernel=kernel,
        first=oldpanel["original"],
        types=[[a[0], len(a), s, *single[i]] for i, (a, s) in enumerate(zip(names, signed))],
        classes=[[*k, v] for k, v in sorted(classes.items())],
        prefixes=[[[*k, v] for k, v in sorted(e.items())] for e in event],
        examples=list(examples.values()),
        answers=answers,
        checked=verified,
    )
