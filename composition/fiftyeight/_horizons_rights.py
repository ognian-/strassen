"""Critical fees, tripled activity, and physical loss in retained frames."""

import json
from collections import Counter
from itertools import combinations, product

from ..fiftyseven import horizons_purchases as pur
from ..fiftyseven.horizons_geometry import BASE
from ..fiftysix import rewrites

LETTERS = [(7, 2, 1), (11, 2, 1), (19, 2, 1), (24, 4, 1), (24, 2, 9), (26, 2, 1)]
RAW = [27, 29, 34, 44, 44, 45]


def issue(groups, raw, active):
    # Repeated order. Minimize action bill, then maximum gap to prefix minimum.
    costs = [
        [(min((len(pur.swaps(row, raw[q])), q) for q in g)) for g in groups]
        for row in (active + active)[:18]
    ]

    def solve(limit, eps):
        G = {(0,) * 6: (0, ())}
        hist = []
        for j, cost in enumerate(costs):
            H = {}
            for occ, (t, path) in G.items():
                for h, (v, i) in enumerate(cost):
                    if occ[h] == 3 or limit and t + v > limit[j] + eps:
                        continue
                    o = occ[:h] + (occ[h] + 1,) + occ[h + 1 :]
                    y = t + v, path + ((h, i),)
                    if o not in H or H[o] > y:
                        H[o] = y
            if not H:
                return None, None
            G = H
            hist.append(min(x[0] for x in G.values()))
        return hist, G[(3,) * 6]

    minima, answer = solve([], 0)
    for gap in range(minima[-1] + 1):
        _, record = solve(minima, gap)
        if record and answer[0] == record[0]:
            return [minima, gap, list(record[1])]


def tripled():
    raw, sig, active, arrivals = pur.alphabets()
    data = pur.past(54, "priorityclauses")
    masks = [pur.expand(q, len(data["marks"])) for q in data["parts"]]
    E, L = pur.letters("recent", data, masks)
    F = tuple(L[t] for t in LETTERS)
    assert all(
        (t[2], t[1]) in arrivals and t[0] == sig[i]
        for t, i in zip(LETTERS, RAW, strict=True)
    )
    assert all(pur.private(F))
    # For this installation all clauses on incumbents have at least three hits.
    U = pur.union(F)
    X = [
        (i, x, key)
        for x, V in E.items()
        if x & ~U
        for key in V
        for i, t in enumerate(sig)
        if t == key[0]
    ]
    from functools import cache

    @cache
    def adjacent(i):
        ok = {l for l in range(len(raw)) if len(pur.swaps(raw[l], raw[i])) <= 1}
        return [v for v in X if v[0] in ok]

    P = pur.private(F)

    def costs(h, first):
        r = RAW[h]
        ys = [(i, x, key) for i, x, key in adjacent(r) if i in first and P[h] & ~x]
        if not ys:
            return None
        # First survivor pair plus incoming. Price second response for every possible outgoing.
        ans = []
        for j, x, key in ys:
            items = [(i, L[t]) for i, t in zip(RAW, LETTERS, strict=True)] + [(j, x)]
            want = []
            ok = True
            for k, (i, y) in enumerate(items):
                picks = []
                for l, z, w in adjacent(i):
                    if l not in first:
                        continue
                    # If withdrawing a broken survivor, F[h] is now single. Every other
                    # old member has a duplicate, even if its group is also hit.
                    a = k == h and bool(P[h] & ~(x | z))
                    b = k != 6 and bool(x & ~(U | z))
                    c = bool(z & ~(U | (x if k != 6 else 0)))
                    picks.append((int(a) + int(b) + int(c), l, w))
                if not picks:
                    ok = False
                    break
                want.append(max(picks))
            if ok:
                ans.append(
                    (min(q[0] for q in want), sum(q[0] for q in want), j, key, want)
                )
        if not ans:
            return None
        result = max(ans)
        # Replay against the full clause incidence after both replacements.
        _, _, j, key, want = result
        slots = F * 3
        first_issued = slots[:h] + (L[key],) + slots[h + 1 :]
        assert len(pur.hits(first_issued, 2)) == 3
        for k, (num, i, w) in enumerate(want):
            at = k + 6 if k < 6 else h
            revised = first_issued[:at] + (L[w],) + first_issued[at + 1 :]
            assert len(pur.hits(revised, 1)) == num
        return result

    panel = {}
    for name, pool in [
        ("frozen", set(RAW)),
        ("extra", {*RAW, 42}),
        ("all", set(range(len(raw)))),
    ]:
        panel[name] = [costs(i, pool) for i in range(6)]
    prefix = issue([[q] for q in RAW], raw, active)
    options = [(7,), (11,), (19,), (24,), (24,), (25, 26)]
    cheapest = issue(
        [[i for i, t in enumerate(sig) if t in group] for group in options], raw, active
    )
    return {"issue": prefix, "open": cheapest, "panel": panel}


