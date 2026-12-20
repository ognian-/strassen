"""An extra operator on equal first-appearance histories and priced resets."""

import json
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, product
from math import factorial
from time import perf_counter

from ..campaign24 import ARCHIVE
from ..twentyfour import chiral as old
from ..twentyfour import pascal
from . import pascal as probes


def matrices(n, D):
    def embed(x, y, z):
        A = [0] * (n * n)
        A[0], A[1], A[n + 1] = x, y, z
        return tuple(A)

    diagonal, L, R = embed(1, 0, 1), embed(0, 0, 1), embed(0, 1, 1)
    return (diagonal, L, R, tuple(x + y for x, y in zip(diagonal, D)))


def add(a, b, c=1):
    return tuple(x + c * y for x, y in zip(a, b))


@cache
def bracket(n, a, b):
    return tuple(
        sum(a[i * n + h] * b[h * n + j] - b[i * n + h] * a[h * n + j] for h in range(n))
        for i in range(n)
        for j in range(n)
    )


def difference(n, D, m, pos):
    """Dynamic signed sum of left combs at a fixed marker position."""
    W = matrices(n, D)
    zero = (0,) * len(D)
    root = (0, 0, 0, 0)
    state = {root: None}
    for t in range(4 * m + 1):
        if t == pos:
            state = {s: bracket(n, v, D) if t else D for s, v in state.items()}
        if t == 4 * m:
            break
        other = {}
        for s, v in state.items():
            for i, h in enumerate(s):
                if h == m:
                    continue
                key = tuple(x + int(j == i) for j, x in enumerate(s))
                c = 1 if h > 0 else (-1) ** sum(bool(x) for x in s[i + 1 :])
                w = W[i] if v is None else bracket(n, v, W[i])
                other[key] = add(other.get(key, zero), w, c)
        state = other
    return state[(m,) * 4]


def literal(n, D, m, pos):
    W = matrices(n, D)
    totals = [(0,) * len(D)] * 2
    for word in pascal.words((m,) * 4):
        order = tuple(dict.fromkeys(word))
        phase = sum(x > y for x, y in combinations(order, 2)) % 2
        letters = [W[i] for i in word]
        if pos >= 0:
            letters.insert(pos, D)
        value = letters[0]
        for x in letters[1:]:
            value = bracket(n, value, x)
        totals[phase] = add(totals[phase], value)
    assert add(totals[0], totals[1], -1) == difference(n, D, m, pos)
    return totals


def scan(n, m, weight, extra):
    tested = hit = 0
    winner = None
    positions = range(4 * m + 1) if extra else (-1,)
    for support in combinations(range(n * n), weight):
        for signs in product((1, -1), repeat=weight):
            D = [0] * n**2
            for i, x in zip(support, signs):
                D[i] = x
            D = tuple(D)
            for pos in positions:
                v = difference(n, D, m, pos)
                tested += 1
                if any(v):
                    hit += 1
                    if winner is None:
                        winner = dict(D=D, pos=pos, value=v, raw=literal(n, D, m, pos))
    return dict(
        n=n, m=m, weight=weight, extra=extra, tested=tested, hit=hit, winner=winner
    )


