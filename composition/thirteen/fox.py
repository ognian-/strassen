"""Half-log observations on products, labelled clocks and exact jet scheduling."""

import json
from collections import Counter
from itertools import permutations, product, combinations
from math import prod
from time import perf_counter
from statistics import median
from ..campaign12 import ARCHIVE
from ..twelve.fox import rank, x
from ..label_pilot import fibres


def determinant(g):
    return sum(
        (-1) ** sum(a > b for a, b in combinations(p, 2)) * prod(row[j] for row, j in zip(g, p))
        for p in permutations(range(len(g)))
    )


def collision():
    panel = json.loads((ARCHIVE / "fox.json").read_text())["partial"]
    rows = panel["rows"][:12]
    n = [1, -2, -2, 2, 3, -2, -1, 1, 0, 0]
    if rank(rows) != 9 or any(x.evaluate(n, rows)):
        raise ArithmeticError("kernel")
    g = [[0] * 4 for _ in range(4)]
    for (i, j), a in zip(panel["types"], n, strict=True):
        g[i - 1][j - 1] = g[j - 1][i - 1] = a * (1 + (i == j))
    minor = determinant([r[:3] for r in g[:3]])
    if not minor or any(x.evaluate([1, 2, 3, 4], g)):
        raise ArithmeticError("rank three")
    # Integer-packed columns with a common shift prevent carry.
    # Bounds are twice the maximum mode product per pair type.
    bounds = (5, 7, 5, 2)
    profiles = list(product(*(range(k + 1) for k in bounds)))[1:]
    bound = max(bounds) ** 2 * 2
    shift = bound * max(sum(map(abs, r)) for r in rows)
    base = 2 * shift + 1
    packed = [sum(a * base**i for i, a in enumerate(col)) for col in zip(*rows)]
    linear = [[0] * 4 for i in range(4)]
    for (i, j), a in zip(panel["types"], packed):
        linear[i - 1][j - 1] = linear[j - 1][i - 1] = a
    unique = {}
    pairs = 0
    for i, u in enumerate(profiles):
        c0, c1, c2, c3 = [sum(a * b for a, b in zip(u, col)) for col in linear]
        for j in range(i, len(profiles)):
            pairs += 1
            a, b, c, d = profiles[j]
            key = c0 * a + c1 * b + c2 * c + c3 * d
            # Pack the ten actual multiplicities independently.
            w = 0
            for h, k in panel["types"]:
                w = (
                    w * (bound + 1)
                    + u[h - 1] * profiles[j][k - 1]
                    + (u[k - 1] * profiles[j][h - 1] if h != k else 0)
                )
            if unique.setdefault(key, w) != w:
                raise ArithmeticError("collision")
    return dict(
        kernel=n,
        matrix=g,
        minor=minor,
        bounds=bounds,
        pairs=pairs,
        weights=len(unique),
        unrestricted=[list(map(lambda a: max(0, a), n)), [max(0, -v) for v in n]],
    )


def clocks():
    def v(m, p):
        i = 0
        while m % p == 0:
            i += 1
            m //= p
        return i

    out = []
    for group in fibres():
        sizes = group["sizes"]
        ps = [2, 3, 5, 11]
        modes = [[v(m, p) for p in ps] for m in sizes]
        subsets = []
        for k in range(1, 5):
            for ids in combinations(range(4), k):
                exps = [sum(w[i] for i in ids) for w in modes]
                subsets.append(
                    dict(
                        primes=[ps[i] for i in ids],
                        clock=sorted(exps),
                        mixed=sum(all(w[i] for i in ids) for w in modes),
                        moments=[sum(a**j for a in exps) for j in range(1, 4)],
                    )
                )
        out.append(dict(sizes=sizes, modes=modes, subsets=subsets))
    return out