def toll():
    pur.alphabet()
    alpha = pur.increments(1, 0)
    beta = pur.increments(1, 1) - alpha
    cases = {}
    for cols in (5, 6):
        for cap in range(4):
            masks = [i for i in range(8) if i.bit_count() <= cap]
            gains = [
                [(int(alpha[i, j]), int(beta[i, j])) for j in range(cols)]
                for i in masks
            ]
            maxima = list(map(max, zip(*gains, strict=True)))
            shared = [i for i, row in zip(masks, gains, strict=True) if row == maxima]
            cases[f"{cols}/{cap}"] = shared
    # Pure substitute repetitions versus a paid mandatory bundle.
    rows = []
    for N in [2, 3, 7, 17, 100]:
        winners = []
        fees = [sum(x for j, x in enumerate((2, 1, 1)) if i >> j & 1) for i in range(8)]
        X = pur.increments(N, 1)
        for t in (N - 1, N, N + 1, 2 * N - 1, 2 * N, 2 * N + 1):
            value = [int(t * x[5] - N * fee) for x, fee in zip(X, fees, strict=True)]
            winners.append([t, [i for i, w in enumerate(value) if w == max(value)]])
        rows.append([N, winners])
    return {"shared": cases, "winners": rows}


def damage():
    menu = json.loads((BASE.parent / "campaign56/rewrites.json").read_text())["all"]
    hist = Counter()
    logs = []
    for i, (order, sample) in enumerate(
        zip(rewrites.assignments(7), menu, strict=True)
    ):
        V = rewrites.reduce_rows(
            [
                tuple(pow(x, j, 7) for x in a)
                for j in range(3)
                for a in (range(7), order)
            ],
            7,
        )
        d = len(V)
        cases = []
        for C in (sample["basis"], sample["tight_writes_basis"] or sample["basis"]):
            T = [rewrites.lift(V, x) for x in C]
            assert all(y[:5] == tuple(x) for y, x in zip(T, C, strict=True))
            K = [j for j, t in enumerate(T) if not t[5]]
            price = {}
            for k in range(min(len(K), d - 1) + 1):
                for H in combinations(K, k):
                    cost = d + 1 - k + max(2, sum(bool(T[j][6]) for j in H))
                    price[sum(1 << j for j in H)] = cost
            free = min(price.values())
            assert free == (sum(sample["writes"]) if not cases else 4)
            # If a committed retained slot was destroyed it must be rewritten, regardless of hints.
            bills = [
                min(v for b, v in price.items() if not (b >> j & 1))
                for j in range(len(C))
            ]
            masks = [b for b, v in price.items() if v == free]
            setall = (1 << len(C)) - 1
            q = {setall: 0}
            for h in masks:
                for t, n in list(q.items()):
                    q[h & t] = min(n + 1, q.get(h & t, len(C) + 1))
            cases.append(
                [free, bills, q.get(0), min(v + bool(b) for b, v in price.items())]
            )
        logs.append(cases)
        for j, (free, bills, hint, committed) in enumerate(cases):
            hist[j, free, max(bills), hint or 0, committed] += 1
    return {"histogram": [[*k, v] for k, v in sorted(hist.items())], "prices": logs}


def split_bound():
    # Project the complete split-mate census onto simultaneous transversals.
    path = pur.Path(pur.__file__).parent.parent / "fiftysix/_privatepanels.txt"
    data = pur.past(54, "priorityclauses")
    masks = [pur.expand(q, len(data["marks"])) for q in data["parts"]]
    archive = pur.past(56, "retained")
    out = {}
    for mode in ("first", "recent"):
        D = sorted({b for i, j, b, u, v in archive[mode][0][4]})
        K = list(pur.letters(mode, data, masks)[0])
        family = []
        for line in path.read_text().splitlines():
            a, *row = line.split()
            if a != mode:
                continue
            F = tuple(K[int(s)] for s in row)
            U = pur.union(F)
            P = pur.private(F)
            V = pur.union(P)
            hit = [
                i
                for i, p in enumerate(P)
                if any(K[t] & V == p and not K[t] & ~U for t in D)
            ]
            family.append(hit)
        out[mode] = [
            D,
            len(family),
            max(map(len, family)),
            sum(bool(v) for v in family),
        ]
    return out


