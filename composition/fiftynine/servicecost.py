"""Exact service dates, answer contracts and mutable destinations."""

from collections import Counter
from functools import cache
from itertools import combinations, combinations_with_replacement, product

from ..fiftyseven.rightsets import read


def execution():
    from ..fiftysix.causalbill import bill

    def load(counts, word):
        return 2 * counts[word] + sum(counts[word ^ j] for j in (1, 2, 4))

    def conditional(prior, target, total):
        # The target has a later rival on every receipt in this installation.
        k = load(prior, target)
        own = 55 * (k + 1) if k else 8 * (1 + (total[target] > 1))
        damaged = []
        for j in (1, 2, 4):
            w = target ^ j
            damaged.append(55 * load(prior, w) + 8 * (total[w] > prior[w]))
        return 4 + max(own, *damaged)

    hist = Counter()
    best = {}
    controls = []
    for digits in combinations_with_replacement(range(8), 11):
        m = Counter(digits + (0, 7))
        L = [load(m, j) for j in range(8)]
        if max(L) > 9:
            continue
        end = 4 + 55 * (max(L[i] for i in (3, 5, 6, 7)) - 1)
        hist[end] += 1
        if end == 389:
            assert m[7] == 1
        for pre in sorted(set(combinations(digits, 5))):
            a = Counter(pre)
            tail = Counter(digits) - a
            for t in tail:
                cost = conditional(a, t, m)
                if end in best and cost >= best[end][0]:
                    continue
                last = tuple((tail - Counter([t])).elements())
                code = pre + (t,) + last + (0, 7)
                results = bill(3, code, 0, 2)
                assert max(x[4] for x in results) == 444
                assert max(x[4] for x in results if x[0] == 11) == cost
                assert max(x[4] for x in results if x[0] == 18) == end
                best[end] = [cost, code, L]
    for end, (cost, code, L) in sorted(best.items()):
        near = []
        for i, w in enumerate(code[:-2]):
            later = next(j for j in (11, 12) if (code[j] ^ w).bit_count() <= 2)
            v = next(
                r
                for r in range(8)
                if max((r ^ w).bit_count(), (r ^ code[later]).bit_count()) <= 1
            )
            near.append([i + 6, later + 6, v])
        controls.append([end, hist[end], *best[end], near])
    # A permanent inversion uses up the only error.
    fixed = [i for i in range(32) if i.bit_count() % 2 == 0 and i not in (0, 15)][
        :11
    ] + [0, 15]
    cases = []
    for k in range(32):
        S = [i for i, w in enumerate(fixed) if (k ^ w).bit_count() <= 1]
        if len(S) > 1:
            assert k not in fixed and max(S[:-1]) < 11
            cases.append([k, [d + 6 for d in S]])
    return {"by_last": controls, "permanent": [fixed, cases]}


def fold():
    from ..fiftyfive.otherorigins import build
    from ..fiftysix.oneslot import BITS, OUT, repeat, step

    groups = read("fibrecost", 54)["groups"]
    contexts = read("dispatch", 24)["cells"]
    slots = {v[-1]: n for v, _, n, _ in groups}
    roots = {tuple(q): p for p, L, *_ in read("oneslot")["banks"] for q in L}
    perms = Counter(tuple(u for u, _ in p) for v, p, k, _ in groups if k in (2, 3))
    assert perms == {
        (1, 2, 4, 5, 8, 10): 14,
        (1, 2, 3, 4, 8, 12): 14,
        (1, 2, 4, 8, 10, 12): 12,
    }
    near = [
        [x, y, x ^ y]
        for x in slots
        if slots[x] == 2
        for y in slots
        if slots[y] == 3 and x & y == x and (x ^ y).bit_count() == 1
    ]
    core = None
    homes = {}
    for drop in roots:
        G, H, _ = build(groups, contexts, drop)
        assert repeat(G, H, contexts)[0]
        core_now = []
        for i, g in enumerate(G):
            if tuple(g) in roots:
                p = roots[tuple(g)]
                y = step(H, i, 258 ^ p)
                assert all(step(H, i, b) == i for b in [p, *OUT])
                assert G[y][-1] == (g[0] | 258)
                assert homes.setdefault(tuple(g), G[y]) == G[y]
                continue
            assert all(tuple(G[t]) not in roots for t in H[i])
            core_now.append((g, [G[t] for t in H[i]]))
        if core is None:
            core = core_now
        assert core == core_now
    # Both canonical routes avoid all changed entries.
    edges = {
        (tuple(g), b): tuple(row[i]) for g, row in core for i, b in enumerate(BITS)
    }
    initial = next(tuple(g) for g, _ in core if 258 in g)
    paired = []
    for x in sorted(slots):
        L = [b for b in OUT if b & x]

        def route(order, x=x):
            uses = []
            node = initial
            for b in order:
                uses.append((node, b))
                node = edges[node, b]
            assert x in node
            return uses

        f, g = route(L), route(L[::-1])
        if len(L) >= 2:
            assert set(f).isdisjoint(g)
            paired.append([x, len(L)])
    return {
        "templates": sorted(perms.items()),
        "core": len(core),
        "proper_up": near,
        "disjoint": paired,
        "homes": sorted(homes.items()),
    }