def coupled(alpha, r, d, paths=True):
    """Minimum attaches at depth d with one held extra scalar. Return literal trees."""
    signatures = [8352, 5568, 3712]
    states = tuple(s | (v << 6) for s in old.states(6, 2) for v in range(2))
    hits = [[(m & s).bit_count() for s in range(64)] for m in range(64)]
    readings = [
        [
            [
                signatures[min(hits[m][s & 63], 2)] + alpha * (7 + (s >> 6)) * q
                for s in range(128)
            ]
            for m in range(64)
        ]
        for q in range(2)
    ]
    bad = (1000, 0, False, False)

    @cache
    def solve(E, T, left, rem, held):
        if len(E) == 1:
            return 0, 0, False, False
        if not left or len(E) > 3**left * (2 if held else 1):
            return bad
        if not rem and len(
            {(s & ~T & 63, s >> 6 if held else 0, (s & T).bit_count()) for s in E}
        ) < len(E):
            return bad
        best = bad
        for reset in (False, True):
            if reset and (not rem or not T):
                continue
            base = 0 if reset else T
            for m in range(64):
                if m & base or m.bit_count() > best[0]:
                    continue
                for mark in range(int(held) + 1):
                    if held and left == 1 and not mark:
                        continue
                    cost = m.bit_count() + mark
                    if cost >= best[0]:
                        continue
                    if not m and not mark and (reset or not T):
                        continue
                    readings0 = readings[mark][base | m]
                    groups = defaultdict(list)
                    for s in E:
                        groups[readings0[s]].append(s)
                    if len(groups) == 1:
                        continue
                    if left == 1 and len(groups) < len(E):
                        continue
                    worst = 0
                    for part in sorted(groups.values(), key=len, reverse=True):
                        v = solve(
                            tuple(part),
                            base | m,
                            left - 1,
                            rem - reset,
                            held and not mark,
                        )[0]
                        worst = max(worst, v)
                        if cost + worst >= best[0]:
                            break
                    else:
                        best = (cost + worst, m, reset, mark)
        return best

    price = solve(states, 0, d, r, True)[0]
    logs = []
    if price < 1000 and paths:
        for s in states:
            E, T, left, rem, held = states, 0, d, r, True
            trace = []
            while len(E) > 1:
                _, m, z, f = solve(E, T, left, rem, held)
                left -= 1
                rem -= z
                T = m if z else T | m
                held = held and not f
                a = readings[f][T]
                E = tuple(t for t in E if a[t] == a[s])
                trace.append((m, z, f))
            assert E == (s,) and not held
            logs.append(trace)
    states_used = solve.cache_info().currsize
    solve.cache_clear()
    return dict(cost=price, paths=logs, states=states_used)


D = (1, 0, 0, 0, 0, 1, 0, 0, 0)
AMPLITUDES = (1, 1856, 2784, 4640)
OBS = (8352, 5568, 3712)


def modrank(rows, p):
    piv = {}
    for v in rows:
        for i, b in sorted(piv.items()):
            v = [(a - v[i] * c) % p for a, c in zip(v, b)]
        j = next((k for k, x in enumerate(v) if x % p), None)
        if j is not None:
            piv[j] = [x * pow(v[j], -1, p) % p for x in v]
    return len(piv)


SIGNED = (-1, 0, 0, 0, 0, 1, 0, 0, 0)


def signed_gap(m):
    q, r = divmod(
        factorial(3 * m - 2), factorial(m) * factorial(m - 1) ** 2 * (2 * m - 1)
    )
    assert r == 0
    return (-1) ** (m + 1) * q


def bridge(m, cases, D=D, template=None):
    W = matrices(3, D)
    rows = [[0] * 24 for _ in range(2)]
    idx = {v: i for i, v in enumerate(pascal.ORDERS)}
    for w in pascal.words((m,) * 4):
        j = idx[tuple(dict.fromkeys(w))]
        a = W[w[0]]
        b = bracket(3, D, a)
        for t in w[1:]:
            a, b = bracket(3, a, W[t]), bracket(3, b, W[t])
        rows[0][j] += a[2]
        rows[1][j] += b[2]
    raw = [
        [
            sum(row[i] for i, s in enumerate(pascal.SIGNS) if s == phase)
            for phase in (1, -1)
        ]
        for row in rows
    ]
    for i, (u, v) in enumerate(raw):
        assert u - v == difference(3, D, m, i - 1)[2]
    assert raw[1][0] != raw[1][1]
    pairs = probes.scalar_rows((m,) * 4)[2]
    cells = template or probes.balanced(pairs, (4, 4, 4, 4, 4, 3))
    r = [pairs[g][i] for g, i in cells]
    all_pairs = [row for block in pairs for row in block]
    assert len(pascal.reduction(r)) == len(pascal.reduction(all_pairs)) == 23
    system = [*r, rows[1]]
    piv = pascal.reduction(system)
    bits = []
    for q in cases:
        scores = [sum(x * y for x, y in zip(row, q)) for row in system]
        assert pascal.recover(piv, scores) == q
        bits.append(abs(scores[-1]).bit_length() + 1)
    mods = [
        [
            p,
            *[
                modrank(all_pairs + extra, p)
                for extra in ([], [rows[0]], [rows[1]], rows)
            ],
        ]
        for p in (2, 3, 5, 7, 11, 13, 17, 19, 23)
    ]
    return dict(
        m=m, operators=W, D=D, raw=raw, cells=cells, rows=rows, bits=bits, mods=mods
    )


