"""Prices and common actions of the synchronous anonymous controllers."""

from collections import Counter
from itertools import product

from ..lvii_pilot.calendar import Clock, is_product, is_sum, quotient_product


def scripts(steps, q, k, home):
    # Literal actions on named inputs. A mask of size two admits both
    # serializations. At release, any unfinished laps may interleave.
    initial = [0] * 3
    x, y = k, 1 - k
    blocks = []

    def tick(i):
        initial[i] += 1
        return initial[i] % steps[i] == 0

    while True:
        blocks.append((1 << x) | 4)
        l = tick(x)
        r = tick(2)
        if q:
            if l:
                blocks.append(1 << y)
                if tick(y):
                    break
            if r:
                break
        elif r:
            break
        elif l:
            if x != k:
                break
            x = y
    drain = tuple((-a) % b if home else 0 for a, b in zip(initial, steps, strict=True))
    return sum(initial) + sum(drain), blocks, drain


def language(A, st):
    _, blocks, _ = A
    j, missing, extra = st
    if missing:
        return {missing: (j, 0, extra)}
    if j < len(blocks):
        v = blocks[j]
        return {i: (j + 1, v ^ i, extra) for i in (1, 2, 4) if i & v}
    return {
        1 << k: (j, 0, extra[:k] + (h - 1,) + extra[k + 1 :])
        for k, h in enumerate(extra)
        if h
    }


def depth(A, B):
    C = {((0, 0, A[2]), (0, 0, B[2]))}
    last = 0
    for t in range(min(A[0], B[0]) + 1):
        if not C:
            break
        last = max(last, t)
        D = set()
        for u, v in C:
            if not u[1] and not v[1] and u[0] == len(A[1]) and v[0] == len(B[1]):
                last = max(last, t + sum(map(min, u[2], v[2])))
            else:
                x, y = language(A, u), language(B, v)
                D.update((x[i], y[i]) for i in x.keys() & y.keys())
        C = D
    return last


def formula(s, i, j, home):
    if i != j:
        return 1
    x, y, r = s[i], s[1 - i], s[2]
    if r <= x:
        return x + r if home else 2 * r
    if y == 1:
        return x + 1 + r if home else 2 * x + 1
    return 2 * x + 2


def prices(s, k, home):
    u, v, r = s[k], s[1 - k], s[2]
    t = min(u * v, r)
    if not home:
        return 2 * min(u + v, r), 2 * t + t // u
    return r + u + (v if r > u else 0), r + ((t + u - 1) // u) * u + (
        v if t >= u else 0
    )


def panel(s, home):
    A, B = [[scripts(s, q, i, home) for i in range(2)] for q in range(2)]
    for k in range(2):
        assert (A[k][0], B[k][0]) == prices(s, k, home)
    x, y = min(v[0] for v in A), min(v[0] for v in B)
    D = [[depth(a, b) for b in B] for a in A]
    assert all(
        D[i][j] == formula(s, i, j, home) for i, j in product(range(2), repeat=2)
    )
    t = max(
        D[i][j] for i, j in product(range(2), repeat=2) if A[i][0] == x and B[j][0] == y
    )
    regret = min(max(a[0] - x, b[0] - y) for a, b in zip(A, B, strict=True))
    m, n = sorted(s[:2], reverse=True)
    conflict = home and s[2] == n and m > n
    assert (t == 1) == conflict
    assert regret == (min(n, m - n) if conflict else 0)
    return t, regret, x, y, D[0][0]


def fault(s, q, o):
    # Counts of individually missed true flags, by role and verdict after
    # the miss. Every location among the eligible inner laps delays the
    # putative product by exactly one inner lap.
    m, n, r = s[o], s[1 - o], s[2]
    u = m * n if q else m + n
    return (
        ((min(r, u) // m if q else int(r >= m)), r == u + m),
        (int(r >= u), r == (2 * u if q else u + n)),
        (int(r <= u), 2 * r == u),
    )


def play(clock, steps, q, k, failure=None):
    tt = [clock.translations[clock.blocks[clock.layer[v]][0]] for v in steps]
    flags = [clock.zero] * 3
    turns = [0] * 3
    visits = []

    def move(n):
        flags[n] = tt[n][flags[n]]
        event = flags[n] is clock.zero
        turns[n] += event
        missed = event and failure == (n, turns[n])
        visits.append([n, int(event), int(missed)])
        return event and not missed

    i, j = k, 1 - k
    while True:
        x = move(i)
        r = move(2)
        if q:
            if x and move(j):
                return r, visits
            if r:
                return False, visits
        elif x and i != k or r:
            return x and r and i != k, visits
        elif x:
            i = j


def board(N, seed):
    clock = Clock(N, seed)
    names = sorted(clock.layer)
    wt = Counter(clock.orders)
    delays = [Counter(), Counter()]
    issues = []
    changes = Counter()
    witnesses = {}
    sensor = Counter()
    fixed = [[0, 0], [0, 0]]
    data = []
    for s in product(names, repeat=3):
        a, b, r = s
        w = wt[a] * wt[b] * wt[r]
        t = [clock.translations[clock.blocks[clock.layer[v]][0]] for v in s]
        assert is_sum(clock.zero, *t) == (a + b == r)
        assert is_product(clock.zero, *t) == (a * b == r)
        for k in range(2):
            u, v = s[k], s[1 - k]
            subgroup = {
                clock.translations[j][clock.zero]
                for j, m in enumerate(clock.orders)
                if not v % m
            }
            included = not r % v
            assert quotient_product(clock.zero, t[k], t[2], included, subgroup) == (
                u * v == r
            )
            sensor["consult"] += w
            if included:
                checks = min(u, r // v)
                sensor["open"] += 2 * checks * w
                sensor["member"] += checks * w
                sensor["home"] += (u + r) * w
            for q in range(2):
                valid = (a * b if q else a + b) == r
                for role, (n, answer) in enumerate(fault(s, q, k)):
                    if not n:
                        continue
                    changes[q, role, int(valid), int(answer)] += n
                    key = (q, int(answer), role)
                    if answer != valid and key not in witnesses:
                        i = [k, 1 - k, 2][role]
                        out, logs = play(clock, s, q, k, (i, n))
                        assert out == answer and any(x == 1 for _, _, x in logs)
                        witnesses[key] = [s, k, n, logs]
        result = []
        for h in range(2):
            d, g, v, z, f = panel(s, h)
            for i, cost in enumerate(prices(s, 0, h)):
                fixed[h][i] += w * cost
            delays[h][d] += w
            if g:
                issues.append([s, d, g, w])
            result.append((d, v, z, f))
        data.append([a, b, r, w, *result])
    assert sum(delays[0].values()) == sum(delays[1].values()) == N**3
    return {
        "size": N,
        "layers": names,
        "conflicts": issues,
        "weight": sum(t[-1] for t in issues),
        "worst": max(issues, key=lambda t: t[2]),
        "delays": [sorted(z.items()) for z in delays],
        "price_totals": [
            [sum(z[3] * z[h][k] for z in data) for k in range(4)] for h in (4, 5)
        ],
        "sensor": dict(sorted(sensor.items())),
        "left_first": fixed,
        "misses": [[*k, v] for k, v in sorted(changes.items())],
        "examples": [[*k, *v] for k, v in sorted(witnesses.items())],
    }


def run(times, inputs):
    return [board(n, 57134 + j) for j, n in enumerate((36, 60, 70, 308))]
