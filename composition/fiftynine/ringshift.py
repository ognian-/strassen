"""Physical continuations on a common past and exact interpolation menus."""

from fractions import Fraction as Q
from functools import cache, reduce
from itertools import combinations, pairwise, product
from operator import or_

from ..fiftyseven.movement import read


def itinerary(w, v, K, s):
    seq = w + v
    parts = [(-4, 4, ())]
    for i, (a, b) in enumerate(pairwise(seq), 1):
        m = 1 << i
        l, r = (-4 * m, 4 * m) if i < len(w) else ((s - K) * m, (s + K) * m)
        parts = [
            (max(l, 3 * x + 4 * m * d), min(r, 3 * y + 4 * m * d), trace + (d,))
            for x, y, trace in parts
            for d in range(-4 + (2 * b - 3 * a) % 4, 5, 4)
            if max(l, 3 * x + 4 * m * d) < min(r, 3 * y + 4 * m * d)
        ]
        if not parts:
            return None
    return parts[0]


def realize(w, v, K, s, path):
    a, b, D = path
    u = Q(a + b, 8 << len(D))
    r = w[-1] if not v else v[-1]
    bits = 2
    for d in reversed(D):
        u = (u - d) * 2 / 3
        bits += 1
        r = (2 * r - d) * pow(3, -1, 1 << bits) % (1 << bits)
    r += 1 << 56
    R = r
    N = round((2 * r - u) ** 2 / 4 ** len(D)) * 4 ** len(D)
    A = N
    B = N + 4 ** len(D)
    radii = []
    for i, h in enumerate(w + v):
        l, t = (-4, 4) if i < len(w) else (s - K, s + K)
        assert r % 4 == h and (8 * r - t) ** 2 < 16 * A < 16 * B < (8 * r - l) ** 2
        radii.append(r)
        if i < len(D):
            d = D[i]
            assert ((3 * r + d) & 1) == 0
            r = (3 * r + d) // 2
            for _ in range(2):
                assert A % 2 == B % 2 == 0
                A = A // 2 * 3
                B = B // 2 * 3
    assert B - A == 9 ** len(D)
    return [N - 1, N - 1 + 4 ** len(D), R, radii]


def physical():
    from ..fiftyeight._observations_guards import words

    old = words(4, 2)
    L = [(4, 0, False), (4, 0, True), (5, 0, False), (4, 1, False), (4, -1, False)]
    legal = words(4, 2, 4, 0, True)
    items = []
    masks = {}
    for w in sorted(old):
        seen = []
        for i, (K, s, g) in enumerate(L):
            V = 0
            for j, v in enumerate(product(range(4), repeat=2)):
                if g and (v[0] & 1 and (w[-1] | v[1]) & 1):
                    continue
                P = itinerary(w, v, K, s)
                if P:
                    z = realize(w, v, K, s, P)
                    V |= 1 << j
                    if j == 0 or len(items) < 8:
                        items.append([w, v, i, z])
            if i == 0:
                assert V == old[w]
            if i == 1:
                assert V == legal[w]
            seen.append(V)
        masks[w] = seen
    groups = []
    for m in range(1, 32):
        rows = {}
        for w, z in masks.items():
            x = tuple(v for i, v in enumerate(z) if m >> i & 1)
            rows.setdefault(x, []).append(w)
        groups.append([m, len(rows)])
    example = []
    for w, t in combinations(masks, 2):
        a, b = masks[w], masks[t]
        if a[:2] != b[:2] or a[2:] == b[2:]:
            continue
        for i, (x, y) in enumerate(zip(a, b, strict=True)):
            if x == y:
                continue
            u, v = (w, t) if x & ~y else (t, w)
            digit = masks[u][i] & ~masks[v][i]
            q = divmod((digit & -digit).bit_length() - 1, 4)
            K, s, _g = L[i]
            example = [
                u,
                v,
                i,
                q,
                masks[u],
                masks[v],
                realize(u, q, K, s, itinerary(u, q, K, s)),
            ]
            break
        break
    return {
        "multiplicity": [
            sum(a[i].bit_count() for a in masks.values()) for i in range(len(L))
        ],
        "grouped": groups,
        "first": example,
        "samples": items[:8],
        "table": [(k, v) for k, v in masks.items()],
    }


