"""Earliest offers on actual lifts, adaptive sensors and the two signed laws."""

import json
from argparse import ArgumentParser
from collections import Counter, defaultdict
from functools import cache
from itertools import accumulate, combinations, product
from pathlib import Path

from ..fiftyeight._observations_guards import follow, words
from ..fiftyeight.movement_entry import evolve
from ..fiftynine.ringshift import itinerary, realize
from ..fiftyseven.movement import read
from ..fiftyseven.movement_calendar import RATE, M, rows, weights


@cache
def pool(a, p):
    choices = []
    for n in range(1, 18):
        for u, x, t, l, h in rows(n, RATE, 6):
            assert M.D * p not in (l << a, h << a)
            if l << a < M.D * p < h << a:
                choices.append((u, x, t))
    return choices


def population(a, p, k, r, f):
    pending = [r] if f else [0]
    hits = []
    ties = []
    for n in range(1, 18):
        size = 1 << n
        library = [row for row in pool(a, p) if len(row[0]) == n]
        V = pow(3, k, size)
        if n > f:
            pending += [q + size // 2 for q in pending]
        if library:
            hold = []
            W = weights(n)
            for q in pending:
                good = []
                for u, x, t in library:
                    c = W[(V * x + q) % size]
                    if c >= t:
                        good.append((u, q, u.count("1") - c))
                if good:
                    hits.append(good[0])
                    ties.extend(good)
                else:
                    hold.append(q)
            pending = hold
        if not pending:
            break
    assert not pending and sum(1 << (17 - len(u)) for u, q, d in hits) == 1 << (17 - f)
    return hits, ties


def update(p, a, u):
    for i, b in enumerate(u, a):
        p = p * 3 if b == "1" else p - (1 << i)
    return p


def selected(a, p, k, r, f):
    library = pool(a, p)
    v17 = pow(3, k, 131072)
    result = []
    for u, _, t in library:
        if u.count("1") - t < 6:
            continue
        pending = [r] if f else [0]
        for n in range(1, len(u) + 1):
            if n > f:
                pending += [q + (1 << (n - 1)) for q in pending]
            for w, x, h in library:
                if u.startswith(w) and n == len(w):
                    W = weights(n)
                    size = 1 << n
                    if n == len(u):
                        pending = [q for q in pending if W[(v17 * x + q) % size] == h]
                    else:
                        pending = [q for q in pending if W[(v17 * x + q) % size] < h]
        if pending:
            result.append([u, len(pending), pending[0]])
    return result


def code(x, n):
    word = ""
    for _ in range(n):
        word += str(x & 1)
        x = (3 * x + 1 if x & 1 else x) // 2
    return word


def lift(prefix, K0, seq):
    n = len(prefix)
    N = n + sum(len(v) for v, q, d in seq)
    assert 39 <= N < 78
    bits = 1 << N
    t, trace = evolve(prefix, K0, 39)
    p, m, k, _ = trace[-1]
    check = []
    for u, q, d in seq:
        h = len(u)
        x = next(x for v, x, _ in pool(n, p) if v == u)
        companion = code((x * pow(3, k, 1 << h) + q) % (1 << h), h)
        assert u.count("1") - companion.count("1") == d
        check.append([n, (1 << h) - 1, q])
        for i, b in enumerate(companion, n):
            m = m * 3 if b == "1" else m + (1 << i)
        n += h
        p = update(p, n - h, u)
        t += companion
        k -= d
    value = -m * pow(p * pow(3, k, bits), -1, bits) % bits
    step = 1 << 37
    assert (value - 1) % (1 << 39) == 0
    shift = pow(3, step, 1 << 78) >> 39
    j = (value >> 39) * pow(shift, -1, 1 << (N - 39)) % (1 << (N - 39))
    K = K0 + j * step
    assert K > 200
    word = prefix + "".join(u for u, q, d in seq)
    companion, data = evolve(word, K, N)
    assert t == companion and all((data[a - 1][-1] & mask) == q for a, mask, q in check)
    assert all(
        250 * P > 1 << i
        and k0 > 120
        and 100 * (P * 3**120 + z) < 545 * (1 << i) * 3**120
        for i, (P, z, k0, _) in enumerate(data, 1)
    )
    return [word, companion, K]


def stats(table):
    return [
        len(table),
        [
            list(v) + [n]
            for v, n in sorted(Counter((len(u), d) for u, q, d in table).items())
        ],
    ]


def catalogue():
    src = read("movement_entry", 58)["entrance"]
    w, mod, roots = src["progressions"][-1]
    assert [len(r[2]) for r in src["progressions"]] == [0, 0, 42] and mod == 1 << 37
    K = roots[0][0]
    out = []
    for offer in src["offers"]:
        prefix = w + offer[0]
        a = len(prefix)
        p, _, k, r = evolve(prefix, K, 39)[1][-1]
        assert all(
            (u[0], u[2] % (1 << 15), u[3]) == (p, k % (1 << 15), r)
            for u in (evolve(prefix, z[0], 39)[1][-1] for z in roots)
        )
        f = 39 - a
        second, ties = population(a, p, k, r, f)
        third = []
        witnesses = []
        for u, d in sorted({(x, z) for x, _, z in ties}):
            v = next(t for t in ties if t[0] == u and t[2] == d)
            final, all_final = population(a + len(u), update(p, a, u), k - d, 0, 0)
            third.append(
                [
                    u,
                    d,
                    stats(final),
                    stats(all_final),
                    max(d + e for w0, r0, e in all_final),
                ]
            )
            item = max(final, key=lambda y: y[-1])
            witnesses.append(lift(prefix, K, [v, item]))
        locked = selected(a, p, k, r, f)
        chosen = []
        for u, count, q in locked:
            assert count
            branch = selected(a + len(u), update(p, a, u), k - 6, 0, 0)
            z = [(u, q, 6)]
            if branch:
                x, _, y = branch[0]
                z.append((x, y, 6))
            example = lift(prefix, K, z)
            if branch:
                for root in roots:
                    lift(prefix, root[0], z)
            chosen.append([u, branch, example])
        out.append(
            {
                "first": offer[0],
                "calendar": second,
                "ties": stats(ties),
                "third": third,
                "witnesses": witnesses,
                "locked": locked,
                "extensions": chosen,
            }
        )
    return out


def latest(u):
    t = u.count("1") - 6
    return "0" * (len(u) - t) + "1" * t


def strip():
    from fractions import Fraction as Q

    # Open charts of entry heights. Impose slack even on the end heights.
    L, H = Q(101, 100), Q(179, 100)
    offers = {
        u: (t, Q(l, M.D), Q(h, M.D))
        for n in range(1, 18)
        for u, x, t, l, h in rows(n, RATE, 6)
    }
    parts = []
    for u, (t, l, h) in offers.items():
        s = u.count("1")
        if s - t != 6:
            continue
        p = 3**s
        a = 1 << len(u)
        q = -update(0, 0, u)
        l = max(l, (q + a * L) / p)
        h = min(h, (q + a * H) / p)
        if l >= h:
            continue
        mask = [(l, h)]
        for i in range(1, len(u)):
            if u[:i] not in offers:
                continue
            val, b, c = offers[u[:i]]
            if latest(u)[:i].count("1") < val:
                continue
            mask = [
                (x, y)
                for m, n in mask
                for x, y in [(m, min(n, b)), (max(m, c), n)]
                if x < y
            ]
        parts += [(x, y, u) for x, y in mask]
    # A finite cover by strict intervals. Recompute the leftmost missing point.
    count = []
    for n in range(13, 18):
        x = L
        chosen = []
        while x <= H:
            v = max(
                ((h, l, w) for l, h, w in parts if len(w) <= n and l < x < h),
                default=None,
            )
            if not v:
                break
            x, l, u = v
            chosen.append((l, x, u))
        count.append([n, len(chosen), x > H, str(x)])
        if n == 15:
            proof = chosen
    assert proof[-1][1] > H
    src = read("movement_entry", 58)["entrance"]
    w, mod, roots = src["progressions"][-1]
    starts = []
    for offer in src["offers"]:
        u = offer[0]
        prefix = w + u
        K0 = roots[0][0]
        target, old = evolve(prefix, K0, 39)
        P, J, k, r = old[-1]
        entry = Q(P, 1 << len(prefix))
        # At 38 letters the next parity is still prescribed.
        if len(prefix) == 38:
            v = next(
                v
                for l, h, v in parts
                if len(v) <= 15 and l < entry < h and v[0] == str(r)
            )
            allowed = [v]
        else:
            allowed = []
        trail = []
        for i in range(12):
            n = len(prefix)
            height = Q(P, 1 << n)
            v = (
                allowed.pop()
                if allowed
                else next(v for l, h, v in proof if l < height < h)
            )
            z = latest(v)
            for j, c in enumerate(z, n):
                J = J * 3 if c == "1" else J + (1 << j)
            P = update(P, n, v)
            target += z
            prefix += v
            k -= 6
            trail.append([v, z])
        N = len(prefix)
        value = -J * pow(P, -1, 1 << N) % (1 << N)
        assert pow(3, k, 1 << 39) == value % (1 << 39)
        delta = K0 - k
        for i in range(39, N):
            if pow(3, k, 2 << i) != value % (2 << i):
                k += 1 << (i - 2)
        seed = k + delta
        if seed < 4 * N + 120:
            seed += 1 << (N - 2)
        assert seed > 4 * N and (seed - K0) % mod == 0
        actual, trace = evolve(prefix, seed, N)
        assert actual == target

        def inside(j, a, b, trace=trace, N=N):
            p, m, g, _ = trace[j - 1]
            return (
                a * (1 << j) < p
                and (p * 3 ** (2 * N) + m) < b * (3 ** (2 * N) << j)
                and g > 2 * N
            )

        assert all(inside(j, Q(1, 250), Q(545, 100)) for j in range(1, N + 1))
        m = len(w) + len(u)
        for v, z in trail:
            t, l, h = offers[v]
            assert inside(m, l, h) and z.count("1") == t
            for i in range(1, len(v)):
                item = offers.get(v[:i])
                if item and z[:i].count("1") >= item[0]:
                    p, q = trace[m - 1][:2]
                    assert p > item[2] * (1 << m) or p * 3 ** (2 * N) + q < item[1] * (
                        3 ** (2 * N) << m
                    )
            m += len(v)
            assert inside(m, L, H)
        # One positive representative for the entire reference parity cylinder.
        y = 0
        for h, b in enumerate(reversed(prefix), 1):
            y = (2 * y - int(b)) * pow(3, -int(b), 1 << h) % (1 << h)
        x = y + (1 << N)
        reference = x
        for b in prefix:
            assert x % 2 == int(b)
            x = (3 * x + 1 if x & 1 else x) // 2
        starts.append(
            {"initial": u, "steps": trail, "K": seed, "reference": reference, "N": N}
        )
    return {
        "count": count,
        "cover": [[str(l), str(h), w] for l, h, w in proof],
        "starts": starts,
    }


def ray():
    L = [(4, 0, False), (4, 0, True), (5, 0, False), (4, 1, False), (4, -1, False)]

    @cache
    def mask(x, h, k, n, K, s, g):
        if not x:
            return 0
        if not k:
            return 1
        return sum(
            mask(follow(h, n, x, b, K, s), b, k - 1, n + 1, K, s, g)
            << (b * 4 ** (k - 1))
            for b in range(4)
            if not (g and h & b & 1)
        )

    def state(w):
        x = ((-4, 4),)
        for i in range(len(w) - 1):
            x = follow(w[i], i, x, w[i + 1], 4, 0)
        return x, w[-1]

    hist = words(4, 2)
    assert len({state(w) for w in hist}) == 120
    counts = []
    samples = []
    for k in range(1, 6):
        table = {w: tuple(mask(*state(w), k, 3, *law) for law in L) for w in hist}

        def groups(inds, table=table):
            return len({tuple(r[i] for i in inds) for r in table.values()})

        counts.append(
            [
                k,
                *[
                    groups(a)
                    for a in [(0,), (1,), (2,), (3, 4), (2, 3, 4), (0, 1, 2, 3, 4)]
                ],
                sum(t[3] | t[4] != t[2] for t in table.values()),
            ]
        )
        if k == 2:
            assert all(t[0] == hist[w] for w, t in table.items())
        if k == 4:
            last = table
    for a, b in combinations(table, 2):
        if last[a][3:] != last[b][3:] or table[a][3:] == table[b][3:]:
            continue
        for j in [3, 4]:
            z = table[a][j] & ~table[b][j]
            if z:
                step = (z & -z).bit_length() - 1
                suffix = tuple(step >> i & 3 for i in (8, 6, 4, 2, 0))
                K, s, _ = L[j]
                assert not itinerary(b, suffix, K, s)
                sample = realize(a, suffix, K, s, itinerary(a, suffix, K, s))
                samples.append([a, b, j, suffix, sample])
                break
        if samples:
            break
    mask.cache_clear()
    return {"counts": counts, "examples": samples}


def sensors():
    states = []
    control = {}
    for n in range(4, 7):
        hist = defaultdict(list)
        for fees in product(range(1, 4), repeat=n):
            x = [0, 44, 44]
            for a in fees:
                x = [0] + [
                    min(j * a + max(x[b], 4 * (14 - j) + x[b - 1]) for j in range(4))
                    for b in (1, 2)
                ]
            t = list(accumulate(fees))
            hits = sum(1 << j for j in t[:-1])
            hist[t[-1]].append((hits, x[-1]))
            names = (3, 4, 5, 6 if hits & 8 else 7, 8, 9)
            key = (n, t[-1], *(bool(hits & (1 << i)) for i in names))
            assert control.setdefault(key, x[-1]) == x[-1]
        states += [
            (n, u, v)
            for vals in hist.values()
            for (u, p), (v, q) in combinations(vals, 2)
            if p != q
        ]

    def collect(f):
        return int("".join(str(int(f(h, u, v))) for h, u, v in states), 2)

    clocks = [collect(lambda h, u, v, n=n: h == n) for n in range(4, 7)]
    masks = []
    for j in range(1, 16):
        yes = collect(lambda n, u, v, j=j: u & v & (1 << j) != 0)
        no = collect(lambda n, u, v, j=j: (u | v) & (1 << j) == 0)
        died = collect(lambda n, u, v, j=j: (u ^ v) >> j == 0)
        masks.append((yes, no, died))

    @cache
    def opt(i, edge):
        if not edge:
            return 0
        if i and masks[i - 1][2] & edge:
            return 99
        a, b, _ = masks[i]
        return min(opt(i + 1, edge), 1 + max(opt(i + 1, edge & v) for v in [a, b]))

    return {
        "conflicts": len(states),
        "receipts": len(control),
        "known": [opt(0, m) for m in clocks],
        "late": opt(0, (1 << len(states)) - 1),
    }


def router():
    by = Counter()
    for start in range(8193, 12289):
        x = start
        s = z = 0
        for n in range(8):
            if x & 1:
                z = 3 * z + (1 << n)
                s += 1
                x = 3 * x + 1
            x //= 2
        if x > 8192 and s == 5:
            by[z % 243] += 1
    assert sum(by.values()) == 805

    def bill(keys, n):
        @cache
        def choose(R):
            present = set(R) & keys
            if not present:
                return (0, 0, 0, "skip")
            size = sum(by[w] for w in R)
            best = (5 * size, size, 0, "open")
            for j in range(8):
                A = tuple(k for k in R if k >> j & 1)
                B = tuple(k for k in R if not k >> j & 1)
                if A and B:
                    u, v = choose(A), choose(B)
                    z = (
                        n * size + u[0] + v[0],
                        u[1] + v[1],
                        size + u[2] + v[2],
                        [j, u[3], v[3]],
                    )
                    if z[:3] < best[:3]:
                        best = z
            return best

        return choose(tuple(sorted(by)))

    ans = []
    for capacity, page, base, fields, control in read("renewals", 59)["routed"]:
        keys = {x[2] for x in fields}
        for bits, num, hits, _, _, _ in control:
            low = {x % (1 << bits) for x in keys}
            assert num == sum(q for x, q in by.items() if x % (1 << bits) in low)
            assert hits == sum(by[x] for x in keys)
        price, op, reads, tree = bill(keys, 1)
        saving = 5 * (page - base) - price
        ans.append([capacity, hits, base, page, op, reads, saving, tree])
    return ans


def run():
    return {
        "offers": catalogue(),
        "strip": strip(),
        "ray": ray(),
        "calendar": sensors(),
        "router": router(),
    }


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.parse_args().out.write_text(json.dumps(run(), indent=2) + "\n")