def witness():
    from ..fiftyeight._rightsets_clients import FULL, active, command, lv, tables, union

    games = active()
    E = lv.pack(games)[0]
    active_ids = [t[0] for t in E if len(t) == 1]
    demands = [sum(1 << active_ids.index(x) for x in t) for t in E]
    support = [
        sum(1 << j for j, q in enumerate(demands) if q & ~s == 0) for s in range(64)
    ]

    # Bits 0..20 are actual clients, the remaining 64 are simultaneous
    # subfamilies. The latter combine by OR only *after* demanding all
    # games in the chosen subfamily on a single surviving command.
    def mark(s):
        return support[s] | (sum(1 << a for a in range(64) if a & ~s == 0) << 21)

    closed = {support[s]: mark(s) for s in range(64)}
    S = command(3)

    @cache
    def branch(a, B):
        b = [closed[v] for v in B]
        out = []
        if a == 1:
            one = two = three = four = 0
            for j in range(1, 11, 2):
                v = b[j] | b[j + 1]
                four |= three & v
                three |= two & v
                two |= one & v
                one |= v
            return tuple(k | b[0] | b[q] for k in (two, three, four) for q in range(11))
        if a == 2:
            return (b[0],) * 33
        for h in range(1, 4):
            for q in range(11):
                z = mark(63)
                for raw in lv.stocks(h):
                    x = raw | (1 << q >> 1)
                    z &= union(t for t, w in zip(b, S, strict=True) if w & ~x == 0)
                out.append(z)
        return tuple(out)

    joint = [{} for _ in range(33)]
    simultaneous = [0] * 33
    one = []
    for line in tables(games):
        u, a, c, e, f, g, *values = map(int, line.split())
        plan = (u, a, c, e, f, g)
        if a == 1:
            b1 = branch(a, tuple(values[:11]))
            b2 = branch(a, tuple(values[11:]))
            flags = [x & y for x, y in zip(b1, b2, strict=True)]
        else:
            flags = branch(a, tuple(values))
        for t, w in enumerate(flags):
            simultaneous[t] |= w >> 21
            joint[t].setdefault(w & FULL, plan)
        if not one and union(w & FULL for w in flags[23:]) == FULL:
            one = [plan, [w & FULL for w in flags[23:]]]

    def cover(D):
        top = sorted(x for x in D if x and all(x == y or x & y != x for y in D))

        @cache
        def extend(U):
            if not U:
                return ()
            if U & ~union(top):
                return None
            return min(
                ((x, *extend(U & ~x)) for x in top if x & (U & -U)),
                key=lambda a: (len(a), a),
            )

        fit = extend(FULL)
        return [top, list(fit or ()), FULL ^ union(top)]

    previous = read("clientmenus")["cover"]
    rows = []
    for t, D in enumerate(joint):
        h, q = divmod(t, 11)
        both = cover(D)
        loss = cover({support[k] for k in range(64) if simultaneous[t] >> k & 1})
        old = next(p for p in previous if p[:4] == [h, q, 1, 1])
        assert sorted(support[j] for j in old[5]) == loss[0]
        rows.append([h + 1, q - 1, len(loss[1]), *both, [D[x] for x in both[1]]])
    side = []
    for t in (11, 22, 33):
        D = {}
        L = {}
        for j in range(t - 10, t):
            for x, v in joint[j].items():
                D.setdefault(x, (j % 11 - 1, v))
            for k in range(64):
                if simultaneous[j] >> k & 1:
                    L.setdefault(support[k], j % 11 - 1)
        both, loss = cover(D), cover(L)
        side.append(
            [t // 11, [[L[v], v] for v in loss[1]], [[*D[v], v] for v in both[1]]]
        )
    return {"clients": E, "sites": rows, "mobile": side, "common_H3": one}


def steering():
    from ..fiftyeight._rightsets_service import latch
    from ..fiftysix.swapsafe import BLOCKS, buy, rates, serve

    controls = read("rightsets", 58)["steering"]
    assert sorted(map(tuple, controls["states"][1])) == sorted(latch()[1])
    plans = []
    for (name, _, raw, orders, ids), (key, old) in zip(
        read("swapstreams"), controls["replays"], strict=True
    ):
        assert key == name
        data = [(len(w), bytes.fromhex(v)) for w, v in raw]
        groups = Counter(ids)
        rows = []
        for changing, fee in product((False, True), (-1, 0, 1, 2, 3, 4)):
            total = Counter()
            peak = 0
            for i, events in enumerate(orders):
                A, pair = 5, None
                costs = Counter()
                for k, idx in enumerate(events):
                    w, V = data[idx]
                    p, q = rates(k, changing)
                    if pair:
                        assert A >= 4
                        ceiling = 4 if changing else 1
                        if fee >= 0 and A < 4 + ceiling:
                            if w:
                                A -= fee
                                costs["retired"] += 1
                                costs["retired_good"] += int(w == 1)
                                pair = None
                            else:
                                costs["quiet"] += 1
                    ask = bool(pair) and ((fee >= 0 and not w) or A >= q + 4)
                    assert not ask or A >= q + 2 * min(2, w)
                    costs["expiry"] += int(bool(pair) and not ask)
                    saved, scan = serve(V, pair if ask and w < 2 else None)
                    A += saved - (2 * min(2, w) if pair else 0) - q * ask
                    costs["success"] += int(bool(saved))
                    assert saved or scan == BLOCKS
                    pair = buy(V, scan, "ack") if A >= p + 4 else None
                    if pair:
                        A -= p
                    assert A >= 0
                    peak = max(peak, 5 - A)
                costs["excess"] = 5 - A
                for c, v in costs.items():
                    total[c] += v * groups[i]
            if fee == -1:
                prior = next(row for a, b, row in old if a == 5 and b == changing)
                assert all(
                    total[c] == prior[c] for c in ("expiry", "success", "excess")
                )
            else:
                assert not total["expiry"]
            rows.append([int(changing), fee, peak, dict(total)])
        plans.append([name, rows])
    return {"states": latch(), "profiles": plans}


def crossing():
    from ..fiftyfour._borrow import Routes
    from ..fiftysix import firstvacancy as F
    from ..fiftysix import latepacking as L
    from ..fiftythree.owners import sources

    original, rosters = sources()
    results = []
    for j, candidate in enumerate(rosters):
        P, G, T = F.supplies(Routes(original, candidate))
        assert P[31] == {0, 89} and P[32] == {0, 157, 184}
        special = (0, 157, 170, 214, 211)
        incident = [
            [
                x,
                [i for i, t in enumerate(P) if x in t],
                sorted(sorted(t) for t in T if x in t),
            ]
            for x in special
        ]
        assert incident[2:] == [
            [170, [79], [[32, 157, 170], [170]]],
            [214, [80], [[26, 132, 214], [140, 214], [214]]],
            [211, [75], [[0, 211], [211]]],
        ]
        assert G[211] == {78, 84, 0} and G[0] == {89, 157, 184, 164, 211}
        assert not {32, 157, 170} & set(L.INDEPENDENT)
        assert not {22, 208} & set(L.INDEPENDENT)
        assert [x for x in P + T if len(set(L.INDEPENDENT) & x) > 1] == [P[2], P[36]]
        lower = []
        prior = read("movement", 58)
        for t, (path, _, _, _, both) in enumerate(read("firstvacancy")[j]["rows"]):
            price = prior["owners"]["prices"][j][t]
            assert len(set(price)) == 1
            base = min(price)
            if path[-1] == 170:
                assert path[-4:] == [211, 0, 157, 170]
                assert all(not set(both[-1]) & t for t in T if t & {170, 214})
                base += 1
            lower.append(base)
        results.append([incident, lower])
    return results


def protected():
    _, (_, D, _) = read("chargedcuts")[0][0][3][0]
    assert len(D) == 16
    prices = []
    for k in range(16):
        by_date = []
        for i in range(15):
            c = D[k] if k <= i else D[0]
            Q = [
                (D[i] - c + max(D[15] - D[j], (D[j - 1] - c) if j > i + 1 else 0), j)
                for j in range(i, 16)
            ]
            q = sorted(Q)
            third = q[min(2, len(q) - 1)]
            by_date.append(
                [
                    q[0],
                    q[1],
                    third,
                    min(Q[-2], third) if i < 14 else Q[-2],
                    min(Q[-1], third) if i < 14 else Q[-1],
                ]
            )
        prices.append(
            [[*max((*q[p], i) for i, q in enumerate(by_date))] for p in range(5)]
        )
    assert [prices[k][1][0] for k in (4, 5)] == [64, 70]
    assert [prices[k][2][0] for k in (4, 5, 6)] == [108, 86, 84]
    return {
        "D": D,
        "profiles": prices,
        "optimal": [min((q[p][0], k) for k, q in enumerate(prices)) for p in range(5)],
    }


def run(times, inputs):
    # Check inexpensive physical claims before rebuilding the count table.
    return {
        "crossing": crossing(),
        "protected": protected(),
        "steering": steering(),
        "execution": execution(),
        "fold": fold(),
        "witness": witness(),
    }
