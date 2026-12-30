"""Small independent checks on archived answers, forecasts and controller prices."""

from collections import Counter
from functools import cache
from itertools import combinations, combinations_with_replacement, product

from .rightsets import read


def stock():
    z = read("beforerate")
    old = read("ratebank")
    cat = z["questions"]["joint"]["catalogue"]
    assert z["questions"]["joint"]["levels"] == [16, 4, 144, 4, 5]
    assert len(old["five"]) == 32
    cols = [b for a, b in cat]
    full = 65535

    @cache
    def resolve(x, bank, quota):
        if x.bit_count() == 1:
            return x.bit_length() - 1
        if x.bit_count() > 1 << quota:
            return None
        for j in bank:
            a = x & cols[j]
            if 0 < a < x:
                u, v = resolve(a, bank, quota - 1), resolve(x ^ a, bank, quota - 1)
                if u is not None and v is not None:
                    return [j, u, v]
        return None

    def choices(b):
        return [j for j, c in enumerate(cols) if (b & c).bit_count() == 4]

    # 120 bits for the pairs still tied, plus 120 flags for single separators.
    splits = [
        sum(
            1 << p
            for p, (i, j) in enumerate(combinations(range(16), 2))
            if (x >> i ^ x >> j) & 1
        )
        for x in cols
    ]
    fullpairs = (1 << 120) - 1

    def seed():
        for j, col in enumerate(cols):
            if col.bit_count() != 8:
                continue
            left, right = choices(col), choices(full ^ col)
            assert not set(left) & set(right)
            for a, b in product(
                combinations_with_replacement(left, 2),
                combinations_with_replacement(right, 2),
            ):
                zero, one = fullpairs ^ splits[j], 0
                for x in a + b:
                    one, zero = (
                        (one & ~splits[x]) | (zero & splits[x]),
                        zero & ~splits[x],
                    )
                yield j, a + b, zero, one

    def check(root, tail, quota=3):
        x = cols[root]
        paths = []
        for i, k in enumerate(tail):
            left = tail[:i] + tail[i + 1 :]
            q, r = resolve(x, left, quota), resolve(full ^ x, left, quota)
            if q is None or r is None:
                return None
            paths.append([k, q, r])
        return paths

    from ..fiftysix.ratebank import split

    assert split(cat, old["menu"]) == old["tree"]
    assert all(split(cat, keys) is None for keys, _ in old["five"])
    profile = Counter()
    for j, c, u, v in seed():
        profile["bases"] += 1
        poss = [k for k, s in enumerate(splits) if not u & ~s]
        for x, y in combinations_with_replacement(poss, 2):
            assert v & ~(splits[x] | splits[y])
    # Smaller banks can be padded, even with repeated columns.
    j = 78
    tail = (15, 61, 4, 32, 7, 127, 132)
    assert len({cat[i][0][2] for i in (j, *tail)}) == 8
    paths = check(j, tail)
    assert paths and all(d["premium"] == 4 for _, _, d in z["arrival"])
    k, *second = few(cat)
    other = check(k, tuple(second), 4)
    assert other and len({cat[i][0][2] for i in (k, *second)}) == 7
    return {
        "bases": dict(profile),
        "policies": [[[j, *tail], paths], [[k, *second], other]],
        "service": z["arrival"],
    }


def few(cat):
    cols = [x for _, x in cat]
    pairs = sorted(
        combinations(range(16), 2),
        key=lambda p: sum((x >> p[0] ^ x >> p[1]) & 1 for x in cols),
    )
    masks = [
        sum(1 << p for p, (i, j) in enumerate(pairs) if (x >> i ^ x >> j) & 1)
        for x in cols
    ]
    full = (1 << 120) - 1
    slots = (1 << len(masks)) - 1
    cutters = [
        sum(1 << j for j, s in enumerate(masks) if s >> p & 1) for p in range(120)
    ]

    def dfs(zero, one, free, n):
        if not zero | one:
            return ()
        if n == 2:
            while zero and free:
                bit = zero & -zero
                zero -= bit
                free &= cutters[bit.bit_length() - 1]
            while free:
                k = (free & -free).bit_length() - 1
                u = one & ~masks[k]
                S = free
                while S and u:
                    bit = u & -u
                    S &= cutters[bit.bit_length() - 1]
                    u -= bit
                if S:
                    return (k, (S & -S).bit_length() - 1)
                free -= 1 << k
            return
        need = zero or one
        avail = free & cutters[(need & -need).bit_length() - 1]
        while avail:
            b = avail & -avail
            k = b.bit_length() - 1
            q = masks[k]
            tail = dfs(zero & ~q, (one & ~q) | (zero & q), free, n - 1)
            if tail is not None:
                return (k, *tail)
            free -= b
            avail -= b

    for n in (6, 7):
        for j, q in sorted(enumerate(masks), key=lambda e: -e[1].bit_count()):
            tail = dfs(full ^ q, 0, slots, n - 1)
            if tail:
                return (j, *tail)