def trank(values):
    """Ternary row reduction with disjoint positive and negative supports."""
    piv = {}
    for x in values:
        y = 0
        while x | y:
            j = (x | y) & -(x | y)
            if j & y:
                x, y = y, x
            if j not in piv:
                piv[j] = x, y
                break
            v, u = piv[j]
            a, b = ~(x | y), ~(u | v)
            x, y = x & b | a & u | y & v, y & b | a & v | x & u
    return len(piv)


def early(m, a, b, which):
    """Known faulty half (which) only after b, order after a. Check each single-symbol prefix."""
    assert b <= a
    A = list(range(m))
    B = list(range(m, 2 * m + 1))
    cells = [0] * (2 * m + 1)
    writes = i = 0

    def step(update):
        nonlocal writes, i
        assert all(t < 1 << (i + 1) for t in update.values())
        for p, t in update.items():
            cells[p] = t
        i += 1
        writes += len(update)
        for k in range(2 * m + 1) if i <= 2 * b else (A, B)[which]:
            assert trank(cells[:k] + cells[k + 1 :]) == i, (m, a, b, which, i, k)

    n = 2 * b
    p = 2 * (a - b)
    k = min(n, 2 * m + 1 - n)
    for j in range(k):
        step({A[j]: 1 << j, B[j]: ((2 << j) - 1 if j == k - 1 else 1 << j)})
    if n > m:
        # Private symbols in one arm update the last common symbol in that arm.
        for group in (A, B):
            for dst in group[k:]:
                step({dst: 1 << i, group[k - 1]: cells[group[k - 1]] | (1 << i)})
        trusted = (B, A)[which]
        for dst in trusted[:p]:
            step({dst: 1 << i})
    else:
        G = (A, B)[which].copy()
        T = (B, A)[which].copy()
        if len(T) > m:
            G.append(T.pop())
        if n:
            T.remove(T[n - 1])
        u = p - len(T)
        if u > 0:
            r = (u + 1) // 2
            # Reserve r-1 trusted arrivals as coefficients of the coming relation.
            extra = 0
            for dst in T[: r - 1]:
                extra |= 1 << i
                step({dst: 1 << i})
            for j in range(r - 1):
                step({G[n + 2 * j]: 1 << i, G[n + 2 * j + 1]: 1 << i | cells[T[j]]})
            if n:
                S = (B, A)[which][n - 1]
                if u % 2:
                    step({G[n + 2 * r - 2]: 1 << i, G[0]: cells[G[0]] | extra | 1 << i})
                else:
                    step(
                        {
                            G[n + 2 * r - 2]: 1 << i,
                            G[n + 2 * r - 1]: cells[S] | extra | 1 << i,
                        }
                    )
                    T.append(S)
            else:
                step({G[2 * r - 2]: 1 << i, G[2 * r - 1]: 1 << i | extra})
                if (u + 1) % 2:
                    step({G[2 * r]: 1 << i, G[2 * r - 1]: cells[G[2 * r - 1]] | 1 << i})
        for dst in T[: 2 * a - i]:
            step({dst: 1 << i})
    assert i == 2 * a
    return writes + m - a


def guards():
    from ..fiftyseven.horizons_branch import corrections, updates

    charts = []
    for n, r in ((9, 2), (7, 1)):
        S = corrections(n, r, 6)
        charts.append([S["event"], len(S["rows"]), S["rows"][127]])
    rows = []
    for m in range(1, 8):
        for a, b in product(range(m + 1), repeat=2):
            extra = 0
            if b <= a and 2 * a > m:
                extra = max(0, (2 * (a - b) - m + 2) // 2)
            price = m + a + b + min(a, b) + extra
            if b <= a:
                assert all(early(m, a, b, h) == price for h in range(2))
            rows.append([m, a, b, price])
    return {
        "charts": charts,
        "prices": rows,
        "small": [updates(6, j)["writes"] for j in (3, 4)],
    }
