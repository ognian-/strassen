"""How late can a controller wait for a fresh observation?"""

from collections import Counter
from functools import cache
from itertools import combinations, product

from ..fiftyseven.movement import read


def packing():
    from ..fiftyeight.calibrations_stream import SCALE, series

    output = []
    for panel, e in zip(
        read("calibrations_packets", 57)["panels"][1:], [7, 8], strict=True
    ):
        base = panel["minimum"]
        winners = []
        population = {}
        for geom, menu in enumerate(panel["controls"]):
            for a, i, _, _, u, v in menu[3]:
                if a < base:
                    population[u, v] = min(
                        (a, geom, i), population.get((u, v), (base, None, None))
                    )
        for (u, v), (a, geom, index) in sorted(population.items()):
            n = u + v
            width = n.bit_length()

            @cache
            def chunk(x, k, e, M, up, n=n):
                return series((n << e) - x, n << e, k, M, up)

            def terms(L, x, k, e, up, u=u, v=v, n=n, chunk=chunk):
                # Full denominator n² 2^e SCALE.
                j, r = divmod(L - 1, 1 << k)
                y = n - x
                s, t = chunk(y, k, e, j, up)
                return (
                    (k + 1) * SCALE * ((x * n << e) + (L - 1) * u * v)
                    + ((x * n << e) + r * u * v) * s
                    + u * v * (1 << k) * t
                )

            def rates(x, e, n=n, width=width, u=u, v=v):
                # Per-flag lower bound from arbitrary concatenations.
                ans = []
                for k in range(width + 1):
                    y = series((n << e) - (n - x), n << e, k, 1, False)[0]
                    ans.append(u * v * ((k + 1) * SCALE + SCALE * y // (SCALE - y)))
                return ans

            def allowance(x, e, n=n, width=width, u=u, v=v):
                """Lower rounding on the constant part of a run charge."""
                z = []
                S = SCALE
                for k in range(width + 1):
                    a, b = (
                        series((n << e) - (n - x), n << e, k, 1, t)[0] for t in (0, 1)
                    )
                    h = (k + 1) * S + a * S // (S - a)
                    z.append(
                        max(
                            0,
                            ((x * n << e) - u * v) * h
                            - 1
                            - ((u * v << k) * b * S * S) // (S - b) ** 2,
                        )
                    )
                return z

            against = []
            for drift in [0, e]:
                R, T = rates(u, drift), rates(v, drift)
                den = (n * n << drift) * SCALE
                for split in [False, True]:
                    budget = (base - a) * den
                    lower, _lo_k, _lo_l = min(
                        (z + w, k, l)
                        for k, z in enumerate(R)
                        for l, w in enumerate(T)
                        if split or k == l
                    )
                    if lower * n >= budget:
                        against.append([drift, split, None, lower * n // den])
                        continue
                    assert drift > 0
                    # Even the cheapest header bounds the number of flushes.
                    header = width + 3
                    cap = (budget - lower * n - 1) // ((header + 1 + int(split)) * den)
                    if not cap:
                        against.append([drift, split, None, lower * n // den])
                        continue
                    start = (n + cap - 1) // cap

                    def charge(
                        D,
                        up,
                        split=split,
                        den=den,
                        R=R,
                        T=T,
                        budget=budget,
                        header=header,
                        n=n,
                        terms=terms,
                        u=u,
                        v=v,
                        drift=drift,
                    ):
                        q, r = divmod(n, D)
                        blocks = q + int(r > 0)

                        def leg(x, k, pay):
                            return (
                                q * terms(D, x, k, drift, up)
                                + (terms(r, x, k, drift, up) if r else 0)
                                + (k + 1) * den * blocks * pay
                            )

                        if split:
                            z, k = min(
                                (leg(u, k, 1), k)
                                for k in range(len(R))
                                if n * (R[k] + min(T)) < budget
                            )
                            w, l = min(
                                (leg(v, l, 1), l)
                                for l in range(len(T))
                                if n * (T[l] + min(R)) < budget
                            )
                        else:
                            z, k = min(
                                (leg(u, k, 1) + leg(v, k, 0), k)
                                for k in range(len(R))
                                if n * (R[k] + T[k]) < budget
                            )
                            w, l = 0, k
                        return z + w + blocks * header * den, k, l

                    found = None
                    limit = min(n, 60000)
                    # Preserve the coarse rate receipt. Accelerate the scan
                    # via the affine tail bound, also valid on irregular cuts.
                    P, G = allowance(u, drift), allowance(v, drift)
                    cap2 = max(
                        (budget - n * (R[k] + T[l]) - 1)
                        // ((header + k + split * (l + 1)) * den + P[k] + G[l])
                        for k in range(len(P))
                        for l in range(len(G))
                        if split or k == l
                    )
                    scan = (n + cap2 - 1) // cap2 if cap2 > 0 else limit + 1
                    for D in range(max(start, scan), limit + 1):
                        l, _, _ = charge(D, 0)
                        if l >= budget:
                            continue
                        h, k, j = charge(D, 1)
                        assert h < budget
                        found = [D, k, j, (h + den - 1) // den, (n + D - 1) // D]
                        break
                    against.append([drift, split, found, start, limit])
            winners.append([u, v, a, geom, index, against])
            chunk.cache_clear()
        output.append([base, e, winners])
    return output


def gap(q, B):
    from ..fiftyseven.horizons_levels import layer

    b = 1
    while 3**b - 1 - b < q:
        b += 1
    d = b + 2 * q
    early = [(0, 3**i) for i in range(b)]
    late = early * 2
    roots = sorted(set(range(1, 3**b)) - {3**i for i in range(b)})[:q]
    for j, c in enumerate(roots):
        m = 3 ** (b + 2 * j)
        early.extend([(c + 8 * m, c + 7 * m), (c + 8 * m, c + 5 * m)])
        late.extend([(c + 7 * m, c)] * 2 + [(c + 2 * m, c + 2 * m)] * 2)
    X, Y = zip(*(early + late), strict=True)
    mask = 3**d
    x = [a + mask * (i + 1) for i, a in enumerate(X)]
    y = [a + mask * (i + 3 * d + 1) for i, a in enumerate(Y)]
    assert len(set(x + y)) == 6 * d

    def profile(L):
        return Counter(layer(a, z, d) for a, z in zip(x[:L], y[:L], strict=True))

    assert profile(d) == dict.fromkeys(range(d), 1)
    pairs = [
        (b + 2 * j + k, d + 2 * b + 4 * j + 2 + k) for k in [0, 1] for j in range(q)
    ]
    h = 2 * min(q, (B + 1) // 2)
    swaps = pairs[:h]
    for t in range(h, 2 * q, 2):
        (e, f), (g, j) = pairs[t : t + 2]
        y[f], y[j] = y[j], y[f]
        swaps.extend([(f, g), (j, e), (j, f)])
    assert profile(3 * d)[d] == h
    peak = []
    for i, j in swaps:
        y[i], y[j] = y[j], y[i]
        p = profile(3 * d)
        assert p[d] <= B and min(p[j] for j in range(d)) >= 1
        peak.append(p[d])
    assert p == dict.fromkeys(range(d), 3)
    return {
        "q": q,
        "B": B,
        "d": d,
        "roots": roots,
        "moves": len(swaps),
        "debt": len(swaps) - 2 * q,
        "blocked": peak,
    }


def reserve():
    from ..fiftyeight._horizons_dates import obstruction

    return [obstruction(), [gap(q, B) for q in [2, 3, 4, 6, 9, 20] for B in [0, 1, 2]]]


def watch():
    from ..fiftyeight.choiceswalsh import Prices, roots

    P = Prices()
    tests = [
        (u, x, a, -1, 0, d)
        for u in [True, False]
        for (x, a), d in P.previous(u).items()
    ]
    order, _ = P.batch(tests)
    truth = {
        tests[j][:3]: v
        for j, v in zip(order, read("choiceslists", 57)["truth"], strict=True)
    }

    def hull(D):
        lines = []
        for n, r, z in sorted(D):
            if lines and (lines[-1][1] <= r or lines[-1][0] == n):
                continue
            while len(lines) >= 2:
                (h, t, _), (i, s, _) = lines[-2:]
                if (s - r) * (i - h) < (t - s) * (n - i):
                    break
                lines.pop()
            lines.append([n, r, z])
        return lines

    records = {}
    for unit, ex in product([False, True], repeat=2):
        T = P.previous(unit)
        for j in range(4):
            reveal = []
            lower = []
            renewed = []
            first = 1 << j
            K = [first | 1 << k for k in range(4) if j != k]
            for z in product(range(4 if ex else 2), repeat=4):

                def depth(S, z=z, ex=ex, unit=unit, T=T):
                    R = roots(
                        S, tuple(c if S >> j & 1 else 0 for j, c in enumerate(z)), ex
                    )
                    return max(truth[unit, *x] for x in R), max(T[x] for x in R)

                A = depth(first)[0]
                S = {s: depth(s) for s in range(1, 16) if first & s}
                R = max(
                    u + min(S[k][1] for k in K if k & t == k)
                    for t, (u, v) in S.items()
                    if t != first
                )
                reveal.append([sum(z), A + R, z])
                renewed.append([sum(z), A + sum(S[15]), z])
                # Restrict the still-true group to the unaltered posting.
                for g in range(16):
                    if g.bit_count() not in (2, 3):
                        continue
                    x = 1 << g
                    for i, c in enumerate(z):
                        bit = g ^ (1 << i)
                        if (not c or (ex and c == 1)) and bit.bit_count() in (2, 3):
                            x |= 1 << bit
                    R = max(R, truth[unit, x, 1 << g] + S[15][1])
                lower.append([sum(z), A + R, z])
            result = {}
            for name, L in zip(
                ["revealed", "hidden", "renewed"], [reveal, lower, renewed], strict=True
            ):
                result[name] = [
                    hull(L),
                    [
                        min(r for n, r, _ in L if n == t)
                        for t in range(max(n for n, _, _ in L) + 1)
                    ],
                ]
            records[f"{int(unit)}{int(ex)}{j}"] = result
    H = read("choicespost", 58)["lower"]
    assert len(H) == 8 and all(x[2] == 11 for x in H)
    return {"frontiers": records, "hard": [x[:3] for x in H]}


def addresses():
    from ..fiftyfive.selectorbank import JOINT, ORDER, edits
    from ..fiftythree.receipts import frequencies

    out = []
    for s, M in [(JOINT, 36), (ORDER, 34)]:
        A = frequencies(s)
        bank = {x: d & M for x, d, _ in A}
        one = {v >> 2 for v, d in bank.items() if d == 32}
        zero = {v >> 2 for v, d in bank.items() if d == M - 32}
        ok = set(range(128)) - {i ^ j for i in one for j in zero}
        parts = {frozenset({0, 127})}
        counts = []
        while parts:
            counts.append(len(parts))
            last = parts
            parts = {
                T | {i ^ x for x in T}
                for T in parts
                for i in (ok - T)
                if all(i ^ x in ok for x in T)
            }
        candidates = []
        for T in last:
            basis = []
            span = {0}
            for h in sorted(range(1, 128), key=int.bit_count):
                if h in span or any((h & x).bit_count() % 2 for x in T):
                    continue
                basis.append(h)
                span |= {h ^ x for x in span}
            candidates.append((sum(x.bit_count() - 1 for x in basis), basis))
        xor, H = min(candidates)

        def code(x, H=H):
            return sum((((h & x).bit_count()) & 1) << i for i, h in enumerate(H))

        first = {code(x) for x in one}
        assert first.isdisjoint(map(code, zero))
        tape = sum(1 << z for z in first)
        checked = 0
        for _, cmd in edits():
            assert all(cmd[x] >> 2 == cmd[x & 508] >> 2 for x in range(512))
            for x in bank:
                y = cmd[x]
                if bank.get(y):
                    reply = 32 if tape >> code(y >> 2) & 1 else M - 32
                    assert reply & bank[y]
                    checked += 1
        out.append(
            {
                "symbol": s,
                "span": counts,
                "price": 7 + 7 * len(H) + (1 << len(H)),
                "xor": xor,
                "H": H,
                "table": tape,
                "tests": checked,
            }
        )
    return out


def assignment():
    # A decision is taken just before the impending carry is billed.
    table = read("horizons", 58)["calendar"]
    out = {}
    for k, (a, b, old) in table.items():
        w = [x + y for x, y in zip(a, b, strict=True)]

        def profile(y, j, w=w):
            return max(
                x + pre - post + int(i == j)
                for i, (x, pre, post) in enumerate(
                    zip(w, (0, *y), (*y, 0), strict=True)
                )
            )

        plans = list(product(*(range(1 + min(2, x)) for x in w[:-1])))
        assert [min(profile(y, j) for y in plans) for j in range(4)] == [
            r[2] for r in old[1:]
        ]
        prices = []
        for t in range(4):
            choices = {}
            for y in plans:
                prefix = y[:t]
                value = choices.setdefault(prefix, [10**8] * 4)
                for j in range(4):
                    value[j] = min(value[j], profile(y, j))
            prices.append(min((max(v), p, v) for p, v in choices.items()))
        out[k] = prices
    return out


def signals():
    import numpy as np

    from ..fiftyeight._horizons_dates import refine
    from ..fiftyseven import horizons_advice as adv
    from ..liv_pilot.chronology import FRACTIONS

    # The first eligible one of the register's fourteen rules.
    word = []
    v = 2
    for _ in range(90112):
        for j, (a, b) in enumerate(FRACTIONS, 1):
            if v % b == 0:
                v = v // b * a
                word.append(j)
                break
    assert len(word) == 90112
    panels = []
    for start in [57344, 73728]:
        rows = adv.windows(word, start)
        L, H = [], []
        costs = []
        for h, k in [(64, 33), (128, 64)]:
            c, a, z = adv.boxes(rows, h, k, 2)
            L.append(a)
            H.append(z)
            costs.append(c)
        short, long = [adv.graph(a, b) for a, b in zip(L, H, strict=True)]
        full = [x | y for x, y in zip(short, long, strict=True)]

        def eq(t, r=2, rows=rows):
            code = rows[:, t] % r
            return [
                int.from_bytes(b, "little")
                for b in np.packbits(
                    code[:, None] == code[None, :], axis=1, bitorder="little"
                )
            ]

        def summary(graph):
            groups, clique = adv.bounds(graph)
            for G in groups:
                assert all(not graph[j] & sum(1 << k for k in G) for j in G)
            assert all(graph[i] >> j & 1 for i, j in combinations(clique, 2))
            return [len(groups), clique, groups]

        cases = {}
        parity = []
        binary = []
        for t in range(1, 129):
            M = eq(t)
            if not any(x & m for x, m in zip(short, M, strict=True)):
                parity.append(t)
            # One extra bit is sufficient iff the graph masked by this parity is bipartite.
            g = [x & m for x, m in zip(full, M, strict=True)]
            color = {}
            for root in range(128):
                if root in color:
                    continue
                color[root] = 0
                q = [root]
                while q:
                    a = q.pop()
                    todo = g[a]
                    while todo:
                        z = todo & -todo
                        j = z.bit_length() - 1
                        if j not in color:
                            color[j] = 1 - color[a]
                            q.append(j)
                        todo -= z
            if all(color[j] != color[i] for i in color for j in adv.vertices(g[i])):
                binary.append(t)
        for t in [5, 96]:
            early = [adv.graph(a[:, :t], b[:, :t]) for a, b in zip(L, H, strict=True)]
            for r in [2, 1 << 25]:
                M = eq(t, r)
                advance = [x & m for x, m in zip(full, M, strict=True)]
                reached = [x | y | z for x, y, z in zip(*early, advance, strict=True)]
                after = [x | z & m for x, z, m in zip(early[0], short, M, strict=True)]
                cases[f"{t}/{r == 2}"] = [
                    summary(advance),
                    summary(reached),
                    summary(after),
                    [
                        (u, v, bool(reached[u] >> v & 1))
                        for u, v in combinations([22, 13, 4], 2)
                    ],
                ]
        profile = summary(full)
        if len(profile[1]) >= 2:
            for a, b in combinations(range(min(4, len(profile[1]))), 2):
                vec = [[(i >> k) & 1 for k in (0, 0, 1, 1)] for i in [a, b]]
                assert sum(x != y for x, y in zip(*vec, strict=True)) >= 2
        panels.append(
            {
                "start": start,
                "costs": costs,
                "plain": profile,
                "short": summary(short),
                "long": summary(long),
                "parity_short": parity,
                "additional_bit": binary,
                "clock": cases,
                "refined": refine(short, long, full)
                if profile[0] == 3 and summary(short)[0] == summary(long)[0] == 2
                else None,
            }
        )
    return panels


def horizons():
    old = read("movement_entry", 58)["calendar"]

    def hit(edges):
        bank = {0}
        for e in edges:
            if not e:
                return set()
            v = {x for x in bank if x & e}
            for x in bank - v:
                n = e
                while n:
                    bit = n & -n
                    n -= bit
                    v.add(x | bit)
            small = []
            for x in sorted(v, key=int.bit_count):
                if not any(y & x == y for y in small):
                    small.append(x)
            bank = set(small)
        return bank

    A = [hit(r["minimal"]) for r in old]
    assert all(min(map(int.bit_count, a)) == 6 for a in A)
    out = {}
    for t in range(16):
        e = (2 << t) - 1
        early = {x & e for a in A for x in a}
        candidates = {0}
        for a in A:
            candidates = {x | y & e for x in candidates for y in a}
        options = []
        for p in candidates:
            z = [
                min(((k & ~e).bit_count(), k & ~e) for k in row if (k & e) & ~p == 0)
                for row in A
            ]
            options.append([p.bit_count() + max(u for u, _ in z), p.bit_count(), p, z])
        out[t] = [len(early), len(candidates), min(options)]
    return {"meet": out, "counts": list(map(len, A))}


def routed():
    # Physical receipt condition at time 8. Count all starts with five odd steps.
    D = read("movement_calendar", 57)["directory"]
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
    out = []
    for bits, build, fee, bill, _, _, hits, keys in D["rows"]:
        if not build or fee:
            continue
        assert all(k[:2] == [8, 5] for k in keys)
        assert sum(by[k[2]] for k in keys) == hits
        page = next(
            r[4] for r in read("movement_entry", 58)["directory"] if r[0] == bits
        )
        rates = []
        for h in range(9):
            gates = {k[2] % (1 << h) for k in keys}
            count = sum(v for k, v in by.items() if k % (1 << h) in gates)
            rates.append(
                [h, count, hits, count - hits, bill + count, page - bill - count]
            )
        out.append([bits, page, bill, keys, rates])
    return out


def entrance():
    from math import comb

    from ..fiftyeight.movement_entry import evolve
    from ..fiftyseven.movement_calendar import RATE, M, floor_drop

    src = read("movement_entry", 58)["entrance"]
    w, mod, roots = src["progressions"][-1]
    assert [len(r[2]) for r in src["progressions"]] == [0, 0, 42]
    answers = []
    for word, _, _, d, _ in src["offers"]:
        assert d == 6
        m = len(word)
        prefix = w + word
        # The old 17-bit final state leaves 17-m bits after this continuation.
        first = len(prefix)
        K0 = roots[0][0]
        codes, L = evolve(prefix, K0, 39)
        p, M0, k, r = L[-1]
        assert mod == 1 << 37
        step = (pow(3, mod, 1 << 56) - 1) >> 39
        inv = pow(step, -1, 1 << 17)
        assert all(evolve(prefix, q[0], 39)[1][-1][::3] == [p, r] for q in roots)
        classes = []
        kinds = []
        for n in range(1, 18):
            for u, _, _, l, h in M.offers()[n]:
                if not l * (1 << first) < M.D * p < h * (1 << first):
                    continue
                count = u.count("1")
                dmax = min(6, floor_drop(n, count, RATE))
                fixed = 17 - m
                compulsory = (r ^ int(u[0])) & 1 if fixed else 0
                counts = [
                    comb(n - fixed, t - compulsory)
                    if compulsory <= t <= n - fixed + compulsory
                    else 0
                    for t in range(n + 1)
                ]
                kinds.append([u, dmax, counts])
                for t in range(
                    max(count - dmax, compulsory),
                    min(count, n - fixed + compulsory) + 1,
                ):
                    if counts[t] == 0:
                        continue
                    target = (
                        (str(compulsory) if fixed else "")
                        + "1" * (t - compulsory)
                        + "0" * (n - fixed - t + compulsory)
                    )
                    # Here 2*39 exceeds every required precision. One
                    # linear congruence determines all remaining lift bits.
                    P, J = p, M0
                    for j, (b, c) in enumerate(zip(u, target, strict=True), first):
                        P = 3 * P if b == "1" else P - (1 << j)
                        J = 3 * J if c == "1" else J + (1 << j)
                    size = 1 << (first + n)
                    v = -J * pow(P * pow(3, k - count + t, size), -1, size) % size
                    assert v % (1 << 39) == 1
                    k0 = K0 + mod * ((v >> 39) * inv % (1 << (n - fixed)))
                    check, trace = evolve(prefix + u, k0, first + n)
                    assert check == codes + target
                    assert trace[-1][2] == k + (k0 - K0) - count + t
                    assert all(
                        250 * P > 1 << i
                        and 100 * (P * 3**80 + q) < 545 * (1 << i) * 3**80
                        for i, (P, q, k1, r1) in enumerate(trace, 1)
                    )
                    classes.append([u, t, count - t, k0, check])
        answers.append([word, r, kinds, classes])
    return answers


def spectra():
    from functools import reduce
    from operator import xor

    from ..fiftysix.commonorbit import directed, signvec, support, transfers

    T = transfers()
    H = T["01022313324"][7]
    h = signvec(H, 0, 64)
    assert h[::-1] == signvec(H, 7, 64)
    X = reduce(xor, [x for x, t in enumerate(h) if t < 0])
    table = [
        [v * (-1) ** ((i & k).bit_count()) for i, v in enumerate(h)] for k in range(64)
    ]
    freq = list(map(sum, table))
    triple = min(
        (
            sum(
                m != 2 * (t[i] + t[j] + t[k]) for m, t in zip(freq, table, strict=True)
            ),
            i,
            j,
            k,
        )
        for i, j in combinations(range(64), 2)
        if (k := i ^ j ^ X) > j
    )
    single = min(
        sum(z != 2 * t[i] for z, t in zip(freq, table, strict=True)) for i in range(64)
    )
    quake = min(
        (sum(h[i] != s * h[i ^ k] for i in range(64)) // 2, k, s)
        for k in range(1, 64)
        for s in (-1, 1)
    )
    # Occupied corrected slices cannot be extremely sparse.
    assert triple[0] == single == 24 and quake[0] >= 5

    def cut(l):
        return 6 * l - 2 * sum(i.bit_count() for i in range(l))

    cheapest = []
    for r in range(1, 8):
        if r & 1:
            cheapest.append([r, 20 * r + 22 * (3 if r == 1 else r) + cut(22) - 64])
        else:
            cheapest.append(
                [
                    r,
                    min(
                        20 * r + j * r + (22 - j) * max(4, r) + cut(2 * j) - 64
                        for j in range(23)
                    ),
                ]
            )
    # Explicit general permutation satisfying every first XOR equation.
    # Label two top layers of each duplicated square oppositely.
    g = [-1] * 128
    for j in range(11):
        a, b = 2 * j, 2 * j + 1
        z = 4 * j
        for r, (lo, hi) in enumerate([(a, b), (a + 42, b + 42)]):
            g[lo] = z + 2 * r + 64 * r
            g[hi] = g[lo] ^ 64
            g[lo + 64] = z + 2 * r + 1
            g[hi + 64] = g[lo + 64] ^ 64
    for i in range(22, 42):
        g[i] = 44 + i - 22
        g[i + 64] = g[i] + 64
    # Change orientations on matched residues to satisfy the absolute equation.
    v = reduce(xor, g[64:])
    assert v in [0, 64]
    if v != 64:
        g[22], g[86] = g[86], g[22]
    residues = [
        reduce(xor, (g[x] ^ g[x + 64] for x in range(i, 64, 42))) for i in range(42)
    ]
    assert set(residues) == {64}
    before = []
    for w in T["labels"].values():
        for j in range(42):
            Z = signvec(w, j, 64)
            F = [0] * 128
            for k, letter in zip(g, Z + [-t for t in Z], strict=True):
                F[k] = letter
            assert not reduce(xor, (i for i, t in enumerate(F) if t < 0))
            before.append([support(Z), support(F)])
    high = []
    for i in range(1, 128):
        r = [(i & t).bit_count() & 1 for t in g]
        for j in range(7):
            r = [r[k] ^ r[k ^ (1 << j)] if k >> j & 1 else r[k] for k in range(128)]
        high.append(max(k.bit_count() for k, t in enumerate(r) if t))
    return {
        "X": X,
        "triple": triple,
        "needed": quake,
        "cut": [cut(i) - i for i in range(1, 24)],
        "cheapest": cheapest,
        "permutation": g,
        "work": directed(g),
        "degrees": sorted(Counter(high).items()),
        "spectra": sorted(Counter(map(tuple, before)).items()),
    }


def run(times=None, inputs=None):
    return {
        f.__name__: f()
        for f in (
            reserve,
            assignment,
            horizons,
            entrance,
            routed,
            spectra,
            addresses,
            watch,
            signals,
            packing,
        )
    }
