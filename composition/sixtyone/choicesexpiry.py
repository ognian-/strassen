"""Reserve coloring offers under a late change and locate the surviving price."""

from functools import cache

from ..fiftyeight.choicescover import bits, cheapest
from ..fiftyfive.splitcores import OLD, colors
from ..fortyseven.common import past
from ..sixty.choicesbase import emit
from ..sixty.choiceswheel import splice


def lifts(d):
    H, _rim, hub = splice(d)
    cut = [p for p in H if hub not in p]
    old = [(a, b) for a, b in cut if max(a, b) < 14]
    cases = []
    for Q in (OLD, *((q,) for q in OLD)):
        assignments = list(colors(14, old + list(Q), start=(0,)))
        assert all(c[3] == c[4] for c in assignments)
        cases.append(assignments[0])
    rows = {}
    edge = [(i, (i + 1) % d) for i in range(d)]
    views = [
        tuple(1 << i | 1 << j for i, j in edge),
        tuple(1 << i | 1 << ((i + 2) % d) for i in range(d)),
    ]
    for word in colors(d, edge, start=(0, 1)):

        def serve(mask, word=word):
            return all(
                len({word[i] for i in range(d) if mask >> i & 1 == j}) <= 2
                for j in range(2)
            )

        offer = tuple(
            sum(1 << i for i, m in enumerate(read) if serve(m)) for read in views
        )
        for base, Q in zip(cases, (OLD, *((q,) for q in OLD)), strict=True):
            c = [(x - base[3]) % 3 for x in base] + list(word[1:])
            assert all(c[i] != c[j] for i, j in cut + list(Q))
        # One representative per consecutive offer. Retain all at five.
        if offer[0]:
            i = next(i for i in range(d) if word.count(word[i]) == 1)
            assert offer[0] == 1 << i | 1 << ((i - 1) % d)
            assert i not in rows
            rows[i] = [*offer, word]
    assert len(rows) == d
    return cases, [rows[i] for i in range(d)]