def rise(m):
    while m:
        yield (m & -m).bit_length() - 1
        m &= m - 1


def mask(F):
    return reduce(or_, F, 0)


@cache
def clean(F):
    return tuple(sorted(x for x in set(F) if not any(x != y and x & y == y for y in F)))


@cache
def branches(F, i):
    b = 1 << i
    return tuple(x for x in F if not x & b), clean(tuple(x & ~b for x in F))


@cache
def bit(F):
    if not mask(F):
        return 0, 0
    S = [(action(F, i), i) for i in rise(mask(F))]
    v = min(S)[0]
    return v, sum(1 << i for w, i in S if w == v)


@cache
def compact(F):
    """Relabel the surviving variables in order, preserving fair costs."""
    m = mask(F)
    if not m or not m & (m + 1):
        return F
    table = {j: 1 << i for i, j in enumerate(rise(m))}
    return tuple(sum(table[i] for i in rise(u)) for u in F)


@cache
def expected(F):
    if not mask(F):
        return 0
    # All variables with the same incidence column are interchangeable.
    reps = {tuple(j for j, x in enumerate(F) if x >> i & 1): i for i in rise(mask(F))}
    return min(action(F, i) for i in reps.values())


def strip(cuts):
    return [
        (1 + 4 * r * r + (a + 8 * (i < c)) * r, int(i == 2) * r**3)
        for r, c in enumerate(cuts, 5)
        for i, a in enumerate((-3, -1, 0, 1, 3))
    ]


@cache
def solve(nodes, p):
    from math import gcd

    q = 5**p
    A = [(x, y % q, 1) for x, y in nodes]
    degree = 0
    while A:
        k, v, b = min(A, key=lambda t: gcd(t[2], q))
        A.remove((k, v, b))
        g = gcd(q, b)
        if v % g:
            return -1
        z = v // g * pow(b // g, -1, q // g) % (q // g)
        if z:
            degree = len(nodes) - 1 - len(A)
        A = [(x, (y - z * h) % q, h * (x - k) % q) for x, y, h in A]
    return degree


def family(V, p):
    F = []
    for i in range(5):
        S = [j for j, (x, _) in enumerate(V) if x % 5 == i]
        for k in range(2, len(S) + 1):
            for U in combinations(S, k):
                m = sum(1 << j for j in U)
                if (
                    not any(x & m == x for x in F)
                    and solve(tuple(V[j] for j in U), p) < 0
                ):
                    F.append(m)
    return tuple(sorted(F))


def menu(items):
    items = tuple(sorted({t for t in items if t}, key=int.bit_count))

    @cache
    def cover(mask):
        if not mask:
            return 0
        S = set(rise(items[(mask & -mask).bit_length() - 1]))
        sols = []
        for i in S:
            u = sum(1 << j for j in rise(mask) if not items[j] >> i & 1)
            sols.append(cover(u) | 1 << i)
        return min(sols, key=lambda v: (v.bit_count(), v))

    return cover((1 << len(items)) - 1)


@cache
def action(F, i):
    return (
        32768 + sum(expected(compact(H)) for H in branches(F, i)) // 2 if mask(F) else 0
    )


def north():
    O = read("northgame", 57)["games"]["1"]["rows"]
    for row in O:
        assert set(row["triggers"]) == set(family(strip(row["cuts"]), 4))
    data = []
    for p in (1, 2, 3, 4):
        rows = []
        for c in product(range(5), repeat=3):
            P = strip(c)
            F = family(P, p)
            price, m = bit(F)
            rows.append([c, F, price, m])
        pairs = []
        for i in range(3):
            # The former seam and the next step are public. Whether to move is concealed.
            count = forced = 0
            worst = (0, None)
            for k, (c, F, v, m) in enumerate(rows):
                if c[i] == 4:
                    continue
                l = k + 5 ** (2 - i)
                _, G, w, n = rows[l]
                count += 1
                S = mask(F) | mask(G)
                if v and w and m & n == 0:
                    forced += 1
                    extra, z = min(
                        (action(F, u) + action(G, u) - v - w, u) for u in rise(S)
                    )
                    assert extra > 0
                    if extra > worst[0]:
                        worst = extra, [k, l, z, m, n]
            pairs.append([i, count, forced, worst])
        H = menu([m for c, F, v, m in rows])
        groups = [i for i, (c, F, v, m) in enumerate(rows) if mask(F) & 64]
        data.append(
            {
                "rows": rows,
                "roots": H,
                "classes": len({r[1] for r in rows}),
                "seam": pairs,
                "live": groups,
                "mean": sum(r[2] for r in rows),
                "blind": min(
                    (sum(action(F, i) for c, F, v, m in rows), i) for i in range(15)
                ),
            }
        )
    return data


