"""Partial commitments on the exact entrance, with integer lifts and public probes."""

import json
from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import cache
from itertools import accumulate, combinations, product
from pathlib import Path

import numpy as np

from ..sixty import movement_collatz as old

L, H = Q("1.025"), Q("1.61")


@cache
def library():
    return {
        u: (x, t, Q(g, old.M.D), Q(h, old.M.D))
        for n in range(1, 18)
        for u, x, t, g, h in old.rows(n, old.RATE, 6)
    }


@cache
def weights(n):
    return np.array(old.weights(n), dtype=np.int16)


def parts(low, high):
    """Open pieces surviving tests at proper prefixes for the latest possible ones."""
    offers = library()
    for u, (_, t, l, h) in offers.items():
        s = u.count("1")
        if s - t != 6:
            continue
        m = 1 << len(u)
        a = -old.update(0, 0, u)
        l = max(l, (a + m * low) / 3**s)
        h = min(h, (a + m * high) / 3**s)
        if l >= h:
            continue
        mask = [(l, h)]
        for i in range(1, len(u)):
            if u[:i] in offers:
                _, j, b, c = offers[u[:i]]
                if old.latest(u)[:i].count("1") >= j:
                    mask = [
                        (x, y)
                        for m, n in mask
                        for x, y in [(m, min(n, b)), (max(m, c), n)]
                        if x < y
                    ]
        for a, b in mask:
            yield a, b, u


def cover(low, high, n):
    p = [(b, a, w) for a, b, w in parts(low, high) if w[0] == "0" and len(w) <= n]
    f = low
    cover = []
    while f <= high:
        b, a, u = max((row for row in p if row[1] < f < row[0]), default=(f, f, None))
        if not u:
            return cover, f, min(a for b, a, u in p if a >= f)
        cover.append(((a + f) / 2, b, u))
        f = b
    return cover, f, None


def rivals(l, h, u):
    x = library()[u][0]
    return [
        (len(v), y - x, d)
        for v, (y, d, g, b) in library().items()
        if v != u and len(v) <= len(u) and v[0] == u[0] and g < h and l < b
    ]


def covers_power(z, vs, comp):
    good = np.ones(len(vs), bool)
    for j, y, d in comp:
        good &= weights(j)[(z + vs * y) & ((1 << j) - 1)] < d
    return good


def chart(l, h, u):
    """Find a short list of companion residues covering all even powers."""
    _, t, _, _ = library()[u]
    comp = rivals(l, h, u)
    cand = np.flatnonzero(weights(len(u)) == t)
    for j, y, d in comp:
        if y % (1 << j) == 0:
            cand = cand[weights(j)[cand % (1 << j)] < d]
    bits = max([3] + [j - ((y & -y).bit_length() - 1) for j, y, d in comp if y])
    power = np.arange(1, 1 << bits, 8, dtype=np.int64)
    rank = []
    for z in cand:
        good = covers_power(z, power, comp)
        if good.any():
            power = power[~good]
            rank.append(int(z))
        if len(power) == 0:
            break
    assert not len(power)
    return [str(l), str(h), u, len(comp), bits, rank]


def screen(a, p, k, f):
    lib = old.pool(a, p)
    result = []
    for i, (u, x, t) in enumerate(lib):
        if u.count("1") - t != 6:
            continue
        n = len(u)
        size = 1 << n
        v = pow(3, k, size)
        q = (np.flatnonzero(weights(n) == t) - v * x) % size
        if f:
            q = q[q % 2 == 0]
        # least initial reference commitment for published order, reverse, all ties
        need = np.zeros((3, len(q)), dtype=np.int16)
        for j, (s, y, l) in enumerate(lib):
            h = len(s)
            if h > n or i == j:
                continue
            common = next((k for k in range(h) if s[k] != u[k]), h)
            hit = weights(h)[(v * y + q) % (1 << h)] >= l
            for mode in range(3):
                if h == n and (mode == 0 and i < j or mode == 1 and i > j):
                    continue
                need[mode, hit] = np.maximum(
                    need[mode, hit], common + 1 if common < h else 18
                )
        if need.min() == 18:
            continue
        result.append(
            [
                u,
                int((need[2] < 18).sum()),
                *[
                    [
                        int(level.min()),
                        int(q[level.argmin()]),
                        int((level == level.min()).sum()),
                    ]
                    for level in need
                ],
            ]
        )
    return result