def latch():
    def states(fs, w):
        paths = set()
        for lost in range(-1, w * len(fs)):
            x = [0] * len(fs)
            for k in range(w):
                for i, f in enumerate(fs):
                    if lost != k * len(fs) + i:
                        x[i] = f[x[i]]
            paths.add(tuple(x))
        return sorted(paths)

    main = (1, 2, 2)
    flip = (1, 0)

    def good(fs):
        return not set(states(fs, 2)) & set(states(fs, 1) + states(fs, 0))

    assert not any(good([main, b]) for b in product((0, 1), repeat=2))
    assert good([main, main]) and good([main, flip, flip])
    return [states([main, flip, flip], i) for i in range(3)]


def steer():
    from ..fiftyfive._guard import resolve, winners
    from ..fiftysix.swapsafe import BLOCKS, BUDGETS, buy, rates, serve

    logs = read("swapsafe")["series"][2]
    fault = read("swapfault")
    assert (
        fault["strong"][1] == 15
        and sum(v[-1] for v in read("swaptwo")["two"]) == 185976
    )
    _, step, x, pair, u, v, y, bad, good, _ = fault["failed"]
    assert step == 66 and [u, v] == [18, 17]
    a, b = bytes.fromhex(x), bytes.fromhex(y)
    pair = tuple(map(tuple, pair))
    assert buy(a, BLOCKS, "ack") == pair
    assert (
        list(map(list, resolve((2, pair), b)[0]))
        == bad
        != good
        == list(map(list, winners(b)))
    )

    def panel(tape, lock, opening, changing):
        A, pair = opening, None
        costs = [0] * 7
        peaks = []
        for k, (w, V) in enumerate(tape):
            p, q = rates(k, changing)
            ask = pair and A >= lock + q
            writes = lock // 2 * min(w, 2) if pair else 0
            saved, scan = serve(V, pair if ask and w < 2 else None)
            A += saved - writes - (q if ask else 0)
            expired = bool(pair) and not ask
            pair = buy(V, scan, "ack") if A >= p + lock else None
            fee = p if pair else 0
            A -= fee
            for i, l in enumerate(
                [
                    fee,
                    writes,
                    q if ask else 0,
                    saved,
                    bool(saved and w),
                    bool(ask and not saved),
                    expired,
                ]
            ):
                costs[i] += l
            assert A >= 0
            peaks.append(opening - A)
        assert peaks[-1] == sum(costs[:3]) - costs[3]
        return peaks, costs

    rows = []
    for (prg, _, events, orders, ids), (name, _, controls) in zip(
        read("swapstreams"), logs, strict=True
    ):
        assert name == prg
        events = [(len(w), bytes.fromhex(x)) for w, x in events]
        tapes = [[events[k] for k in order] for order in orders]
        groups = Counter(ids)
        record = []
        for opening, changing in product(BUDGETS, (False, True)):
            for lock in (4, 6):
                bills, totals = zip(
                    *(panel(t, lock, opening, changing) for t in tapes), strict=True
                )

                def total(xs, groups=groups):
                    return [
                        sum(w * groups[i] for i, w in enumerate(v))
                        for v in zip(*xs, strict=True)
                    ]

                peaks = total(bills)
                summary = [max(map(max, bills)), peaks[-1], max(peaks), total(totals)]
                if lock == 4:
                    prior = next(
                        b for b in controls if b[:3] == [opening, changing, "ack"]
                    )
                    assert prior[3:7] == summary and (not prior[7] or prior[7] == peaks)
                else:
                    record.append([opening, changing, *summary])
        rows.append(record)
    return {"states": latch(), "series": rows}