def receiver(N):
    upper = read("jointread")["tests"][:2]
    allacts = read("jointnorth", 57)["readers"][0]
    assert allacts[:3] == [189, 190, 1024]
    # Store every selected vertex explicitly, all unselected addresses disabled.
    V = [
        (i, r["slot"], x)
        for j, r in enumerate(upper)
        for i, x in enumerate(r["patches"], 5 * j)
    ]
    path = next(
        r
        for r in read("returnface")["path"]
        if r["k"] == 4 and not r["normalized"] and not r["extra"]
    )
    old = path["raw"]["values"]
    goods = [(i, c, F) for i, (c, F, _, _) in enumerate(N[-1]["rows"]) if 263 in F]
    cases = {}
    for i, c, F in goods:
        # Keep a paid first sensor on the added shell, if needed.
        for extra in [0, *[1 << i for i in range(10, 15)]]:
            if any(not x & ~extra for x in F):
                continue
            bits = [0, 1, 2, 8]
            table = []
            for j in range(16):
                q = extra + sum(1 << bits[h] for h in rise(j))
                value = any(q & x == x for x in F)
                assert value == (
                    solve(tuple(v for k, v in enumerate(strip(c)) if q >> k & 1), 4) < 0
                )
                table.append(int(value))
            key = tuple(table)
            if key in cases:
                continue
            ans = 0
            for t in range(2):
                count = 0
                m = 7 if t == 0 else 8
                for j in range(16):
                    count += int(
                        len({x for k, x in enumerate(table) if k & m == j & m}) > 1
                    )
                ans = max(ans, count)

            def price(m, tab=table):
                # Exact fair list expectation, integer numerator over 16.
                return (16 if len(set(tab)) > 1 else 0) + sum(
                    int(len({x for k, x in enumerate(tab) if k & m == j & m}) > 1)
                    for j in range(16)
                )

            change = [x ^ y for x, y in zip(old, table, strict=True)]
            for a in range(4):
                for b in range(16):
                    if b >> a & 1:
                        change[b] ^= change[b ^ (1 << a)]
            terms = [j for j, x in enumerate(change) if x]
            assert [
                v ^ (sum((x & j) == j for j in terms) % 2) for x, v in enumerate(old)
            ] == table
            # At the list boundary send the entire residual class after list one.
            X = sorted({(table[i], table[i + 8]) for i in range(8)})
            cases[key] = [i, c, extra, table, price(7), price(8), terms, X]
    return {"acts": [V[i] for i in (0, 1, 2, 8)], "cases": list(cases.values())}


