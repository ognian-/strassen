"""Integer-labelled path membership versus first join on an actual budget."""

from collections import Counter, defaultdict
from itertools import product
from math import ceil, log
from random import Random

from ..collatz_pilot import affine, replay, step


def spine(x):
    path = {}
    cost = 0
    while x != 1:
        assert x not in path
        path[x] = cost
        x, a = step(x)
        cost += 1 + a
    return path | {1: cost}


def identity(k, t):
    # A finite sample. Stop each prospective suffix on time, no deduction
    # from a missing target. First arrival is cached by the literal endpoint.
    limit = 3**k
    q = 3**t
    clock = ceil(10.46 * log(q)) + 7
    bank = defaultdict(list)
    timed = 0
    lifted = 0
    for v in range(5, limit, 2):
        if not v % 3:
            continue
        x = v
        cost = 0
        while x != 1 and cost < clock:
            x, a = step(x)
            cost += a + 1
        if x != 1 or cost > clock:
            continue
        timed += 1
        x = v
        route = []
        for i in range(k):
            a = 2 if x % 3 == 1 else 1
            while (((x << a) - 1) % 9 == 0) != (i == k - 1):
                a += 2
            x = ((x << a) - 1) // 3
            route.append(a)
        w = tuple(reversed(route))
        s, c = affine(w)
        if not (x < 6 * q and s + k + cost <= clock):
            continue
        lifted += 1
        assert (v << s) - c == 3**k * x
        replay(x, w, v)
        bank[s + k, cost].append((x, v))
    key = max(bank, key=lambda key: len(bank[key]))
    rows = bank[key]
    # The paths supplied to the receiver all continue to 1.
    # Record how many distinct answer vectors survive as the join clock grows.
    track = []
    roots = [spine(v) for x, v in rows]
    assert len({x for x, v in rows}) == len(rows)
    for lag in sorted({0, 1, 2, 4, 8, key[1] // 2, key[1]}):
        if lag > key[1]:
            continue
        groups = Counter()
        for path in roots:
            point = next(y for y, d in reversed(path.items()) if d <= lag)
            groups[point] += 1
        track.append(
            [
                lag,
                len(groups),
                sum(c * c for c in groups.values()),
                max(groups.values()),
            ]
        )
    assert track[0][1] == len(rows) and track[-1][1] == 1
    if len(rows) <= 500:
        for i, (x, v) in enumerate(rows):
            p = spine(x)
            assert p[v] == key[0]
            joins = [min(d for h, d in p.items() if h in b) for b in roots]
            assert [j for j, d in enumerate(joins) if d <= key[0]] == [i]
            for lag, n, z, m in track:
                assert sum(d <= key[0] + lag for d in joins) == sum(
                    next(h for h, d in reversed(b.items()) if d <= lag) in p
                    for b in roots
                )
    return dict(
        k=k, t=t, clock=clock, suffix=timed, fit=lifted, cut=key, rows=rows, lag=track
    )


def digits(t, sign, h):
    q = 3**t
    vals = []
    x = 3
    for _ in range(q):
        v = x
        state = 0
        for i in range(h + 1):
            if v == 1:
                state |= 1
            if v == 5:
                state |= 2
            if state == 3 or (sign < 0 and state):
                break
            v = 3 * v + sign if v & 1 else v // 2
        vals.append(state)
        x = (64 * x + 21) % (6 * q)

    def layers(row):
        def pairs(d):
            count = 0
            for i in range(d):
                block = row[i::d]
                x = block.count(3)
                count += (x + block.count(1)) * (x + block.count(2))
            return count

        p = [pairs(3**r) for r in range(t - 3, t + 1)]
        return [[a - b, q * 2 * 3 ** (2 - j)] for j, (a, b) in enumerate(zip(p, p[1:]))]

    tally = Counter(vals)
    a, d, e = tally[1] + tally[3], tally[2] + tally[3], tally[3]
    real = layers(vals)
    Random(30000 + t).shuffle(vals)
    separate = [1 if i % 3 == 0 else 2 if i % 3 == 1 else 0 for i in range(q)]
    assert not any(n for n, b in layers(separate))
    return dict(
        t=t,
        sign=sign,
        h=h,
        sizes=[a, d, e],
        field=[q * (q - 1) - e * (q - 1), q * (q - 1) - a * d + e],
        layers=real,
        permuted=layers(vals),
    )


def code(t):
    # Scalar letters over F4. The exponent of a cubic character is a trit.
    # The three-term sum gives a diagonal entry testing one linear projection.
    rng = Random(31100 + t)
    rows = [[int(i == j) for i in range(t)] for j in range(t)]
    rows.extend([[rng.randrange(3) for _ in range(t)] for _ in range(8 * t)])
    q = 3**t

    def response(x):
        return tuple(sum(a * b for a, b in zip(x, r)) % 3 for r in rows)

    table = {x: response(x) for x in product(range(3), repeat=t)}
    assert len(set(table.values())) == q
    if t <= 3:
        for x, u in table.items():
            for y, v in table.items():
                assert table[tuple((a + b) % 3 for a, b in zip(x, y))] == tuple(
                    (a + b) % 3 for a, b in zip(u, v)
                )
    charged = [v.count(0) for x, v in table.items() if any(x)]
    return dict(
        t=t,
        workspace=len(rows),
        letters=2 * len(rows),
        templates=q,
        rank_max=max(charged),
        hist=sorted(Counter(charged).items()),
        forms=rows,
    )


def run(times, inputs):
    return dict(
        cuts=[
            identity(k, t) for k in (6, 8, 10, 11) for t in (k, (3 * k + 1) // 2, 2 * k)
        ],
        cyclic=[
            digits(t, sign, h)
            for t in (7, 9, 11)
            for sign in (1, -1)
            for h in (32, ceil(10.46 * log(3**t)) + 7, 512)
        ],
        tests=[code(t) for t in range(2, 9)],
    )