def prices(offers, k, only_independent):
    n = len(offers)
    full = (1 << n) - 1
    served = [0]
    for i in range(1, full + 1):
        bit = i & -i
        served.append(served[i ^ bit] | offers[bit.bit_length() - 1])
    good = [i for i, x in enumerate(served) if x == full]

    @cache
    def pay(early, loss):
        return (
            min(
                (x.bit_count(), x)
                for x in good
                if x & early == early and not (x & loss & ~early)
            )
            if served[full ^ (loss & ~early)] == full
            else (n + 1, None)
        )

    losses = [
        u
        for u in range(full + 1)
        if u.bit_count() <= k
        and (not only_independent or not u & ((u << 1) | (u >> (n - 1))))
    ]
    table = []
    for a in range((n + 3) // 2):
        allstarts = []
        for i in range(1, 1 << n):
            if i.bit_count() == a:
                allstarts.append(i)
        if a == 0:
            allstarts = [0]
        # Fixed reservations do not depend on the unknown loss.
        tests = []
        for x in allstarts:
            # A rotated word has the same value.
            if x > min(((x << j) | (x >> (n - j))) & full for j in range(n)):
                continue
            t, worst = max((pay(x, u)[0], u) for u in losses)
            tests.append((t, x, worst))
        s, x, u = min(tests)
        table.append([a, s, x, u, pay(x, u)[1], tests])
    pay.cache_clear()
    return table


def actual():
    d = past(57, "outwalk")[0]["timing"]
    clients = d["appointments"]
    first = [[2278939], [2672131, 2672155], [689683, 2672144, 2835987]]
    labels = [t[0] for t in clients]
    six = sum(1 << labels.index(x) for G in first for x in G)
    triple = sum(1 << labels.index(G[0]) for G in first)
    allclients = (1 << 64) - 1
    cases = []
    types = [0]
    for x in bits(six):
        types += [r | x for r in types]
    for day in (42, 43, 44):
        current = [(j, x) for j, (x, v) in enumerate(d["sets"]) if v >= day]
        cuts = []
        for remove in [None] + [i for i, x in current if x.bit_count() > 1]:
            rows = [x for i, x in current if i != remove] + list(bits(allclients))
            cover = cheapest(rows, allclients)
            costs = [len(cover(x)) for x in types]
            cuts.append([remove, cover(triple), cover(six), cover(allclients), costs])
        labs = [i for i, x in current if x & six and x.bit_count() > 1]
        early = []
        # Commit a surviving prefix at 42, then issue remaining announcements after the next posted cutoff.
        for j, (m, v) in enumerate(d["sets"]):
            if v < 42 or m.bit_count() == 1:
                continue
            cover = cheapest(
                [x for i, x in current] + list(bits(allclients)), allclients
            )
            early.append(
                [j, cover(triple & ~m), cover(six & ~m), cover(allclients & ~m)]
            )
        cases.append({"date": day, "cuts": cuts, "relevant": labs, "prepaid": early})
    from ..fiftyseven import outwalk as o

    phys, pairs, (w, _), _ = o.jobs()
    share = []
    for i, (name, at, path) in enumerate(past(57, "outwalk")[0]["words"]):
        if not (d["sets"][65][0] >> i & 1):
            continue
        assert name == labels[i] and at == 37 and path[:5] == [-59, 174, -13, 58, -33]
        ops = [o.decode(pairs, w[at][0], r) for r in path + [-r for r in path[::-1]]]
        full = w[:at] + ops + w[at:]
        assert not o.s.ledger(full)
        assert (
            o.s.history(*phys, full, {at: at + len(ops)})["terminal"]
            == o.s.history(*phys, w)["terminal"]
        )
        share.append([name, path])
    assert len(share) == 8
    return {
        "shared": share,
        "appointments": clients,
        "original": d["sets"],
        "inputs": types,
        "cases": cases,
    }


def formula(n, r, k):
    m = n // 2
    if r:
        return m + 1 + min(k // 2, (m - r + 1) // 3)
    o = max(1, min(k, n // 3))
    return (n + o - 1 + o % 2) // 2


def paths():
    # Extend actual forbidden subsets to maximal choices, without using gaps.
    rows = []
    for n in range(1, 16):
        ind = [i for i in range(1 << n) if not i & (i << 1)]
        ext = [max(j.bit_count() for j in ind if j & i == i) for i in ind]
        raw = [
            min(e for i, e in zip(ind, ext, strict=True) if i.bit_count() <= k)
            for k in range(n + 1)
        ]
        cap = (n // 2 + (2 if n % 2 else 0)) // 3
        assert all(
            w == (n + 1) // 2 - min((k + n % 2) // 2, cap) for k, w in enumerate(raw)
        )
        rows.append([n, len(ind), raw])
    return rows


def run():
    data = []
    for d in (5, 7, 9):
        cert, rows = lifts(d)
        J = [r[0] for r in rows]
        patterns = []
        for k in range(1, d // 2 + 1):
            t = prices(J, k, True)
            m = d // 2
            threshold = 1 if k == 1 else m - 1
            assert [v[0] for v in t[1:] if v[1] == m + 1] == list(
                range(threshold, m + 2)
            )
            odd = min(k, d // 3)
            assert t[0][1] == (d + odd - (1 - odd % 2)) // 2
            assert all(y[1] == formula(d, y[0], k) for y in t)
            patterns.append([k, t])
        broken = prices(J, 2, False)
        assert all(r[1] == d + 1 for r in broken[:-1])
        data.append(
            {
                "size": d,
                "anchors": cert,
                "pivots": rows,
                "nonconflicting": patterns,
                "full": broken,
            }
        )
    W = [r[1] for r in data[0]["pivots"]]
    assert {q.bit_count() for q in W} == {4}
    return {
        "rim": data,
        "other": [prices(W, k, False) for k in (1, 2, 3, 4)],
        "paid": actual(),
        "paths": paths(),
    }


if __name__ == "__main__":
    emit(run)
