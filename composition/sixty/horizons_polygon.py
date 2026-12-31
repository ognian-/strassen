"""Physical permutations at one step of travel and a mid-write observation."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, pairwise, permutations, product

import numpy as np

from ..fiftyeight import _rightsets_chain as code
from ..fiftynine.spiralreturns import steps


def panels(n, mark):
    p, E = steps(n)
    if mark:
        E = [x[E[0] < p // 2] for x in E]
    d = n - 2
    orders = list(permutations(range(1, n)))
    # An assignment with a different final pair has exactly the same home
    # responses, including the terminal lift. A one-crossing remedy must
    # bring one member of that pair across the last visible prefix cut.
    index = {r: i for i, r in enumerate(orders)}
    away = [index[(*r[:-3], r[-2], r[-3], r[-1])] for r in orders]
    sums = {0: E[0]}
    for w in range(1, (1 << (n - 1)) - 1):
        bit = w & -w
        sums[w] = sums[w ^ bit] + E[bit.bit_length()]
    turns = {w: (v // p).astype("b") for w, v in sums.items()}
    bins = []
    for order in orders:
        u = 0
        z = np.zeros_like(turns[0])
        for j, k in enumerate(order[:-1]):
            v = u | 1 << (k - 1)
            z |= (turns[v] - turns[u]) << j
            u = v
        bins.append(np.bincount(z, minlength=1 << d))
    bins = np.array(bins)
    if mark == "blind":
        bins = np.vstack([bins, bins[:, ::-1]])
        away = away + [i + len(away) for i in away]
    # Every projected law follows by integer regrouping of the full
    # histogram. Each dictionary id is local to its physical mask.
    laws = {}
    pos = {
        w: tuple((w % (1 << j)).bit_count() for j in range(1, d + 1))
        for w in range(1 << d)
    }
    for m in range(1 << d):
        h = [tuple(t for j, t in enumerate(x) if m >> j & 1) for x in pos.values()]
        labels = sorted(set(h))
        A = np.zeros((len(h), len(labels)), int)
        A[np.arange(len(h)), [labels.index(x) for x in h]] = 1
        table = {}
        tag = np.array(
            [table.setdefault(row.tobytes(), len(table)) for row in bins @ A]
        )
        laws[0, m] = tag
        laws[1, m] = tag[away]
    return laws


def targets(n, mark, size, laws):
    d = n - 2
    groups = [
        (r, k)
        for r in sorted({i for i, k in laws})
        for k in range(1, 1 << d)
        if k.bit_count() <= size
    ]
    fee = [k.bit_count() for _, k in groups]
    a, b = np.triu_indices(len(laws[0, 0]), 1)
    D = {}
    # Repeated use of any identical experiment can be assigned at home.
    for r, k in groups:
        z = laws[r, k]
        sep = (z[a] != z[b]).astype("b")
        if k.bit_count() > 1:
            sep *= 1 + np.minimum.reduce(
                [D[r, k ^ (1 << j)] for j in range(d) if k >> j & 1]
            )
        D[r, k] = sep
    # Pack by gain thresholds. Remove nonbinding obligations by set inclusion.
    seen = {}
    for g in sorted(groups, key=lambda g: g[1].bit_count()):
        if np.any(D[g]):
            seen.setdefault(D[g].tobytes(), g)
    groups = list(seen.values())
    fee = [k.bit_count() for _, k in groups]
    D = np.array([D[g] for g in groups])
    if not len(D) or not np.all(D.max(0)):
        return None
    stamps = np.packbits(
        np.vstack([D >= j for j in (1, 2, 3)]), axis=0, bitorder="little"
    )
    rows = {}
    for i, x in enumerate(np.ascontiguousarray(stamps.T)):
        rows.setdefault(int.from_bytes(x, "little"), i)
    keep = []
    for x in sorted(rows, key=lambda y: (y.bit_count(), y)):
        if not any((y & x) == y for y in keep):
            keep.append(x)
    witness = [rows[x] for x in keep]
    evidence = [[int(a[i]), int(b[i])] for i in witness]
    rows = [tuple(map(int, D[:, i])) for i in witness]

    @lru_cache(None)
    def price(req):
        if not any(req):
            return 0, []
        j = min(
            (i for i, v in enumerate(req) if v),
            key=lambda i: sum(bool(v) for v in rows[i]),
        )
        best = None
        for k, r in enumerate(rows[j]):
            if r:
                v, x = price(
                    tuple(max(0, z - row[k]) for z, row in zip(req, rows, strict=True))
                )
                item = (v + fee[k], [k, *x])
                if best is None or item < best:
                    best = item
        return best

    v, choice = price(tuple(3 for _ in rows))
    chosen = [groups[i] for i in choice]
    columns = [
        (i, 1 << j) for i, (_, k) in enumerate(chosen) for j in range(d) if k >> j & 1
    ]
    # Replay every deletion, on full empirical distributions.
    for (i, u), (j, w) in combinations(columns, 2):
        test = chosen.copy()
        for r, q in ((i, u), (j, w)):
            x, y = test[r]
            test[r] = x, y ^ q
        X = np.ascontiguousarray(np.array([laws[z] for z in test], np.int32).T)
        assert len(np.unique(X.view(np.dtype((np.void, X.shape[1] * 4))))) == len(X)
    return {
        "n": n,
        "mark": mark,
        "limit": size,
        "price": v,
        "policy": chosen,
        "obligations": evidence,
        "nodes": price.cache_info().currsize,
        "groups": len(groups),
    }


def returned():
    results = []
    for n in (4, 5, 6, 7):
        for mark in (0, 1, "blind"):
            laws = panels(n, mark)
            for s in (2, 3):
                r = targets(n, mark, s, laws)
                results.append(
                    r if r else {"n": n, "mark": mark, "limit": s, "price": None}
                )
    return results


def midstream(early, late):
    """First write seen at precision two. Retain its record through the second."""
    from math import gcd

    H, F = defaultdict(set), defaultdict(set)

    def low(y):
        return tuple(v % 2 for v in y)

    def erase(x, i):
        return tuple(v if j != i else 0 for j, v in enumerate(x))

    for x in code.legal(4):
        for i, j in product(range(4), repeat=2):
            A = erase(x, i)
            Y = erase(A, j)
            u = low(A)
            p = (i,) if early else ()
            H[u, p].add(low(x))
            # Three digits identify the first observation modulo two and
            # commute with translating both observations.
            a, b, c, d = u
            w = (a, b, c if c == d else 2 + d)
            F[Y, w + p + ((j,) if late else ())].add(x)

    def prefix(key):
        _, (a, b, t, *p) = key
        v = (t, t) if t < 2 else (3 - t, t - 2)
        return (a, b, *v), tuple(p[: int(early)])

    # Compare child demands under shared quarter-turn action.
    demands = defaultdict(Counter)
    loads = defaultdict(Counter)
    for pos, Z in F.items():
        obs = prefix(pos)
        assert prefix(code.rot(pos, 4)) == code.rot(obs, 2)
        assert H[obs] >= set(map(low, Z))
        loads[obs] |= Counter(map(low, Z))
        for a in set(map(low, Z)):
            r = max(code.period(pos, 4), code.period((a, ()), 2))
            counts = Counter(
                max(1, code.period((x, ()), 4) // r) for x in Z if low(x) == a
            )
            for d, z in counts.items():
                assert z % d == 0
                req = demands[obs, a]
                req[r, d] = max(req[r, d], z // d)
    ordinary = [sorted(s.values(), reverse=True) for s in loads.values()]
    kids = [
        max(t[i] for t in ordinary if len(t) > i)
        for i in range(max(map(len, ordinary)))
    ]
    c0 = code.price(H, 2)
    c1 = code.price(F, 4)
    m = c0["equivariant"][0]
    best = None
    keys = [(1, 1), (1, 2), (1, 4), (2, 1), (2, 2), (4, 1)]
    for c in range(m // 4 + 1):
        for b in range((m - 4 * c) // 2 + 1):
            cycles = [1] * (m - 2 * b - 4 * c) + [2] * b + [4] * c
            tags = [(i, t) for i, r in enumerate(cycles) for t in range(r)]
            states = {tuple([0] * 6 * len(cycles))}
            for obs, Z in H.items():
                r = code.period(obs, 2)
                if obs != min(code.rot(obs, 2, t) for t in range(r)):
                    continue
                choices = set()
                for selected in permutations(tags, len(Z)):
                    labels = dict(zip(sorted(Z), selected, strict=True))
                    R = [0] * 6 * len(cycles)
                    for a, (i, t) in labels.items():
                        if labels[code.rot((a, ()), 2, r)[0]] != (
                            i,
                            (t + r) % cycles[i],
                        ):
                            break
                        for z, u in demands[obs, a].items():
                            j = 6 * i + keys.index(z)
                            R[j] = max(R[j], u)
                    else:
                        choices.add(tuple(R))
                states = {
                    tuple(max(x, y) for x, y in zip(u, v, strict=True))
                    for u, v in product(states, choices)
                }
                if not states:
                    break
            for need in states:
                plan = []
                for i, l in enumerate(cycles):
                    g = need[6 * i : 6 * i + 6]
                    offers = []
                    for f in product(
                        *(range(1 + max(g) if t * l <= 4 else 1) for t in (1, 2, 4))
                    ):
                        if all(
                            sum(
                                q * gcd(t, r // l)
                                for q, t in zip(f, (1, 2, 4), strict=True)
                                if t // gcd(t, r // l) == d
                            )
                            >= n
                            for (r, d), n in zip(keys, g, strict=True)
                            if n
                        ):
                            offers.append(
                                [
                                    sum(
                                        x * t * l
                                        for x, t in zip(f, (1, 2, 4), strict=True)
                                    ),
                                    l,
                                    f,
                                ]
                            )
                    plan.append(min(offers))
                answer = [sum(a[0] for a in plan), plan]
                if best is None or answer < best:
                    best = answer
    return {
        "named": [early, late],
        "ordinary": [len(kids), c1["ordinary"], sum(kids), kids],
        "transport": [m, c1["equivariant"][0], *best],
        "events": [len(H), len(F)],
    }


def anonymous():
    from math import isqrt

    def prime(p):
        return all(p % i for i in range(2, isqrt(p) + 1))

    lists = {}
    for b in (10, 11):
        Q = 2 ** (b - 4)
        lists[b] = [
            p
            for p in range(9 * Q // 2 + 10, 1 << b)
            if prime(p)
            and (abs(p - 5 * Q) <= 5 or abs(p - 6 * Q) <= 3 or abs(p - 8 * Q) == 1)
        ]
    seq = [
        (1, 2, 4, 8, 16, 17, 33, 66, 132, 264, 281),
        (1, 2, 4, 5, 9, 18, 36, 72, 144, 288, 283),
        (1, 2, 4, 8, 16, 32, 33, 65, 130, 260, 293),
        (1, 2, 4, 5, 9, 18, 36, 72, 144, 288, 576, 571),
        (1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 576, 577),
        (1, 2, 3, 5, 10, 20, 40, 80, 160, 320, 640, 641),
        (1, 2, 3, 5, 10, 20, 40, 80, 160, 320, 640, 643),
        (1, 2, 3, 6, 12, 24, 48, 96, 192, 384, 768, 769),
    ]
    from ..fiftynine.spiralreturns import gap

    paths = []
    for row in seq + [r[0] for r in gap()["witness"]]:
        assert prime(row[-1]) and all(x % row[-1] for x in row[:-1])
        edges = [
            next(
                (j, k, s)
                for j, k in product(range(i), repeat=2)
                for s in (1, -1)
                if row[j] + s * row[k] == v
            )
            for i, v in enumerate(row[1:], 1)
        ]
        paths.append([row, edges])
    limits = []
    for t in (2, 3):
        seeds = [
            sum(a << (2 * i) for i, a in enumerate(z))
            for z in product(range(3), repeat=t)
        ]
        H = [
            sum(1 << j for j, z in enumerate(seeds) if (z & m).bit_count() % 2 == k)
            for m in range(1, 4**t)
            for k in (0, 1)
        ]
        best = max(z.bit_count() for z in H)
        pair = max((z & w).bit_count() for z, w in combinations(H, 2))
        losses = 0
        if t == 3:
            flats = {z & w for z, w in combinations(H, 2)}
            losses = min(
                (z & f).bit_count()
                for z in H
                if z.bit_count() == best
                for f in flats
                if z & f
            )
        limits.append([t, best, pair, losses])
    return {"lists": lists, "paths": paths, "planes": limits}


def run():
    from ..fiftynine.spiralreturns import price

    return {
        "permutations": returned(),
        "other_walks": [
            [n, mark, length, walks(n, mark, length)]
            for n, length in ((5, 2), (5, 3), (5, 4), (6, 2), (6, 3))
            for mark in (0, 1, "blind")
        ],
        "global": global_travel(),
        "shortest": shortest_cuts(),
        "midstream": [midstream(a, b) for a, b in product((False, True), repeat=2)],
        "anonymous": anonymous(),
        "mixed": price(60, "xyabS", 3),
    }


def walks(n, mark, length=2):
    # Every test uses one physical layout, possibly repeatedly. The final
    # pair of names never separates without a crossing at cut n-3.
    origin = panels(n, mark)
    orders = list(permutations(range(1, n)))
    index = {v: i for i, v in enumerate(orders)}
    results = []
    for moves in product(range(n - 2), repeat=length):
        if n - 4 not in moves or any(x == y for x, y in pairwise(moves)):
            continue
        mapping = list(range(n - 1))
        bank = {(0, k): v for (u, k), v in origin.items() if not u}
        for j, t in enumerate(moves, 1):
            mapping[t], mapping[t + 1] = mapping[t + 1], mapping[t]
            align = [index[tuple(w[i] for i in mapping)] for w in orders]
            if mark == "blind":
                align += [i + len(orders) for i in align]
            for k in range(1 << (n - 2)):
                bank[j, k] = origin[0, k][align]
        result = [targets(n, mark, q, bank) for q in (2, 3)]
        results.append([moves, result])
    return results


def global_travel():
    evidence = []
    for mark in (0, 1, "blind"):
        group = []
        for n in (4, 5, 6):
            Z = panels(n, mark)
            if n == 4:
                rows = list(permutations(range(3)))
                ix = {x: i for i, x in enumerate(rows)}
                tags = {
                    tuple(Z[0, 3][ix[tuple(r[i] for i in q)] + sign] for q in rows)
                    for r in rows
                    for sign in ([0, 6] if mark == "blind" else [0])
                }
                group.append([n, len(tags), len(Z[0, 0])])
            if n == 5:
                a, b = np.triu_indices(len(Z[0, 0]), 1)
                D = {0: np.zeros(len(a), int)}
                for i in range(1, 8):
                    D[i] = (Z[0, i][a] != Z[0, i][b]) * (
                        1
                        + np.minimum.reduce(
                            [D[i ^ 1 << j] for j in range(3) if i >> j & 1]
                        )
                    )
                assert (D[7] <= D[5] + D[2]).all()
                group.append(
                    [n, len(a), sorted(Counter(map(int, D[5] + D[2] - D[7])).items())]
                )
            if n == 6:
                m = len(set(Z[0, 4]))
                assert m == 10 * (1 + (mark == "blind"))
                # An unrestricted traveller acquires the cut complements
                # of the six K_2,3 edges. Record a literal adjacent walk.
                slots = list(range(5))
                route = []
                for a, b in product(range(2), range(2, 5)):
                    word = []
                    for t, z in enumerate((a, b)):
                        i = slots.index(z)
                        while i < 4 - t:
                            slots[i], slots[i + 1] = slots[i + 1], slots[i]
                            word.append(i)
                            i += 1
                    route.append([word, slots.copy()])
                    assert set(slots[3:]) == {a, b}
                group.append([n, m, route])
        evidence.append(group)
    return evidence


def shortest_cuts():
    # Keep the six prescribed singleton cuts, allowing free installation
    # order, and optimize actual adjacent travel.
    home = (0, 1, 2, 3, 4)
    seen = set()
    Q = []
    best = None
    for A in combinations(home, 2):
        pairs = {
            frozenset((i, j)): 1 << t
            for t, (i, j) in enumerate(product(A, sorted(set(home) - set(A))))
        }
        Q = [(home, pairs.get(frozenset(home[3:]), 0), ())]
        seen = {(home, Q[0][1])}
        for v, h, w in Q:
            if h == 63:
                best = min(best, (len(w), A, w)) if best else (len(w), A, w)
                break
            for i in range(4):
                z = (*v[:i], v[i + 1], v[i], *v[i + 2 :])
                p = h | pairs.get(frozenset(z[3:]), 0)
                if (z, p) in seen:
                    continue
                seen.add((z, p))
                Q.append((z, p, (*w, i)))
    return best