def clients():
    from ..fiftyfive import savedcount as lv

    D = read("clientmenus")
    games = lv.build()
    _, ok = lv.direct(games)
    out = []
    for h in (1, 2, 3):
        covers = [v for v in D["cover"] if v[0] == h - 1]
        assert all(63 not in v[5] for v in covers if h == 3 or not all(v[2:4]))
        assert all(v[4][0] != 1 and v[4][2] != 1 for v in covers)
        plans = [(31, 128, 2), (47, 132, 4), (55, 831, 8)]
        if h < 3:
            plans.append((63, 887, 48))
        masks = [x | 64 for i in range(h + 1) for x in lv.stocks(i)]
        for m, u, enc in plans:
            for i in D["active"]:
                if not (m >> D["active"].index(i) & 1):
                    continue
                for stock in masks:
                    v = (
                        64
                        if m != 63
                        else next(w for w in [1, 4, 16][: h + 1] if stock & w)
                    )
                    assert ok(i, u, 63 ^ enc, v) and ok(i, u, enc, 64)
        assert all(
            any(m & r == r for m, _, _ in plans[:3])
            for r in range(1, 64)
            if r.bit_count() <= 2
        )
        out.append(
            [h, len(masks), [[3, 3, 1]] + ([[1, h + 1, h + 2]] if h < 3 else [])]
        )
    return out


def execute():
    from ..fiftyfive.windowplay import probe
    from ..fiftyfour.latepilot import levels
    from ..fiftysix.causalbill import bill, checks
    from ..fiftythree.dates import last

    z = read("causalcode")
    assert checks() == read("causalbill")["margins"]
    assert min(min(row) for row in checks()) == 2305

    def cost(words, n, early, late, repeat):
        q = 0
        for w in range(1 << n):
            dates = [i for i, x in enumerate(words) if (x ^ w).bit_count() <= 1]
            if len(dates) < 2:
                continue
            c = words.count(w)
            if any(not early <= i < 13 - late for i in dates[:-1]) or c and not repeat:
                return None
            q = max(q, len(dates) - 1 + c)
        return q

    profiles = {}
    for e, f, T in z["windows"]:
        for n, both in enumerate(T):
            for r, t in enumerate(both):
                if t is not None:
                    q, words = t
                    assert cost(words, n, e, f, r) == q
                    profiles[e, f, n, r] = t
    seen = {}
    panels = []
    for (e, f, n, r), (q, _) in profiles.items():
        end = max(
            g
            for g in range(f, 14 - e)
            if (e, g, n, r) in profiles and profiles[e, g, n, r][0] == q
        )
        if q == 0:
            end = 13 - e
            words = z["empty"]
        else:
            words = profiles[e, end, n, r][1]
        key = e, end, n, r
        if key not in seen:
            L = bill(n, words, e, end)
            assert max(x[2] for x in L) == q
            seen[key] = [len(L), [max(v) for v in list(zip(*L, strict=True))[2:]]]
        panels.append([e, f, n, r, q, 13 - e - end, *seen[key]])
    q, words = profiles[0, 2, 3, 1]
    assert q == 8 and (words[5] ^ words[-1]).bit_count() == 1
    assert (1, 2, 3, 1) not in profiles and profiles[1, 1, 3, 1][0] == 23
    ctrl = read("causalwork")
    assert ctrl["old"][:6] == [66376, 11, 60, 1, 0, 18]
    ctl = ctrl["controlled"]
    trials = []
    for i, (*_, a, b) in enumerate(ctl["pilots"]):
        for j, (*_, x, y) in enumerate(ctl["services"]):
            if y - x not in (598, 601):
                continue
            for kind, end in ctl["follow"].items():
                row = {
                    "training": ctl["training"],
                    "batches": [*ctl["prefix"], [a, b, x, y, False], *end],
                }
                use, stop, d, extra, k, _, margin = probe(row)
                if not use:
                    continue
                V = levels(row)
                idle = last(row["batches"])
                assert k == 11 and idle == 18 and d == (11 if stop else 18)
                change = V[d - 6][0] - V[idle - 6][0]
                # Majority on one potentially damaged reply. Only one measured
                # service can be credited and the other two pay both readings.
                for bit in (0, 1):
                    assert (sum([bit, 1 - bit, bit]) >= 2) == bool(bit)
                trials.append(
                    [
                        i,
                        a,
                        b,
                        kind,
                        j,
                        margin,
                        d,
                        change,
                        change + 3,
                        change + extra + 2 * (x + y),
                    ]
                )
    assert {v[1] for v in trials} == {82, 79}
    return {"rows": panels, "measured": trials, "letters": z["letters"]}


def run():
    return {
        "primes": stock(),
        "witness": clients(),
        "steering": steer(),
        "execution": execute(),
    }
