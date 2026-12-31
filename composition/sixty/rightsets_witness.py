"""One physical count before the site choice or the reported loss."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations

from ..fiftyeight._rightsets_clients import FULL, active, command, lv, tables, union
from ..fiftyseven.rightsets import read
from .rightsets_common import emit


@cache
def top(words):
    return tuple(x for x in words if x and all(x == y or x & y != x for y in words))


@cache
def cover(words):
    @cache
    def solve(left):
        if not left:
            return ()
        if left & ~union(words):
            return None
        return min(
            ((x, *solve(left & ~x)) for x in words if x & (left & -left)),
            key=lambda t: (len(t), t),
        )

    return solve(FULL)


def fit(data):
    return cover(top(tuple(sorted(set(data)))))


def run():
    games = active()
    clients, multip, _ = lv.pack(games)
    active_ids = [u for (u,) in (v for v in clients if len(v) == 1)]
    need = [sum(1 << active_ids.index(i) for i in v) for v in clients]
    pairs = [sum(1 << i for i, v in enumerate(need) if not v & ~k) for k in range(64)]
    value = {pairs[k]: sum(1 << b for b in range(64) if not b & ~k) for k in range(64)}
    S = command(3)

    @cache
    def branch(a, word):
        p = [value[t] for t in word]
        if a == 2:
            return (p[0],) * 33
        if a == 1:
            one = two = three = four = 0
            for i in range(1, 11, 2):
                v = p[i] | p[i + 1]
                four |= v & three
                three |= v & two
                two |= v & one
                one |= v
            return tuple(k | p[0] | z for k in (two, three, four) for z in p)
        out = []
        for h in range(1, 4):
            for q in range(11):
                good = (1 << 64) - 1
                for m in lv.stocks(h):
                    avail = m | (1 << q >> 1)
                    good &= union(
                        z for z, s in zip(p, S, strict=True) if not s & ~avail
                    )
                out.append(good)
        return tuple(out)

    @cache
    def words(w):
        return top(tuple(pairs[t] for t in range(1, 64) if w >> t & 1))

    # R[u][h,site][word] is one actual prescription. Keep every distinct word
    # for the same encoder test, since different sites can dominate differently.
    records = defaultdict(list)
    for line in tables(games):
        u, a, c, e, f, g, *v = map(int, line.split())
        records[u].append((a, (c, e, f, g), tuple(v)))
    constant = next(z for z in records[1023] if z[0] == 0)[-1]
    pool = [{} for _ in range(33)]
    counts = []
    common = [Counter() for _ in range(3)]
    installed = [Counter() for _ in range(3)]
    uniform = [Counter() for _ in range(3)]
    first = [{} for _ in range(3)]
    choices = [[] for _ in range(3)]
    fixed = []
    uniform3 = []
    for u in range(1024):
        index = defaultdict(dict)
        if u != 1023:
            vals = tuple(0 if s == u else v for s, v in zip(S, constant, strict=True))
            records[u].append(
                (0, ((1 << min(6, u.bit_count() + 1)) - 1, 0, 0, 0), vals)
            )
        local = [{} for _ in range(33)]
        enc = [None] * 3
        for a, C, vals in records[u]:
            d = (u, a, C)
            if a == 1:
                b1, b2 = branch(a, vals[:11]), branch(a, vals[11:])
                flags = [x & y for x, y in zip(b1, b2, strict=True)]
            else:
                flags = branch(a, vals)
            per = [0, 0, 0]
            for t, w in enumerate(flags):
                for v in words(w):
                    local[t].setdefault(v, d)
                    pool[t].setdefault(v, d)
                    if t % 11:
                        per[t // 11] |= v
            for q in range(10):
                Z = words(flags[23 + q])
                if Z:
                    index[q].setdefault(Z, d)
            if per[2] == FULL:
                T = {q: words(flags[23 + q]) for q in range(10)}
                can = fit(z for A in T.values() for z in A)
                sites = []
                for l in range(1, 4):
                    for subset in combinations(range(10), l):
                        menu = fit(x for q in subset for x in T[q])
                        if menu and len(menu) <= 3:
                            sites.append(
                                [
                                    subset,
                                    [
                                        (x, next(q for q in subset if x in T[q]), d)
                                        for x in menu
                                    ],
                                ]
                            )
                    if sites:
                        break
                uniform3.append([d, len(can), sites])
            for h, y in enumerate(per):
                if y == FULL and enc[h] is None:
                    D = {}
                    for q in range(1, 11):
                        for v in words(flags[h * 11 + q]):
                            D.setdefault(v, (q - 1, d))
                    if (z := fit(D)) and len(z) <= 3:
                        enc[h] = [(v, *D[v]) for v in z]
        row = []
        for h in range(3):
            D = {}
            L = []
            for q in range(11):
                T = local[h * 11 + q]
                L.append(len(fit(T) or ()))
                if q:
                    for w, d in T.items():
                        D.setdefault(w, (q - 1, d))
            solution = fit(D)
            n = len(solution or ())
            common[h][n] += 1
            if enc[h]:
                uniform[h][len(enc[h])] += 1
            if solution:
                best = min((x for x in L[1:] if x), default=0)
                installed[h][best] += 1
                if h == 2:
                    for q, sched in index.items():
                        if not L[q + 1]:
                            continue
                        for r in range(1, 4):
                            opt = None
                            for group in combinations(sched, r):
                                M = {v: (q, sched[Z]) for Z in group for v in Z}
                                if (c := fit(M)) and len(c) <= 3:
                                    opt = [(v, *M[v]) for v in c]
                                    break
                            if opt:
                                break
                        assert opt
                        fixed.append([u, q, r, opt])
                sample = [(w, *D[w]) for w in solution]
                choices[h].append([u, sample, enc[h], sorted(D)])
                first[h].setdefault(n, sample)
            row.append([L, n, enc[h] is not None, FULL ^ union(D)])
        counts.append(row)
    summary = []
    prior = read("servicecost", 59)["witness"]
    for t, D in enumerate(pool):
        W = top(tuple(sorted(D)))
        assert len(fit(D) or ()) == prior["sites"][t][2]
        summary.append(W)
    orders = []
    for h in range(3):
        D = {
            v: (q - 1, d) for q in range(10, 0, -1) for v, d in pool[h * 11 + q].items()
        }
        layout = [(v, *D[v]) for v in fit(D)]
        orders.append(layout)
        assert len(layout) == len(prior["mobile"][h][1])
    out = {
        "clients": clients,
        "weights": multip,
        "uniform": uniform,
        "counts": counts,
        "common": common,
        "installed": installed,
        "top": summary,
        "first": first,
        "layouts": orders,
        "solutions": choices,
        "fixed": fixed,
        "uniform3": uniform3,
        "actual": actual(
            games,
            clients,
            [layout for _, _, _, layout in fixed]
            + [z for _, _, P in uniform3 for Q, z in P],
        ),
    }
    return out


def actual(games, clients, layouts):
    # Compile replies on all eighteen games. Use the same command within an
    # instruction for every client, including the twelve automatic games.
    active = {x for pair in clients for x in pair}
    free = set(games) - active
    assert len(free) == 12
    _, permit = lv.direct(games)
    stocks = [1023] + [x for h in range(1, 4) for x in lv.stocks(h)]
    logs = []
    for menu in layouts:
        traces = []
        for w, q, (u, a, C) in menu:
            ids = sorted(
                free | {i for j, row in enumerate(clients) if w >> j & 1 for i in row}
            )
            V = [v for v in command((1 << (2 - a)) - 1) if v != u]
            calls = []
            for g in C:
                if not g:
                    continue
                allowed = [v for v in V if all(permit(i, u, g, v) for i in ids)]
                calls.append(
                    [
                        g,
                        allowed,
                        [
                            next(v for v in allowed if v & ~(m | (1 << q)) == 0)
                            for m in stocks
                        ],
                    ]
                )
            traces.append([w, q, u, ids, calls])
        reached = []
        for pair in combinations(sorted(games), 2):
            reached.append(
                next(j for j, r in enumerate(traces) if set(pair) <= set(r[3]))
            )
        assert len(reached) == 153
        logs.append([traces, reached])
    # Test if a client address can be postponed on the two ordinary families.
    full = {*games}
    long = []
    for g in [15, 48]:
        common = [v for v in command(1) if all(permit(i, 887, g, v) for i in full)]
        delayed = [
            1023 ^ m for m in stocks if not any(v & ~(m | 64) == 0 for v in common)
        ]
        long.append([g, common, delayed])
    return {"layouts": logs, "stock": stocks, "postpone": long}


if __name__ == "__main__":
    emit(run)