def witnesses(prefix, K0, charts, first, repeat=24):
    """End congruence fixes every earlier parity. Check both complete starts directly."""
    w = prefix
    target, trace = old.evolve(w, K0, 39)
    P, M, k, r = trace[-1]
    trail = []
    for step in range(repeat):
        n = len(w)
        height = Q(P, 1 << n)
        if not step:
            u, q = first
            x = library()[u][0]
            z = (q + pow(3, k, 1 << len(u)) * x) % (1 << len(u))
        else:
            lo, hi, u, _, _, rank = next(
                row for row in charts if Q(row[0]) < height < Q(row[1])
            )
            v = pow(3, k, 1 << len(u))
            comp = rivals(Q(lo), Q(hi), u)
            z = next(
                z
                for z in rank
                if all(old.weights(j)[(z + v * y) % (1 << j)] < d for j, y, d in comp)
            )
            q = (z - v * library()[u][0]) % (1 << len(u))
        c = old.code(z, len(u))
        for j, b in enumerate(c, n):
            M = M * 3 if b == "1" else M + (1 << j)
        P = old.update(P, n, u)
        target += c
        w += u
        k -= 6
        assert L < Q(P, 1 << len(w)) < H
        trail.append([u, c, q])
    N = len(w)
    modulus = 1 << N
    value = -M * pow(P, -1, modulus) % modulus
    delta = K0 - k
    assert pow(3, k, 1 << 39) == value % (1 << 39)
    for i in range(39, N):
        if pow(3, k, 2 << i) != value % (2 << i):
            k += 1 << (i - 2)
    seed = k + delta
    if seed < 4 * N + 120:
        seed += 1 << (N - 2)
    assert seed > 4 * N and (seed - K0) % (1 << 37) == 0
    actual, trace = old.evolve(w, seed, N)
    assert target == actual
    y = 0
    for h, b in enumerate(reversed(w), 1):
        y = (2 * y - int(b)) * pow(3, -int(b), 1 << h) % (1 << h)
    X = y + modulus
    assert (
        old.code(X, N) == w
        and old.code(((X + 5) * pow(3, seed, modulus) - 1) % modulus, N) == target
    )

    def bounds(j):
        p, m, g, _ = trace[j - 1]
        assert g > 2 * N
        return Q(p, 1 << j), Q(p * 3 ** (2 * N) + m, 3 ** (2 * N) << j)

    for j in range(1, N + 1):
        a, b = bounds(j)
        assert Q(1, 250) < a <= b < Q("5.45")
    j = len(prefix)
    for u, c, q in trail:
        a, b = bounds(j)
        _, _, k, r = trace[j - 1]
        size = 1 << len(u)
        assert q == r % size and u[0] == "0" and u.count("1") - c.count("1") == 6
        hits = []
        for v, (x, d, l, h) in library().items():
            m = len(v)
            if v[0] != "0" or m > len(u) or b < l or h < a:
                continue
            if old.weights(m)[(pow(3, k, 1 << m) * x + q) % (1 << m)] >= d:
                assert l < a and b < h
                hits.append(v)
        assert hits == [u]
        j += len(u)
        a, b = bounds(j)
        assert L < a and b < H
    return {"K": seed, "N": N, "X": X, "trail": trail}


