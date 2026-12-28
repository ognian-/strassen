"""Price a two-step projected selector under a single prior switch."""

from collections import Counter
from functools import cache
from math import comb

from ..fiftyfive import selectorbank as lv


def propagate(rows):
    words = {x for x, d, _ in rows}
    fault = {x: {x} | {x ^ (1 << j) for j in range(9)} for x in words}
    estimates = []
    for _ in range(2):
        new = {x: set() for x in words}
        for _, cmd in lv.edits():
            for x, Y in fault.items():
                z = cmd[x]
                if z in words:
                    new[z].update(cmd[y] for y in Y)
        assert all({511 - y for y in Y} == new[511 - x] for x, Y in new.items())
        estimates.append(new)
        fault = new
    return estimates


def menu(rows, observed):
    bad = {
        q: sum(1 << x for x, d, c in rows if d and not d & q)
        for q in (0, *lv.SINGLES, *lv.PAIRS)
    }
    O = {x: sum(1 << y for y in Y) for x, Y in observed.items()}
    active = sum(1 << x for x in O)
    dirty = any(len(Y) > 1 for Y in observed.values())

    @cache
    def totals(H):
        return [sum(c[l] for x, d, c in rows if H >> x & 1) for l in lv.LAWS]

    @cache
    def ask(L):
        if dirty:
            return sum(1 << x for x, U in O.items() if U & L)
        return L & active

    best = {}
    for a in (0, *lv.SINGLES):
        hard = 0
        for x, U in O.items():
            if bad[a] >> x & 1:
                hard |= U
        for k, L in enumerate(lv.closure(hard)):
            if not k:
                continue
            H = ask(L)
            b = next((q for q in (*lv.SINGLES, *lv.PAIRS) if not H & bad[q]), None)
            if b is None:
                continue
            assert not bad[a] & ~H
            r = lv.update(lv.update(k)).bit_count()
            for n, m in enumerate(totals(H)):
                v = (
                    a.bit_count() * 20 * lv.SCALES[n]
                    + (b.bit_count() - a.bit_count()) * m
                )
                key = (n, k.bit_count(), r)
                u = (v, k, a, b)
                if key not in best or u < best[key]:
                    best[key] = u
    return best


def policy(book, priors, origin, n, fee, err, best, direct, table):
    other = 3 - origin
    m = sum(a != b for a, b in zip(book[origin], book[other], strict=True))
    patch = 1 + min(40, 5 + (comb(20, m) - 1).bit_length() + m)
    den = 40 * lv.SCALES[n] * fee

    def prefix(a, b):
        cost = sum(
            (1 + (x != "0")) * t for x, t in zip(book[a], priors[b], strict=True)
        )
        return cost * lv.SCALES[n] * fee + den // fee

    sender = [prefix(origin, j) for j in (origin, other)]
    after = prefix(other, other)
    installs = [(0, max(sender) + 1, ["none"])]
    if table:
        installs.append((521, 2 * direct * fee + den // fee, ["trusted"]))
    for (l, d, r), (v, k, a, b) in best.items():
        if l != n:
            continue
        setup = r + 9 * (d != 9) + (1 << (d - 1))
        effort = 3 * r + 2 if err == "transient" else r
        installs.append(
            (setup, 2 * v * fee + (1 + effort) * den // fee, ["mask", k, a, b, r])
        )
    lines = []
    for cost, z, name in installs:
        if z > max(sender) and cost:
            continue
        first = min(sender[0], z)
        second = min(sender[1], z)
        use = int(z < sender[0]) + 2 * int(z < sender[1])
        lines.append((cost * den, first + second, [name, use, 0]))
        if after < second:
            lines.append(((cost + patch) * den, first + after, [name, use & 1, patch]))
    # Keep cheapest setup for each recurring bill. Then discard dominated slopes.
    options = []
    v = None
    for a, b, name in sorted(lines):
        if v is None or b < v:
            options.append((a, b, name))
            v = b
    hull = lv.envelope(options)
    return [
        n,
        fee,
        origin,
        int(table),
        den,
        patch,
        [[x, y, a // den, b, name] for x, y, a, b, name in hull],
    ]


def study(s):
    rows = lv.frequencies(s)
    _, priors, books = lv.family(s)
    first, second = propagate(rows)
    new = sorted((x, y) for x, A in second.items() for y in A - first[x])
    tally = Counter(x ^ y for x, y in new)
    ok = menu(rows, {x: {x} for x, _, _ in rows})
    bad = menu(rows, second)
    levels = {}
    for err in ("reliable", "transient", "persistent"):
        current = bad if err == "persistent" else ok
        data = []
        for n in range(3):
            direct = min(v for (l, d, r), (v, *_) in ok.items() if l == n)
            for fee in (32, 64):
                for origin in (1, 2):
                    for table in (False, True):
                        data.append(
                            policy(
                                books,
                                priors,
                                origin,
                                n,
                                fee,
                                err,
                                current,
                                direct,
                                table,
                            )
                        )
        levels[err] = data
    return {
        "changes": [sorted(tally.items()), new[:5]],
        "menus": [len(ok), len(bad)],
        "prices": levels,
    }


def run(times, inputs):
    return {s: study(s) for s in (lv.JOINT, lv.ORDER)}
