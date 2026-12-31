"""Independent dated bills, counted intervals and paid alarms."""

import functools
import operator
from collections import defaultdict
from itertools import combinations, permutations, product

from ..fiftyfour._clauses import pack, unpack_words
from ..fiftyseven.choicesbase import normalized, past


def rules(ids, decisions):
    # Cell map from a tuple of complete 16-flag responses to a bit set of words.
    universe = (1 << 16384) - 1
    zero = [universe // ((1 << (1 << i)) + 1) for i in range(14)]
    D = {0: universe}
    for l, i in enumerate(ids):
        pieces = []
        for r in unpack_words(decisions[i][0], 4):
            q = pack(r)
            x = ((q >> 1) & 1) | ((q >> 2) & 2) | ((q >> 3) & 4) | ((q >> 7) << 3)
            z = universe
            while x:
                b = x & -x
                z &= zero[b.bit_length() - 1]
                x ^= b
            pieces.append((z, q & 85))
        for f in range(16):
            g = sum(((f >> k) & 1) << (k * 2) for k in range(4))
            t = 0
            for z, q in pieces:
                if not q & g:
                    t |= z
            D = {
                p | z: m & u
                for p, m in D.items()
                for u, z in ((t, 1 << (16 * l + f)), (~t, 0))
                if m & u
            }
    assert sum(D.values()) == universe
    return {tuple((k >> i) & 65535 for i in (0, 16, 32)): v for k, v in D.items()}


def obstruction(ids, answers, cells):
    # Omit a response if it is determined on every word by the other
    # responses in its block after replacing the arbitrary comparison.
    def p(mask):
        return {tuple(t[j] for j in range(3) if (mask >> j) & 1) for t in cells}

    def refines(x, y):
        return len(p(x | y)) == len(p(x))

    coarse = []
    for i in (1, 2, 4):
        for m, *_ in answers:
            if all(refines(i, v) or refines(7 - i, v) for v in (m, 7 - m)):
                coarse.append([i, m])
                break
    return coarse


def prices(P, X):
    R = []
    for m in range(1, 8):
        out = [tuple(x for i, x in enumerate(row) if (m >> i) & 1) for row in P]
        W = []
        for a, b in combinations(range(15), 2):
            c = [(v & ((1 << b) - (1 << a))).bit_count() for v in X]
            if len(set(zip(c, out))) == len(set(c)):
                W.append([a, b])
        R.append([m, len(set(out)), len(W), W[:1]])
    return R


def adaptive():
    t = past(55, "windoworder")
    log = []
    for j, ids, _tag, a, *_ in t["triples"][:14]:
        D = rules(ids, t["decisions"])
        p = obstruction(ids, a, D)
        log.append([j, ids, a, [[x, y.bit_count()] for x, y in sorted(D.items())], p])
        assert len(p) == (2 if j == 13 else 3)
    X = [23, 27, 816, 568, 116]
    assert all(v.bit_count() == 4 for v in X)
    P = [next(x for x, y in D.items() if y >> v & 1) for v in X]
    assert len(set(P)) == len(D) == 5
    R = prices(P, X)
    assert [r[0] for r in R if r[2]] == [1, 2, 3, 4]
    for x in D:
        assert len(obstruction(ids, a, set(D) - {x})) == 3
    old = past(58, "choiceswindows")["three"]
    return {
        "log": log,
        "words": X,
        "responses": P,
        "prices": R,
        "prior": [old["code"], prices(old["response"], old["words"])],
    }


def calendar():
    # A fork, two interior bills and three nontrivial windows.
    orders = list(permutations(range(3)))
    good = [p for p in orders if p[0] == 0]
    y = (2, 1, 0)
    full = (0, 2, 2)
    narrow = (0, 1, 1)

    def reaches(x, z, w):
        a, b, d = w
        return all(
            abs(i - j) <= d and (i == j or a <= min(i, j) <= max(i, j) <= b)
            for i, j in zip(x, z, strict=True)
        )

    def sort(x, perm):
        q = list(x)
        for i in perm:
            q[0], q[i] = sorted([q[0], q[i]])
        return tuple(q)

    for perm, z in zip(((2, 1), (1, 2)), good, strict=True):
        assert sort(y, perm) == z
        for x, t in product(orders, repeat=2):
            for a, b in combinations(range(3), 2):
                for d in range(1, b - a + 1):
                    w = (a, b, d)
                    if reaches(x, t, w):
                        assert reaches(sort(x, perm), sort(t, perm), w)
    paths = []
    for legal in (False, True):
        T = good if legal else orders
        paths.append(
            [
                [a, b]
                for a, b in product(T, repeat=2)
                if a in (good[0], y)
                and b in (good[1], y)
                and reaches(good[0], a, full)
                and reaches(a, b, narrow)
                and reaches(b, good[0], full)
            ]
        )
    assert paths[0] and not paths[1]
    return [good, y, full, narrow, paths]


def classes(H):
    for c, u, v in product(range(7), range(3), range(3)):
        live = c == 6
        e = int(live) * (1 + u + v + int(v == 2))
        yield (c, u, v), e, (e, int(live), int(live) * (1 + int(v == 2)))


def middle():
    # Keep all core counts and both sorts of leaves on each changing arm.
    V = []
    for (a, e, wa), (b, f, wb) in product(classes(None), repeat=2):
        s = e + f - 6
        if s < 0:
            continue
        C = 12 + 6 * int(s < 3) + 2 * int(s == 0)
        V.append(
            (
                a + b,
                C,
                sum(z for z, g in zip(b, wb, strict=True) if g > s),
                tuple(g > s for g in wa),
            )
        )
    V.sort(key=lambda t: sum(t[0][:3]) - sum(t[0][3:]))
    M = {x: i for i, (x, *_) in enumerate(V)}
    P = []
    for x, C, Vv, D in V:
        prev = []
        for j in range(6):
            q = list(x)
            q[j] += -1 if j < 3 else 1
            z = M.get(tuple(q))
            if z is not None:
                prev.append(z)
        P.append((x, C, Vv, D, prev))
    return P


def lower(S, k, recover=False):
    h, a, b, c = k
    suf = []
    grid = []
    for (i, u, t, *_), R, V, (dc, du, dt), z in S:
        v = (
            max(20 - h, R)
            + V
            + (i if dc else max(0, i - a))
            + (u if du else max(0, u - b))
            + (t if dt else max(0, t - c))
        )
        w = 0 if not z else min(suf[x] for x in z)
        suf.append(v + w)
        grid.append(v + min(w + 10 * v, min((grid[x] for x in z), default=10000)))
    if not recover:
        return grid[-1]
    path = []
    p = len(S) - 1
    table = grid
    while True:
        z = S[p][-1]
        if table is grid:
            v = suf[p] - (min(suf[x] for x in z) if z else 0)
            if grid[p] == suf[p] + 10 * v:
                table = suf
                path.extend([6] * 10)
        if not z:
            break
        q = min(z, key=table.__getitem__)
        path.append(next(j for j in range(6) if S[p][0][j] != S[q][0][j]))
        p = q
    return path[::-1]


def side(r):
    return sum(
        max(30 - r, 30 if i < 5 else 26 if i == 5 else 24 if i == 6 else 18)
        for i in range(14)
    )


def alarms():
    from collections import Counter

    from ..fiftyeight.choicesrepair import route
    from ..fiftyseven.choicesalarms import Verify, corners, legal

    S = Verify()
    X, Y, Z = corners[1], corners[0], corners[2]
    B, F = X & Y, Y & Z
    assert (
        min(
            S.diagnostic(S.sums(K | {t}), 1016, False).bit_count()
            for K in (B, F)
            for t in S.p.parts
            if legal(K | {t})
        )
        == 12
    )
    U = B & F

    def catalog(arms, v):
        parts = defaultdict(list)
        count = 0
        for D, L, price in S.terms:
            if D <= arms and D & v:
                assert D <= v and price == 1
                count += 1
                while L:
                    b = L & -L
                    parts[b.bit_length() - 1].append(count)
                    L -= b
        return count, {i: tuple(z) for i, z in parts.items()}

    active = [catalog(Y, r) for r in (Y - B, Y - F)]
    common, c0 = catalog(Y, U)
    assert common == 15 and Counter(map(len, c0.values())) == {8: 12, 3: 6, 1: 2}
    assert common + 6 == S.p.base - 1016
    classes0 = []
    for n, C in active:
        assert n == 6 and Counter(map(len, C.values())) == {6: 6, 1: 2, 2: 2}
        one, two = ([set(t) for t in C.values() if len(t) == q] for q in (1, 2))
        a, b = two
        r, s = one
        assert len(a & b) == 1 and len(a | b | r | s) == 5
        classes0.extend(
            [sorted(i for i, t in C.items() if len(t) == q) for q in (6, 1, 2)]
        )
    for K, T in ((X, B), (Z, F)):
        n, C = catalog(K, K - T)
        assert n == 5 and Counter(map(len, C.values())) == {5: 5, 1: 4}
        assert len({t for t in C.values() if len(t) == 1}) == 4
    old = past(57, "choicesalarms")
    script = old["scripts"][0][2]
    neutral = sorted(
        set(script[14:44]) - set(functools.reduce(operator.iadd, classes0, []))
    )
    assert len(neutral) == 10
    classes0.append(neutral)
    tab = middle()
    candidates = [
        (sum(k), lower(tab, k), k)
        for k in product(range(9), range(7), range(3), range(3))
    ]
    best = []
    prices = past(58, "choicesrepair")
    baseline = prices["planes"][0][2][0]["sums"]
    assert (
        prices["planes"][1][:2] == [1017, 10]
        and len(prices["control"]["immediate"]) == 80
        and prices["control"]["sums"] == [0]
    )
    for q, cost in enumerate(baseline):
        val, k = min(
            (side(q - i) + s + side(12), k) for i, s, k in candidates if i <= q
        )
        assert val <= cost
        detail = []
        if val < cost:
            w = lower(tab, k, True)
            assignments = [t.copy() for t in classes0]
            m = [assignments[j].pop(0) for j in w]
            moves = script[:14] + m + script[44:]
            report = route(S, moves, 1016)
            assert report["sums"][q] == val, (q, val, report["sums"][q])
            detail = [w, m, moves, report["sums"], report["gaps"]]
        best.append([q, val, k, cost - val, detail])
    h = [[j, *min((v + q * j, q) for q, v, *_ in best)] for j in range(25)]
    assert h[-1][1] == 1707
    return {
        "classes": classes0,
        "frontier": best,
        "horizon": h,
        "states": len(tab),
        "minima": [min(s for i, s, _ in candidates if i == j) for j in range(19)],
    }


def run(times=None, inputs=None):
    return normalized(
        {"adaptive": adaptive(), "bills": calendar(), "dispatch": alarms()}
    )