def partial():
    charts, edge, gap = cover(L, H, 16)
    assert not gap and edge > H
    proof = [chart(*item) for item in charts]
    failures = []
    for low, high, cap in [(Q("1.01"), Q("1.79"), 17), (L, H, 15)]:
        _, a, b = cover(low, high, cap)
        assert a < b and low < a < high
        failures.append([cap, str(a), str(b)])
    src = old.read("movement_entry", 58)["entrance"]
    w, mod, roots = src["progressions"][-1]
    assert [len(r[2]) for r in src["progressions"]] == [0, 0, 42] and mod == 1 << 37
    previous = old.read("movement_collatz", 60)["offers"]
    out = []
    for o, control in zip(src["offers"], previous, strict=True):
        prefix = w + o[0]
        a = len(prefix)
        p, _, k, r = old.evolve(prefix, roots[0][0], 39)[1][-1]
        assert r == 0 and k % 32768 == 7020
        assert all(
            (u[0], u[2] % 32768, u[3]) == (p, 7020, r)
            for u in (old.evolve(prefix, z[0], 39)[1][-1] for z in roots)
        )
        data = screen(a, p, k, 39 - a)
        assert [[z[0], z[1]] for z in data] == [v[:2] for v in control["locked"]]
        _full, ties = old.population(a, p, k, 0, 39 - a)
        assert old.stats(ties) == control["ties"]
        assert max(d for u, q, d in ties) == (0 if a == 38 else 4)

        def safe(u, p=p, a=a):
            return L < Q(old.update(p, a, u), 1 << (a + len(u))) < H

        first = next(
            (u, d[1]) for u, n, s, t, d in data if d[0] == 1 and u[0] == "0" and safe(u)
        )
        assert len(first[0]) <= 16
        # The 14-letter failure is independent of every offset and every tie.
        x = Q(p, 1 << a)

        def possible(x):
            return [
                (u, (3 ** u.count("1") * x + old.update(0, 0, u)) / (1 << len(u)))
                for u, (_, t, l, h) in library().items()
                if len(u) <= 14 and u.count("1") - t == 6 and l < x < h
            ]

        short = possible(x)
        assert not any(possible(y) for u, y in short)
        sample = witnesses(prefix, roots[0][0], proof, first)
        out.append(
            {
                "first": o[0],
                "height": str(x),
                "screen": data,
                "short": [[u, str(y)] for u, y in short],
                "allOffered": old.stats(ties),
                "sample": sample,
            }
        )
    return {"cover": proof, "holes": failures, "starts": out}


def next_offers():
    # For each possible premature stop open only zero-initial references on the next step.
    src = old.read("movement_entry", 58)["entrance"]
    w, _, roots = src["progressions"][-1]
    rows = []
    for o, control in zip(
        src["offers"], old.read("movement_collatz", 60)["offers"], strict=True
    ):
        prefix = w + o[0]
        a = len(prefix)
        p, _, k, _r = old.evolve(prefix, roots[0][0], 39)[1][-1]
        pending = []
        masks = defaultdict(lambda: defaultdict(int))
        for idx, (u, d, _, _, _) in enumerate(control["third"]):
            b = a + len(u)
            P = old.update(p, a, u)
            x = Q(P, 1 << b)
            v = pow(3, k - d, 131072)
            ok = []
            for s, (y, t, l, h) in library().items():
                if s[0] != "0" or s.count("1") - t != 6 or not (l < x < h):
                    continue
                z = np.flatnonzero(weights(len(s)) == t)
                for j, w1, t1 in rivals(x, x, s):
                    z = z[weights(j)[(z + v * w1) % (1 << j)] < t1]
                    if not len(z):
                        break
                if len(z):
                    q = (z - v * y) % (1 << len(s))
                    ok.append([s, len(z), int(q[0])])
                    for r in q:
                        masks[len(u)][s, int(r)] |= 1 << idx
            pending.append([u, d, ok])
        tied = old.population(a, p, k, 0, 39 - a)[1]
        dates = defaultdict(list)
        for u, q, d in tied:
            dates[len(u), q].append((u, d))
        cases = []
        groups = {}
        for tag, i in (("published", 0), ("reverse", -1)):
            seen = {r[i] for r in dates.values()}
            groups[tag] = [j for j, (u, d, _) in enumerate(pending) if (u, d) in seen]
        for m, jobs in masks.items():
            short = defaultdict(int)
            for (s, r), hit in jobs.items():
                short[s] |= hit
            choices = []
            for keep in groups.values():
                active = sum(1 << j for j in keep)
                choices.append(
                    [
                        len(
                            cheapest(
                                {
                                    k: z & active
                                    for k, z in services.items()
                                    if z & active
                                }
                            )
                        )
                        for services in (short, jobs)
                    ]
                )
            cases.append([m, cheapest(short), cheapest(jobs), choices])
        rows.append({"stops": pending, "advice": cases, "ties": groups})
    return rows


def cheapest(services):
    # one public instruction per class, with the stop date already revealed
    pool = {}
    whole = 0
    for action, mask in services.items():
        whole |= mask
        pool.setdefault(mask, action)
    sets = [m for m in pool if not any((n & m) == m and n != m for n in pool)]

    @cache
    def best(U):
        if not U:
            return []
        return min(([m] + best(U & ~m) for m in sets if m & U & -U), key=len)

    return [[pool[m], m] for m in best(whole)]