def projected(k):
    from math import comb

    from ..fiftysix.facetreset import FACES, c, witness
    from ..fiftysix.momentfaces import V, det

    n = 5 - k
    I = [i for i in range(6) if i != k]
    R = [[v[i] for i in I] for v in V]
    J = dict(FACES)[k]
    h = [(-1) ** i * det([R[j][:i] + R[j][i + 1 :] for j in J]) for i in range(5)]
    z = [c.dot(v, h) for v in R]
    H = witness(208)
    P = [89, 13] if k == 2 else [29, 13]
    maps = []
    for p in P:
        scores = [[-(10**300)] * p]
        scores[0][0] = 0
        for i in range(1, 209):
            a = scores[-1]
            v = V[i][n]
            scores.append(
                [
                    max(a[j], a[(j - v) % p] + z[i], a[(j + v) % p] - z[i])
                    for j in range(p)
                ]
            )
        maps.append(scores)
    T = [(H[n], c.dot(h, [H[i] for i in I]), *H[4:], True)]
    old = read("observations", 58)["digits"]["projected"][k - 2]
    result = []
    for i, _, _, size in old:
        m = i - 1
        bounds = c.support(z[1:i])
        b = comb(i, [3, 9, 26, 89][n] + 1)
        v = V[i][n]
        # Rotate the old normal until two same-parity columns coincide.
        # This gives valid exact cuts at each pair of remaining counts.
        cuts = []
        for j in (m, m - 1, m - 3, m - 6, m - 10):
            g = V[j][n] - V[j - 2][n]
            r = z[j] - z[j - 2]
            cuts.append(
                (g, r, c.support([g * z[t] - r * V[t][n] for t in range(1, i)]))
            )
        U = []
        seen = pruned = 0
        for x, y, a, d, live in T:
            for j in (-1, 0, 1):
                u = x - j * v
                q = y - j * z[i]
                e = a - j * V[i][4]
                o = d - j * V[i][5]
                if abs(u) > b or abs(e) > m // 2 or abs(o) > i // 2:
                    continue
                if not c.keep(q, bounds, e, o, 0):
                    continue
                if any(
                    q > L[m][u % p] or -q > L[m][-u % p]
                    for p, L in zip(P, maps, strict=True)
                ):
                    continue
                if live:
                    seen += 1
                    keep = all(c.keep(g * q - r * u, W, e, o, 0) for g, r, W in cuts)
                    pruned += int(not keep)
                else:
                    keep = False
                U.append((u, q, e, o, keep))
        assert len(U) == size
        result.append([i, size, seen, pruned, seen - pruned])
        T = U
    return result


def signed(t):
    u = [2, 1]
    while len(u) <= t:
        u.append(u[-1] - 4 * u[-2])
    return sorted(
        {(s * ((u[i] << (t - i)) - u[t])) % (2 << t) for i in range(t) for s in (-1, 1)}
    )


@cache
def monomials(y):
    # Bit j says all factors of the squarefree monomial j were present.
    b = 1
    for j in rise(y):
        b |= b << (1 << j)
    return b


def obstruction(w, d, shift=0):
    m = len(w)
    mask = (2 << m) - 1
    keep = sum(1 << j for j in range(mask + 1) if j.bit_count() <= d)
    Y = [shift]
    for i, c in enumerate(w):
        Y += [(v + (c << i)) & mask for v in Y]
    rows = {}
    for i, y in enumerate(Y):
        u, v, t = monomials(y) & keep, i, 1 << i
        while u:
            k = u.bit_length()
            if k not in rows:
                rows[k] = u, v, t
                break
            a, b, c = rows[k]
            u ^= a
            v ^= b
            t ^= c
        if not u and v:
            return [v, hex(t)]
    return None


def switches():
    # Physical ninth tail from LVII, plus every allowed first letter.
    w = read("marktails", 57)[-1][-1][-2][-2]
    assert len(w) == 9 and not obstruction(w, 4) and obstruction(w, 3)
    assert all(v in signed(9 - i) for i, v in enumerate(w))
    d = read("observations", 58)["digits"]["ten"][0]
    assert not obstruction(d, 5)
    results = []
    orbits = set()
    for c in signed(10):
        W = [c, *w]
        tests = [obstruction(w, 4, c // 2), obstruction(W, 4)]
        assert tests[1]
        # Flipping index 8 alone would translate the measurement by an
        # odd multiple of 256. A three-bit increment need not be affine.
        # Certify both signs as independent starting cases.
        dual = W.copy()
        dual[8] = -dual[8] % 8
        assert obstruction(dual, 4)
        # Complement one input subset so flipping every output bit through a
        # reflection has only an extra translation divisible by 2^9.
        A = next(
            i for i in range(512) if (1 + sum(W[j] << j for j in rise(i))) % 512 == 0
        )
        for flips in (0, 256, 512, 768):
            for m in (flips, (A ^ 1023) ^ flips):
                R = tuple(
                    ((1 - 2 * (m >> j & 1)) * v) % (2048 >> j) for j, v in enumerate(W)
                )
                assert all(x in signed(10 - i) for i, x in enumerate(R))
                orbits.add(R)
        results.append([c, A, tests])
    return {"word": w, "obstructions": results, "excluded": len(orbits)}


def run(times=None, inputs=None):
    N = north()
    return {
        "north": N,
        "receiver": receiver(N),
        "physical": physical(),
        "projections": [projected(k) for k in (2, 3)],
        "switches": switches(),
    }
