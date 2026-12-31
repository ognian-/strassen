"""Directed turn schedules and physical cyclic measurements."""

from collections import Counter
from decimal import Decimal as D
from decimal import localcontext
from fractions import Fraction as Q
from itertools import combinations, pairwise, product
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ..fiftynine.addressjets import old
from ..fiftyseven import armlimits as lim
from ..fiftyseven import reflection as ref


def switches(r=18):
    # For a fixed digit prefix the response of the quotient at the
    # next coefficient changes by twice a unit mod 8. Lift two bits.
    H = (10, 9, 10, 8)

    def stage(u, k):
        x = k - sum(a * b for a, b in zip(u, H, strict=True))
        return None if x % 8 not in (0, 1, 7) else ((x + 1) // 8, *u[:3])

    def test(k):
        u = (0,) * 4
        for j in range(k):
            u = stage(u, k)
            if u is None:
                return j
        return k if any(u) else -1

    # Track representative quotient and its change on increasing k by M.
    states = [(1, (0, 0, 0, 0)), (7, (1, 0, 0, 0))]
    M = 8
    diff = (1, 0, 0, 0)
    census = []
    for t in range(r):
        N = []
        branches = Counter()
        c = M - sum(a * b for a, b in zip(diff, H, strict=True))
        assert c % 4 == 2
        for k, u in states:
            before = len(N)
            v = k - sum(a * b for a, b in zip(u, H, strict=True))
            for j in range(4):
                x = v + j * c
                if x % 8 not in (0, 1, 7):
                    continue
                N.append(
                    (k + M * j, ((x + 1) // 8, *[u[i] + j * diff[i] for i in range(3)]))
                )
            assert len(N) - before <= 2
            branches[len(N) - before] += 1
        M *= 4
        states = N
        diff = (c // 2, *[q * 4 for q in diff[:3]])
        census.append([M, len(states), branches[1], branches[2]])
    # A shorter valid length need not survive the prefix experiment.
    candidates = [*range(1, r + 2, 2), *(k for k, _ in states if k > r + 1)]
    trial = [(k, test(k)) for k in candidates]
    trials = Counter(j for k, j in trial)
    survivors = sorted(k for k, j in trial if j == -1)
    return {
        "counts": census,
        "checked": sum(trials.values()),
        "depths": sorted(trials.items()),
        "survivors": survivors,
    }


def widths():
    a = (1, 1, 1, -1, 1, 1, -1, -1, 1, -1, 1, -1, 1, -1, -1, -1)
    b = (-1, 1, 1, 1, -1, 1, -1, 1, -1, -1, 1, 1, -1, -1, -1, 1)

    def fields(x):
        I = tuple(int(u != x[i - 1]) for i, u in enumerate(x))
        c = ref.deck(I, 4)
        return [sum(I), c[1, 0, 0, 1], c[1, 1, 0, 1] + c[1, 0, 1, 1], c[1, 1, 1, 1]]

    obs = [fields(x) for x in (a, b)]
    for i in range(4):
        assert (
            a[i::4] == b[i::4]
            if not sum(a[i::4])
            else tuple(-t for t in a[i::4]) == b[i::4]
        )
    assert ref.deck(a, 4) == ref.deck(b, 4)
    out = {}
    with localcontext() as ctx:
        ctx.prec = 145
        for label, z in [("plane", D(1)), ("address", lim.tw.alternating())]:
            A, K, d = lim.tw.base(z)
            F = 2 * D("1.5").ln() if z == 1 else (7 + d) * D(2).ln()
            delta = 1 - K**-2
            shift = 1 if z == 1 else (D(60) * d * K.ln() / (16 * (7 + d))).exp()
            price = 6 * A**2 * delta**2 * (1 - delta) * shift / (16 * F)
            rows = []
            for m in (2, 4, 8, 12, 16):
                u, v = ref.stretch(a, m), ref.stretch(b, m)
                ref.match(u, v, 3 * m + 1)
                w = 6 * m + 2
                t = lim.price(z, *("".join(str(3 + j) for j in s) for s in (u, v)), w)
                rows.append(
                    [m, lim.fmt(t), lim.fmt(t * (w - 1) / (w * A)), lim.fmt(t / price)]
                )
            out[label] = [lim.fmt(price), lim.fmt(price / A), rows]
    return {"raw": [a, b], "counts": obs, "metrics": out}


def columns(word, even):
    x = [1 - 2 * (word >> i & 1) for i in range(14)]
    groups = [[] for _ in range(4)]
    u = [1] * 14
    for j in range(8):
        if not even or not j % 2:
            test = (
                sum(u) != 0,
                sum(u[::2]) != sum(u[1::2]),
                len({u[i] + u[i + 7] for i in range(7)}) > 1,
                len({(-1) ** i * (u[i] - u[i + 7]) for i in range(7)}) > 1,
            )
            for k, t in enumerate(test):
                if t:
                    groups[k].append(j)
        u = [a * x[(i + j) % 14] for i, a in enumerate(u)]
    return tuple(tuple(t) for t in groups)


def populations():
    t = old(59, "spiralfield")["stocks"]["supply"]["10752/1/7"][3]
    assert len({(r, i) for r, i, _ in t}) == 1894
    for r, i, word in t:
        y = 0
        h = 4 * r // 7
        for j in range(14):
            z = (2 * r - 1) ** 2 + i + j * h
            for _ in range((h & -h).bit_length() + 6):
                z = (3 * z + 1) // 2 if z % 2 else z // 2
            y |= (z % 2) << j
        assert y == word
    return [w for r, i, w in t]


def schedule(groups, even, spare):
    C, N, H, L = map(set, groups)
    edges = []

    def chain(vertices, cycle=False):
        edges.extend(pairwise(vertices))
        if cycle:
            edges.append((vertices[-1], vertices[0]))

    def path(A, B):
        return sorted(A - B) + sorted(A & B) + sorted(B - A)

    if even:
        assert C == {0, 2, 4, 6} and H == L == {2, 4, 6} and N <= H
        chain(path(N, H), spare)
        if spare and len(N) == 2:
            edges.append(tuple(sorted(N)))
        edges.extend([(0, 2)] * (1 + spare))
    else:
        assert H == set(range(1, 7)) and L == set(range(1, 8))
        P = C & H
        F = N & H
        assert P | F == H and 7 in N and 0 in C
        A = path(P, F)
        chain(A, spare)
        for t, V in ((0, P), (7, F)):
            v = [z for z in A if z in V]
            edges.append((t, v[0]))
            if spare:
                edges.append((t, v[-1]))
    for miss in range(len(edges) if spare else 1):
        for S in (C, N, H, L):
            if not S:
                continue
            R = {min(S)}
            for _ in S:
                for i, (a, b) in enumerate(edges):
                    if spare and i == miss:
                        continue
                    if a in S and b in S and (a in R or b in R):
                        R.update((a, b))
            assert S == R
    return edges


def schedules():
    W = populations()
    out = []
    for even in (False, True):
        by = Counter(columns(x, even) for x in W)
        tiers = []
        for sets, n in sorted(by.items()):
            costs = []
            letters = sorted(set().union(*sets))
            for s in (0, 1):
                edges = schedule(sets, even, s)
                piv = next(
                    k
                    for j in range(len(letters) + 1)
                    for k in combinations(letters, j)
                    if all(len(set(k) & set(z)) >= 1 + s for z in sets if len(z) >= 2)
                )
                a = len(piv)
                costs.append(
                    [
                        edges,
                        14 * (len(letters) + len(edges)),
                        piv,
                        14 * (len(letters) + a * (len(letters) - a) + a * (a - 1) // 2),
                    ]
                )
            tiers.append([sets, n, *costs])
        out.append([even, tiers])
    return out


def measurements(n):
    def orbit(y):
        return min(y[i:] + y[:i] for i in range(n))

    letters = [
        y for y in product((-1, 1), repeat=n) if y.count(1) % 2 == 0 and orbit(y) == y
    ]
    C = []
    for y in letters:
        w = [(1,) * n]
        for j in range(n // 4):
            w.append(tuple(v * y[(i + 2 * j) % n] for i, v in enumerate(w[-1])))
        C.append(w)
    endpoint = [sum(z > 0 for z in y[::2]) % 2 for y in letters]
    distinct = {}
    for i in range(n // 4 + 1):
        for j in range(i, n // 4 + 1):
            for t in range(n):
                y = tuple(sum(h[i][k] * h[j][(k + t) % n] for k in range(n)) for h in C)
                if len(set(y)) > 1:
                    distinct.setdefault(y, [i * 2, j * 2, t])
    return letters, endpoint, distinct


def tiny(n, swaps, loss):
    from itertools import combinations_with_replacement

    words, last, menu = measurements(n)
    rows = list(menu)
    first = []
    count = []
    for c in range(10):
        total = 0
        for seq in combinations_with_replacement(range(len(rows)), c):
            total += 1
            r = range(c)
            by = {}
            bad = False
            for i, t in enumerate(last):
                values = [rows[j][i] for j in seq]
                for a, b in [(-1, -1), *(combinations(r, 2) if swaps else [])]:
                    z = values.copy()
                    if a >= 0:
                        z[a], z[b] = z[b], z[a]
                    for j in r if loss and c else [-1]:
                        key = (t, j, tuple(z[:j] + z[j + 1 :] if j >= 0 else z))
                        if by.setdefault(key, (i, a, b))[0] != i:
                            bad = True
                            if c >= 2 and len(first) < 3 and (a, b) != by[key][1:]:
                                first.append([seq, by[key], (i, a, b), key])
                            break
                    if bad:
                        break
                if bad:
                    break
            if not bad:
                return {
                    "n": n,
                    "unknown": swaps,
                    "lost": loss,
                    "states": len(words),
                    "alphabet": list(menu.values()),
                    "rejected": count,
                    "first": first,
                    "choice": seq,
                }
        count.append(total)
    raise ValueError(n, swaps, loss, count)


def restrictions():
    # Protect a set of old equalities, then allow one protection to fail.
    legacy = old(59, "spiralseam")
    agenda = [frozenset(s) for s in legacy["remaining"]]
    permit = frozenset(legacy["upper"][:2])

    def minimum(cost, avoid):
        forced = set().union(*(s - avoid for s in agenda if len(s - avoid) == cost))
        if forced and all(len(s & forced) >= cost for s in agenda):
            return [len(forced), [sorted(forced)]]
        pool = {frozenset()}
        for s in agenda:
            out = set()
            for u in pool:
                miss = max(0, cost - len(u & s))
                out.update(
                    u | set(z)
                    for z in combinations(sorted(s - u - avoid), miss)
                    if len(u) + miss <= 4
                )
            pool = out
        m = min(map(len, pool), default=None)
        return [m, sorted(sorted(s) for s in pool if len(s) == m)]

    return [
        [c, bool(a), *minimum(c, a)] for c, a in product((1, 2), (frozenset(), permit))
    ]


def mode():
    # One disclosure can be withheld after buying the channels. Evaluate all
    # crossings between individual revision fees, including the last plateau.
    from itertools import pairwise

    src = old(58, "previeworder")

    def unit(t):
        score = lambda R: min(a + t * b for _, a, b, r in R)
        return [score(u) - score(v) - score(w) for v, w, u in src["menus"]]

    prices = {Q(q[0]): unit(Q(q[0])) for q in src["fees"]}
    for x, y in pairwise(sorted(prices)):
        for i, j in combinations(range(4), 2):
            a = prices[x][i] - prices[x][j]
            b = prices[y][i] - prices[y][j]
            if a * b < 0:
                t = x + (y - x) * a / (a - b)
                prices[t] = unit(t)
    out = []
    for h in range(1, 5):
        sets = list(combinations(range(4), h))
        loss = {}
        for t, X in prices.items():
            for S in sets:
                loss[t, S] = sum(X) - sum(X[i] for i in S) + max(X[i] for i in S)
        opt = {t: min(loss[t, S] for S in sets) for t in prices}
        row = [list(map(str, max((x, t) for t, x in opt.items())))]
        for f in (0, 1):
            (cost, t), bank = min(
                (max((loss[t, S] - f * q, t) for t, q in opt.items()), S) for S in sets
            )
            row.append([str(cost), str(t), bank])
        out.append(row)
    return out


def paths():
    # A late transposition in the ascending installed order can change a paid
    # path. Every complete path has a tested chamber in the earlier partition.
    out = []
    for g in old(59, "spiralwalk")["groups"]:
        lengths = Counter()
        affected = Counter()
        service = set()
        samples = {}
        for i, j in [(-1, -1), *combinations(range(50, 67), 2)]:
            label = lambda t, i=i, j=j: j if t == i else i if t == j else t
            (q,) = [r for r in g["paths"] if all(label(x) < label(y) for x, y in r[-2])]
            service.add(tuple(q[4:8]))
            if i < 0:
                original = q[-1]
                continue
            t = next(
                (
                    k
                    for k, (u, v) in enumerate(zip(original, q[-1], strict=True))
                    if u != v
                ),
                48,
            )
            samples.setdefault(t, [i, j])
            lengths[t] += 1
            if t < 48:
                affected[tuple(q[-1])] += 1
        assert len(service) == 1
        out.append(
            [
                g["key"],
                next(iter(service)),
                len(affected),
                sorted(lengths.items()),
                sorted(samples.items()),
            ]
        )
    return out


def binary_check(d):
    # For every nonempty proper partition test the odd-part condition.
    # B is nonzero mod two at all non-DC frequencies iff the only common
    # factor with X^d-1 can be X+1.
    def ok(m):
        u = (1 << d) - 1
        while m:
            if u.bit_length() < m.bit_length():
                u, m = m, u
            else:
                u ^= m << (u.bit_length() - m.bit_length())
        return u == 1

    return [d, sum(ok(m) for m in range(1, (1 << d) - 1))]


def cyclic():
    with TemporaryDirectory(prefix="horizons_") as tmp:
        path = Path(tmp) / "cyclic"
        check_call(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-mpopcnt",
                str(Path(__file__).with_name("horizons_cyclic.cpp")),
                "-o",
                str(path),
            ]
        )
        text = check_output([str(path), "26"], text=True)
    return [list(map(int, t.split())) for t in text.splitlines()]


def run():
    return {
        "cyclic": cyclic(),
        "niven": niven(),
        "binary": [binary_check(d) for d in (3, 5, 7, 9, 11, 13, 15)],
        "prices": [tiny(*t) for t in product((2, 4, 6), (False, True), (False, True))],
        "physical": schedules(),
        "switches": switches(22),
        "cubic": widths(),
        "locked": restrictions(),
        "mode": mode(),
        "paths": paths(),
    }


def niven():
    from ..fiftyseven import nivenwalk as walk

    bank = {(0, 0, 0, 0): (0, ())}
    front = {
        f"{client}/{loss}/{swap}": []
        for client in walk.GOALS
        for loss, swap in product((1, 2), (0, 1))
    }
    pairs = [
        (
            i,
            j,
            tuple(
                ((i & r).bit_count() & 1) - ((j & r).bit_count() & 1) for r in walk.ROWS
            ),
        )
        for i, j in combinations(range(8), 2)
    ]
    cache = {}
    for t in range(1, 25):
        new = bank.copy()
        for row, c, n in walk.step(t, 0):
            if not row:
                continue
            u = walk.ROWS.index(row)
            for x, (price, plan) in bank.items():
                y = (*x[:u], x[u] + 1, *x[u + 1 :])
                v = (price + c, (*plan, (t, n, row, c)))
                if y not in new or new[y] > v:
                    new[y] = v
        bank = new
        for x in bank:
            if x in cache:
                continue
            dims = {client: [25, 25] for client in walk.GOALS}
            for i, j, d in pairs:
                a = sum(t for t, v in zip(x, d, strict=True) if v == 1)
                b = sum(t for t, v in zip(x, d, strict=True) if v == -1)
                for client, m in walk.GOALS.items():
                    if (i ^ j) & m:
                        dims[client][0] = min(dims[client][0], a + b)
                        dims[client][1] = min(dims[client][1], a + b - 2 * min(2, a, b))
            cache[x] = dims
        for name, cases in front.items():
            client, L, S = name.split("/")
            winner = min(
                (v for x, v in bank.items() if cache[x][client][int(S)] > int(L)),
                default=None,
            )
            if winner and (not cases or winner[0] < cases[-1][1]):
                cases.append([t, *winner])
    return front