def sensors():
    hist = defaultdict(list)
    for n in range(4, 7):
        for fees in product(range(1, 4), repeat=n):
            x = [0, 44, 44]
            for a in fees:
                x = [0] + [
                    min(j * a + max(x[b], 4 * (14 - j) + x[b - 1]) for j in range(4))
                    for b in (1, 2)
                ]
            t = list(accumulate(fees))
            z = sum(1 << j for j in t[:-1])
            hist[n, t[-1]].append((z, x[-1]))
    conflicts = [
        (u, v)
        for vals in hist.values()
        for (u, p), (v, q) in combinations(vals, 2)
        if p != q
    ]
    assert len(conflicts) == 1754

    def collect(f):
        return int("".join(str(int(f(u, v))) for u, v in conflicts), 2)

    same = [collect(lambda u, v, i=i: (u ^ v) >> i & 1 == 0) for i in range(16)]
    yes = [collect(lambda u, v, i=i: (u & v) >> i & 1) for i in range(16)]
    allpairs = (1 << len(conflicts)) - 1
    schedules = {}
    for sel in combinations(range(1, 16), 6):
        z = allpairs
        for i in sel:
            z &= same[i]
        assert z
        schedules[sel] = z
    out = []
    for j in range(1, 16):
        cases = defaultdict(lambda: [[], []])
        for sel, z in schedules.items():
            if j not in sel:
                continue
            key = sel[: sel.index(j) + 1]
            if not z & yes[j]:
                cases[key][1].append(sel)
            if not z & ~yes[j]:
                cases[key][0].append(sel)
        good = [(k, w) for k, w in cases.items() if all(w)]
        out.append([j, sum(len(a) * len(b) for _, (a, b) in good), good])
    return out


def router():
    by = Counter()
    for start in range(8193, 12289):
        x = start
        z = 0
        for i, b in enumerate(old.code(start, 8)):
            if b == "1":
                z = 3 * z + (1 << i)
                x = 3 * x + 1
            x //= 2
        if x > 8192 and old.code(start, 8).count("1") == 5:
            by[z % 243] += 1
    assert sum(by.values()) == 805

    def optimum(keys, ban):
        @cache
        def cost(r):
            if not set(r) & keys:
                return [0, -1]
            n = sum(by[w] for w in r)
            prices = [[n * 5, -1]]
            for j in range(8):
                if j == ban:
                    continue
                a, b = [tuple(w for w in r if (w >> j & 1) == v) for v in range(2)]
                if a and b:
                    prices.append([n + cost(a)[0] + cost(b)[0], j])
            return min(prices)

        return cost(tuple(sorted(by)))

    out = []
    for (capacity, page, base, fields, _), orig in zip(
        old.read("renewals", 59)["routed"],
        old.read("movement_collatz", 60)["router"],
        strict=True,
    ):
        keys = {x[2] for x in fields}
        rows = [
            [bit, 5 * (page - base) - z, j]
            for bit in range(-1, 8)
            for z, j in [optimum(keys, bit)]
        ]
        assert rows[0][1] == orig[6]
        out.append([capacity, rows])
    return out


def signed():
    # Intervene on the very first suffix letter. How many signs must remain available?
    @cache
    def suffix(x, h, j, s):
        if not x:
            return 0
        if not j:
            return 1
        return sum(
            suffix(old.follow(h, 8 - j, x, b, 4, s), b, j - 1, s) << (b * 4 ** (j - 1))
            for b in range(4)
        )

    table = {}
    for w in old.words(4, 2):
        x = ((-4, 4),)
        for i in range(3):
            x = old.follow(w[i], i, x, w[i + 1], 4, 0)
        table[x, w[-1]] = tuple(suffix(x, w[-1], 5, s) for s in (-1, 1))
    assert len(table) == 120
    counts = []
    for size in range(1, 5):
        for a in combinations(range(4), size):
            m = sum(((1 << 256) - 1) << (256 * i) for i in a)
            counts.append([a, len({(u & m, v & m) for u, v in table.values()})])
    suffix.cache_clear()
    assert counts[-1][1] == 120
    return counts


def run():
    return {
        "partial": partial(),
        "third": next_offers(),
        "calendar": sensors(),
        "router": router(),
        "signed": signed(),
    }


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--out", required=True, type=Path)
    parser.parse_args().out.write_text(json.dumps(run(), indent=2) + "\n")