def jets(times):
    cases = [c + (x.BRANCH,) for c in x.CASES]
    freq = Counter(c[:i] for c in cases for i in range(2, len(c) + 1))
    candidates = [c for c, n in freq.items() if n > 1]
    inputs = {(a,): x.regular((a,)) for a in (x.G, x.M, x.R, x.BRANCH)}
    reference = inputs | {k: x.regular(k) for k in freq}
    sizes = {k: x.slots(v) for k, v in reference.items()}
    bills = {}
    for c in freq:
        w = Counter()
        if x.convolve(reference[c[:-1]], inputs[c[-1:]], w) != reference[c]:
            raise ArithmeticError("convolution")
        bills[c] = sum(w.values())
    caps = (202, 232, 256, 320)
    best = {}
    last = (1 << len(cases)) - 1
    transitions = 0
    for m in range(1 << len(candidates)):
        keep = [c for j, c in enumerate(candidates) if m >> j & 1]
        uses = {p: sum(1 << i for i, c in enumerate(cases) if c[: len(p)] == p) for p in keep}
        # At a case boundary all selected prefixes of completed cases
        # have been built. Keep only the longest one per pending case.
        starts = []
        held = []
        for d in range(last + 1):
            start = [
                max((p for p in keep if uses[p] & d and uses[p] >> i & 1), key=len, default=c[:1])
                for i, c in enumerate(cases)
            ]
            starts.append(start)
            held.append(set(inputs) | {p for i, p in enumerate(start) if not d >> i & 1})

        def steps(d, i):
            c = cases[i]
            future = held[d | 1 << i]
            live = held[d].copy()
            for j in range(len(starts[d][i]) + 1, len(c) + 1):
                key = c[:j]
                if key[:-1] not in live or key in live:
                    raise ArithmeticError("missing parent")
                live.add(key)
                peak = sum(sizes[v] for v in live)
                drop = live - future - ({key} if j < len(c) else set())
                live -= drop
                yield key, drop, peak
            if live != future:
                raise ArithmeticError("last use")

        dp = [{} for _ in held]
        dp[0] = {cap: (0, 0, ()) for cap in caps}
        for d in range(last):
            if not dp[d]:
                continue
            for i in range(len(cases)):
                if d >> i & 1:
                    continue
                work = peak = 0
                for c, drop, price in steps(d, i):
                    work += bills[c]
                    peak = max(peak, price)
                transitions += 1
                nxt = dp[d | 1 << i]
                for cap, (a, b, order) in dp[d].items():
                    if peak <= cap:
                        trial = a + work, max(peak, b), order + (i,)
                        if cap not in nxt or trial < nxt[cap]:
                            nxt[cap] = trial
        for cap, row in dp[last].items():
            if cap in best and row >= best[cap][0]:
                continue
            plan = []
            d = 0
            for i in row[2]:
                plan.extend(steps(d, i))
                d |= 1 << i
            best[cap] = row, keep, plan
    plans = {}
    for cap, ((work, peak, order), keep, plan) in best.items():
        durations = []
        for _ in range(5):
            buf = inputs.copy()
            w = Counter()
            sink = {}
            start = perf_counter()
            for key, drop, price in plan:
                buf[key] = x.convolve(buf[key[:-1]], buf[key[-1:]], w)
                if price != sum(sizes[v] for v in buf):
                    raise ArithmeticError("slots")
                if key[-1] == x.BRANCH:
                    sink[key] = buf[key]
                for k in drop:
                    del buf[k]
            durations.append(perf_counter() - start)
            if sum(w.values()) != work or buf != inputs or sink != {c: reference[c] for c in cases}:
                raise ArithmeticError("schedule")
        times[cap] = median(durations)
        plans[cap] = dict(
            work=work, peak=peak, order=order, keep=keep, convolutions=len(plan), ledger=w
        )
    return dict(transitions=transitions, policies=1 << len(candidates), plans=plans)


def run(times, inputs):
    return dict(collision=collision(), clocks=clocks(), jets=jets(times))