def audit(paths, alpha, r):
    seen = set()
    rules = {}
    loads = []
    for (s, q), path in zip(product(old.states(6, 2), range(2)), paths, strict=True):
        D = ((1 << 8) - 1) ^ (s << 1)
        sig = ()
        start = key = (D, 7, 0)
        T = bits = labels = reset = mark = 0
        for m, z, f in path:
            assert rules.setdefault(sig, (m, z, f)) == (m, z, f)
            labels += m.bit_count() + f
            reset += z
            mark += f
            if z:
                key, T = start, 0
            assert not m & T
            T |= m
            for j in old.c.indices(m):
                key = old.c.attach(key, j + 1, False)
            a = old.direct(6, key)
            assert a == OBS[(T & s).bit_count()]
            a += alpha * f * (7 + q)
            bits += 1 + abs(a).bit_length()
            sig = (*sig, a)
        assert sig not in seen and reset <= r and mark == 1
        seen.add(sig)
        loads.append([labels, reset, bits])
    return dict(peak=max(x[0] for x in loads), loads=loads)


def fixed(d):
    root = old.states(6, 2)
    result = []
    best = {a: (1000, ()) for a in AMPLITUDES}
    for r in range(d):
        stats = Counter()
        for cuts in combinations(range(1, d), r):
            blocks = [range(i, j) for i, j in zip((0, *cuts), (*cuts, d))]
            options = sorted(
                sum(x)
                for x in product(*[[0] + [1 << i for i in epoch] for epoch in blocks])
            )
            for cols in combinations(options, 6):
                stats["total"] += 1
                enc = [sum(3**j for j in old.c.indices(x)) for x in cols]
                code = [sum(enc[j] for j in old.c.indices(s)) for s in root]
                if len(set(code)) < len(root):
                    continue
                stats["valid"] += 1
                price = 1 + sum(x.bit_count() for x in cols)
                if price >= max(x[0] for x in best.values()):
                    continue
                masks = [
                    sum(1 << j for j, x in enumerate(cols) if x >> i & 1)
                    for i in range(d)
                ]
                readings = []
                for s in root:
                    T = 0
                    row = []
                    for i, m in enumerate(masks):
                        T = m if i in cuts else T | m
                        row.append(OBS[(s & T).bit_count()])
                    readings.append(tuple(row))
                for marker in range(d):
                    conflicts = {
                        abs(a[marker] - b[marker])
                        for a, b in combinations(readings, 2)
                        if a[:marker] + a[marker + 1 :] == b[:marker] + b[marker + 1 :]
                    }
                    for alpha in AMPLITUDES:
                        if alpha not in conflicts and price < best[alpha][0]:
                            best[alpha] = (
                                price,
                                [
                                    (m, i in cuts, int(i == marker))
                                    for i, m in enumerate(masks)
                                ],
                            )
        result.append((stats.copy(), best.copy()))
        if d == 5:
            break
    return result


def run(times, inputs):
    begin = perf_counter()
    prev = old.run({}, inputs)
    assert json.loads(json.dumps(prev)) == json.loads(
        (ARCHIVE / "chiral.json").read_text()
    )
    times["controls"] = perf_counter() - begin
    begin = perf_counter()
    tables = [
        scan(n, m, k, flag)
        for n, m, k, flag in product((2, 3), (1, 2), (1, 2), (False, True))
    ]
    check = literal(3, D, 1, 0)
    assert [v[2] for v in check] == [7, 8]
    cases = [
        row["delta"]
        for row in json.loads((ARCHIVE / "pascal.json").read_text())["steps"]
    ]
    bridge_rows = [bridge(m, cases) for m in (1, 2, 3)]
    times["current"] = perf_counter() - begin
    begin = perf_counter()
    rows = []
    f4 = fixed(4)
    for r in range(4):
        a, b = [prev[-1][mode][r] for mode in ("adaptive", "fixed")]
        d = a["depth"]
        assert d == b["depth"]
        fixed_stats, plans = fixed(5)[0] if d == 5 else f4[r]
        trials = []
        for alpha in AMPLITUDES:
            cost, path = plans[alpha]
            if cost == 1000:
                cost, path = fixed(5)[0][1][alpha]
                assert cost == 6 and d == 4
            bill = audit([path] * 30, alpha, r)
            assert bill["peak"] == cost
            if len(path) == d:
                assert bill["peak"] >= b["labels"]["labels"] + 1
            adaptive = coupled(alpha, r, d)
            verify = audit(adaptive["paths"], alpha, r)
            assert verify["peak"] == adaptive["cost"] == a["labels"]["labels"] + 1
            trials.append(
                dict(
                    alpha=alpha, fixed=path, bill=bill, adaptive=adaptive, check=verify
                )
            )
        rows.append(dict(r=r, d=d, columns=dict(fixed_stats), trials=trials))
    times["disclosure"] = perf_counter() - begin
    begin = perf_counter()
    cells = bridge_rows[0]["cells"]
    certificate = universal(cells)
    assert certificate[0] > 0 and min(certificate) >= 0
    for m in range(1, 6):
        table = shape(m)
        total, one, pairs, triple = probes.scalar_rows((m,) * 4)
        for g, t in cells:
            assert [
                x * (4 * m) * (4 * m - 1) * (4 * m - 2) * (4 * m - 3)
                for x in pairs[g][t]
            ] == [x * y * m * m for x, y in zip(table[g][t], total)]
    signed = [bridge(m, cases, SIGNED, cells) for m in (1, 2, 3)]
    gaps = [difference(3, SIGNED, m, 0)[2] for m in range(1, 9)]
    assert gaps == [signed_gap(m) for m in range(1, 9)]
    times["equal_family"] = perf_counter() - begin
    return dict(
        scans=tables,
        bridge=bridge_rows,
        controls=prev,
        panels=rows,
        newton=certificate,
        signed=signed,
        gaps=gaps,
    )


def shape(m):
    # All restricted-growth prefixes, including formal prefixes of weight zero.
    out = [[[0] * 24 for h in range(16)] for p in pascal.PAIRS]
    for w in product(range(4), repeat=4):
        seen = tuple(dict.fromkeys(w))
        if seen != tuple(range(len(seen))) or len(seen) < 2:
            continue
        ways = 24 // factorial(4 - len(seen))
        for i in seen:
            for k in range(w.count(i)):
                ways *= m - k
        assert ways % (m * m) == 0
        for j, u in enumerate(pascal.ORDERS):
            for h, (a, b) in enumerate(pascal.PAIRS):
                if w[a] != w[b]:
                    out[h][4 * u[w[a]] + u[w[b]]][j] += ways // (m * m)
    return out


def determinant(rows):
    a = [list(v) for v in rows]
    prev = sign = 1
    for i in range(len(a) - 1):
        p = next((k for k in range(i, len(a)) if a[k][i]), None)
        if p is None:
            return 0
        if p != i:
            sign = -sign
            a[p], a[i] = a[i], a[p]
        pivot = a[i][i]
        for j in range(i + 1, len(a)):
            for k in range(i + 1, len(a)):
                a[j][k], z = divmod(a[j][k] * pivot - a[i][k] * a[j][i], prev)
                assert not z
        prev = pivot
    return sign * a[-1][-1]


def universal(cells):
    if any(t // 4 == t % 4 for h, t in cells):
        return None
    d = []
    for m in range(1, 48):
        table = shape(m)
        d.append(determinant([table[h][t][:-1] for h, t in cells]))
    first = []
    while d:
        first.append(d[0])
        d = [y - x for x, y in zip(d, d[1:])]
    return first
