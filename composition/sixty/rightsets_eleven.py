"""Expanded anonymous return diagrams and exact oriented lift multiplicities."""

from collections import Counter
from itertools import combinations, product

from .rightsets_common import emit

SMALL = ((1, 2, 3), (1, 2, 3, 5), (1, 2, 3, 6, 7))
STANDARD = (
    (1, 2, 3, 5, 10, 15, 30, 45, 90, 180, 179),
    (1, 2, 3, 5, 10, 15, 30, 45, 90, 180, 181),
    (1, 2, 4, 8, 16, 17, 33, 66, 132, 264, 281),
    (1, 2, 4, 5, 9, 18, 36, 72, 144, 288, 283),
    (1, 2, 4, 8, 16, 32, 33, 65, 130, 260, 293),
    (1, 2, 3, 5, 10, 20, 40, 80, 160, 320, 317),
    (1, 2, 3, 6, 12, 24, 48, 96, 192, 384, 383),
    (1, 2, 4, 5, 9, 18, 36, 72, 144, 288, 576, 571),
    (1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 576, 577),
    (1, 2, 3, 5, 10, 20, 40, 80, 160, 320, 640, 641),
    (1, 2, 3, 5, 10, 20, 40, 80, 160, 320, 640, 643),
    (1, 2, 3, 6, 12, 24, 48, 96, 192, 384, 768, 769),
)
OTHER = (
    (1, 2, 4, 8, 16, 32, 64, 128, 256, 384, 383),
    (1, 2, 4, 8, 9, 18, 36, 72, 144, 288, 576, 577),
    (1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 640, 641),
    (1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 768, 769),
)


def det(M):
    A = [list(v) for v in M]
    n = len(M)
    t = s = 1
    for i in range(n - 1):
        if not A[i][i]:
            j = next(j for j in range(i + 1, n) if A[j][i])
            A[j], A[i] = A[i], A[j]
            s = -s
        a = A[i][i]
        for j in range(i + 1, n):
            u = A[j][i]
            for k in range(i + 1, n):
                z, r = divmod(a * A[j][k] - u * A[i][k], t)
                assert not r
                A[j][k] = z
        t = a
    return s * A[-1][-1]


def expand(path):
    # Physical points 0,...,m. Negative indices are distinct zero leaves.
    steps = []
    zero = 0
    index = {1: 0}
    for v in path[1:]:
        a, b, d = next(
            (x, y, s) for x, y, s in product(index, index, (1, -1)) if x + s * y == v
        )
        i, j = index[a], index[b]
        if i == j:
            zero += 1
            steps.append((i, -zero, 1))
            j = len(steps)
        steps.append((i, j, d))
        index[v] = len(steps)
    m = len(steps)
    V = [1]
    G = [[0] * m]
    B = []
    triples = []
    for k, (i, j, d) in enumerate(steps, 1):
        v = V[i] + (d * V[j] if j >= 0 else 0)
        V.append(v)
        r = G[i].copy()
        if j >= 0:
            for a, t in enumerate(G[j]):
                r[a] += d * t
        r[k - 1] += 1
        G.append(r)
        u, w, z = (i, j, k) if d == 1 else (k, j, i)
        assert len({u, w, z}) == 3
        triples.append((u, w, z))
        # Residual is signed according to the choice of which variable
        # is produced. Always +1 on the newest point.
        row = [0] * (m + 1)
        row[k] = 1
        row[i] = -1
        if j >= 0:
            row[j] = -d
        B.append(row[:-1])
    p = path[-1]
    assert V[-1] == p and all(v % p for v in V[:-1])
    assert 3 * m - (m + 1 + zero + m) + 1 == len(path) - 1
    assert abs(det(B)) == p
    minors = [abs(det([v[1:] for j, v in enumerate(B) if i != j])) for i in range(m)]
    assert minors == G[-1] and min(minors) > 0 and max(minors) < p
    return triples, V, G


def phi(p, h):
    return p ** (h - 1) * (p - 1) if h else 1


def census(V, G, q):
    # For holes i,j, normalize x0=1 modulo q. The free residual
    # r_i=t must avoid a finite set of points of the affine line.
    a = G[-1]
    p = V[-1]
    assert all(v % q for v in (*V[:-1], *a))
    for j, c in enumerate(a):
        assert all((c * v - r[j] * p) % q for v, r in zip(V[:-1], G[:-1], strict=True))
    points = []
    for i, j in combinations(range(len(a)), 2):
        bad = set()
        for v, r in zip(V[:-1], G[:-1], strict=True):
            X = (v * a[j] - p * r[j]) % q
            Y = (a[j] * r[i] - a[i] * r[j]) % q
            if Y:
                bad.add((-X * pow(Y, -1, q)) % q)
            else:
                assert X
        points.append(len(bad))
    return points


def first(p):
    scale = 1
    for h in range(2, 8193):
        if h > 2:
            scale *= p
        if h == 2 and p == 3:
            continue
        left, right = (
            ((p - 1) * scale - 1).bit_length(),
            ((p - 2) * scale - 1).bit_length(),
        )
        if left > right:
            return [h, left, right]


def diagram(path, controls):
    T, V, G = expand(path)
    p = path[-1]
    m = len(T)
    ref = census(V, G, p)
    for q in controls:
        assert census(V, G, q) == ref
    A = [[q, [phi(q, h) * phi(q, h - 1) for h in range(1, 5)]] for q in (p, *controls)]
    profiles = []
    for h in range(1, 5):
        n = phi(p, h)
        profiles.append(
            [h, n, n * phi(p, h - 1), n**m, 0 if h == 1 else n * 2 ** (m - 1)]
        )
    return {
        "path": path,
        "triples": T,
        "coefficients": V,
        "multiplicity": G[-1],
        "single": A,
        "pairs": ref,
        "hist": sorted(Counter(ref).items()),
        "lifts": profiles,
        "first": first(p),
    }


def sample(path):
    T, V, G = expand(path)
    p = path[-1]
    m = len(T)
    order = 1 << m
    parts = []

    def visit(P, n):
        return [
            (
                (P[z] if z >= 0 else 0)
                - (P[u] if u >= 0 else 0)
                - (P[v] if v >= 0 else 0)
            )
            % n
            for u, v, z in T
        ]

    for q in (p, 11):
        bins = Counter()
        for X in product(range(1, q), repeat=m - 1):
            values = visit((1, *X, 0), q)
            hits = sum(1 << j for j, t in enumerate(values) if t)
            if hits.bit_count() <= 2:
                bins[hits] += 1
        assert bins[0] == int(q == p)
        assert [bins[0] + bins[1 << i] for i in range(m)] == [1] * m
        raw = [
            sum(bins[s] for s in (0, 1 << i, 1 << j, 1 << i | 1 << j))
            for i, j in combinations(range(m), 2)
        ]
        assert raw == [q - f for f in census(V, G, q)]
        parts.append([q, raw])
    records = []
    if p <= 5:
        n = p * p
        U = [v for v in range(n) if v % p]

        def all_words(z):
            C = Counter()
            B = [0] * order
            for X in product(U, repeat=m - 1):
                r = tuple(visit((1, *X, z), n))
                C[r] += 1
                B[sum(1 << j for j, t in enumerate(r) if t)] += 1
            return C, B

        positive, A = all_words(p)
        negative, B = all_words(n - p)
        assert [a - b for a, b in zip(A, B, strict=True)] == [
            (-1) ** i.bit_count() for i in range(order)
        ]
        for j in range(m):

            def project(C, j=j):
                D = Counter()
                for w, v in C.items():
                    D[w[:j] + w[j + 1 :]] += v
                return D

            assert project(positive) == project(negative)
        # A redundant leaf has zero influence. Omitting its equality
        # leaves the entire old sign test in the surviving projection.
        records = [A, B, len(positive), len(negative), len(U) * (A[0] - B[0])]
    return {"gates": T, "labels": V, "rows": parts, "sign": records}


def alphabets(p, h):
    M = p ** (h - 1)
    units = [a for a in range(M) if a % p]
    columns = [{} for _ in range(M)]
    for x, s in product(units, repeat=2):
        columns[x * (s - 1) % M][x] = s
    pairs = {
        tuple(sorted((i, j)))
        for D in columns
        for i, j in combinations(D, 2)
        if D[i] != D[j]
    }
    largest = max(len(set(row.values())) for row in columns)
    early = 1 if (p, h) == (3, 2) else len(units)
    assert len(pairs) == early * (early - 1) // 2 and largest == p ** (h - 2) * (p - 2)
    return [p, h, early, largest, len(pairs)]


def masking():
    T, _, _ = expand(SMALL[0])

    def counts(p, h, z):
        n = p**h
        U = [a for a in range(n) if a % p]
        D = [0] * 8
        for a, b in product(U, repeat=2):
            X = [1, a, b, z, 0]
            m = sum(1 << j for j, (u, v, w) in enumerate(T) if (X[u] + X[v] - X[w]) % n)
            D[m] += 1
        return D

    def together(X, Y):
        Z = [0] * 8
        for i, j in product(range(8), repeat=2):
            Z[i | j] += X[i] * Y[j]
        return Z

    A, B = [counts(3, 2, t) for t in (3, 6)]
    Q, R = [counts(5, 1, t) for t in (0, 3)]

    def direct(t):
        # x=1 at both origins, terminal 5-coordinate t and the chosen
        # 9-coordinate. Check the original cyclic perimeter independently.
        U = [a for a in range(45) if a % 3 and a % 5]
        for s in (3, 6):
            z = next(j for j in range(45) if j % 9 == s and j % 5 == t)
            D = [0] * 8
            for a, b in product(U, repeat=2):
                bad = (
                    int(a != 1)
                    + 2 * ((1 + a - b) % 45 != 0)
                    + 4 * ((1 + b - z) % 45 != 0)
                )
                D[bad] += 1
            assert D == together(A if s == 3 else B, Q if t == 0 else R)
            yield D

    hidden = list(direct(0))
    open_ = list(direct(3))
    assert hidden[0] == hidden[1]
    assert [a - b for a, b in zip(*open_, strict=True)] == [
        (-1) ** v.bit_count() for v in range(8)
    ]
    return {"hidden": hidden, "release": open_, "local": [A, B, Q, R]}


def shift(g, k):
    return [*range(2 * k, 2 * k + g), *range(2 * k), 2 * k + g]


def rotate():
    out = []
    for p, d in [(5, -1), (7, 1)]:
        words = []
        for late in (False, True):
            # Two literal programs 3 then 2 and 2 then 3. Fresh zero
            # leaves appear in each copy equation as written.
            T = [(0, -1, 1), (0, 1, 2)]
            T.extend(
                [(2, -2, 3), (2, 3, 4), (2, 4, 5)]
                if late
                else [(0, 2, 3), (3, -2, 4), (3, 4, 5)]
            )
            T.append((0, 5, 6) if d == 1 else (6, 0, 5))
            moves = shift(3, 1) if late else list(range(6))
            masks = [0] * 64
            single = [[0] * p for _ in range(6)]
            first = [0] * p
            pair = [[0] * p for _ in range(p)]
            total = 0
            for Y in product(range(1, p), repeat=6):
                X = (*Y, 0, 0, 0)
                hit = 0
                A = []
                for j, u in enumerate(moves):
                    a, b, c = T[u]
                    r = (X[c] - X[a] - X[b]) % p
                    if j == 5 and d == -1:
                        r = (-r) % p
                    hit |= int(r != 0) << j
                    single[j][r] += 1
                    A.append(r)
                pair[A[0]][A[5]] += 1
                if X[0] == 1:
                    first[A[0]] += 1
                masks[hit] += 1
                total += 1
            assert total == (p - 1) ** 6
            count = (p - 2) ** (1 + late) * (p - 1) ** (3 - late)
            assert pair[1][d] == count
            words.append(
                {
                    "gates": T,
                    "mask": masks,
                    "single": single,
                    "known": first,
                    "raw": pair,
                }
            )
        L, R = words
        assert L["mask"] == R["mask"] and L["single"] == R["single"]
        delta = sum(L["raw"][i][d * i] - R["raw"][i][d * i] for i in range(1, p))
        assert delta == (p - 2) * (p - 1) ** 3
        assert L["known"][-1] == 0 < R["known"][-1] and L["raw"] != R["raw"]
        out.append(words)
    return out


def relay(D):
    out = []
    for p, g, k, d in [(383, 3, 7, -1), (577, 7, 6, 1), (769, 3, 8, 1)]:
        L, R = [x for x in D if x["path"][-1] == p]
        if p == 577:
            L, R = R, L
        m = len(L["triples"])
        assert m == len(R["triples"]) == g + 2 * k + 1
        moves = shift(g, k)
        # Equality of literal gate structures after translating the
        # input/output offsets of each moved gadget.
        for a, b, len_ in [(0, 2 * k, g), (g, 0, 2 * k)]:
            for j in range(len_):
                u = tuple(z - a if z >= 0 else -1 for z in L["triples"][a + j])
                v = tuple(z - b if z >= 0 else -1 for z in R["triples"][b + j])
                assert u == v
        assert L["triples"][-1] == R["triples"][-1]
        Q = dict(zip(combinations(range(m), 2), R["pairs"], strict=True))
        assert L["pairs"] == [Q[tuple(sorted(t))] for t in combinations(moves, 2)]
        weights = []
        for h in range(1, 5):
            n = phi(p, h)
            c = p ** (h - 1) * (p - 2)
            weights.append([h, c * n ** (m - 3), c**2 * n ** (m - 4)])
        out.append([p, d, moves, weights])
    return out


def feedback():
    """Four true gates on a 27-clock with an unresolved loop."""
    matrix = [[-1, 1, 0, 0], [0, -1, 1, 1], [0, 0, -1, 1], [0, -1, -1, 0]]
    t = [0, 0, 0, 1]
    lam = [3, 1, -1, 2]
    assert abs(det(matrix)) == 3
    assert [
        sum(a * b for a, b in zip(col, lam, strict=True))
        for col in zip(*matrix, strict=True)
    ] == [-3, 0, 0, 0]
    assert [
        abs(det([v[1:] for j, v in enumerate(matrix) if j != i])) for i in range(4)
    ] == list(map(abs, lam))
    units = [x for x in range(27) if x % 3]

    def count(s):
        R = Counter()
        for w, y, b in product(units, repeat=3):
            r = ((w - 1) % 27, (y + b - w) % 27, (b - y) % 27, (3 * s - w - y) % 27)
            assert (
                sum(a * b for a, b in zip(r, lam, strict=True)) % 27 == (6 * s - 3) % 27
            )
            R[r] += 1
        return R

    P = count(1)
    panels = []
    for s, k in [(2, 1), (4, 2)]:
        Q = count(s)
        rows = []
        for mask in range(16):

            def marginal(A, mask=mask):
                C = Counter()
                for r, b in A.items():
                    C[tuple(v for j, v in enumerate(r) if mask >> j & 1)] += b
                return C

            A, B = marginal(P), marginal(Q)
            visible = all(mask >> j & 1 or n % (3**k) == 0 for j, n in enumerate(lam))
            assert (A != B) == visible
            rows.append(
                [mask, sum((A - B).values()), sum((A & B).values()), len(A), len(B)]
            )
        assert rows[-1][2] == 0 and (rows[-2][2] > 0)
        panels.append([s, rows])
    return {
        "matrix": matrix,
        "terminal": t,
        "lambda": lam,
        "total": sum(P.values()),
        "panels": panels,
    }


def nested(n):
    """One permanent order of paid supports at every fault level."""

    def pair(i, j):
        return tuple(sorted((i, j)))

    stock = []
    if n % 2 == 0:
        q = n - 1
        for i in range(q):
            stock.append(pair(i, q))
            stock.extend(pair((i - j) % q, (i + j) % q) for j in range(1, n // 2))
    else:
        q = n - 1
        h = q // 2
        for i in range(h):
            cycle = [i]
            for j in range(1, h):
                cycle.extend(((i - j) % q, (i + j) % q))
            cycle.extend(((i - h) % q, q))
            assert sorted(cycle) == list(range(n))
            edges = [pair(cycle[k], cycle[(k + 1) % n]) for k in range(n)]
            stock.extend(edges[::2])
            stock.extend(edges[1::2])
    assert sorted(stock) == list(combinations(range(n), 2))
    stages = []
    extra = set()
    for e in range(1, n):
        c = (e * n + 1) // 2
        degree = Counter(x for edge in stock[:c] for x in edge)
        assert len(degree) == n and min(degree.values()) == e
        assert min(degree.values()) == min(
            sum(i in a for a in stock[:c]) for i in range(n)
        )
        top = [x for x in degree if degree[x] > e]
        assert len(top) == e * n % 2 and not extra.intersection(top)
        extra.update(top)
        stages.append([e, c, top])
    return [n, stock, stages]


def run():
    data = []
    for path in STANDARD + OTHER:
        controls = (
            (307, 311, 313, 383, 571) if len(path) == 11 else (563, 569, 641, 769)
        )
        data.append(diagram(path, [q for q in controls if q != path[-1]]))
    return {
        "diagrams": data,
        "feedback": feedback(),
        "stocks": [nested(n) for n in sorted({4, *[len(d["triples"]) for d in data]})],
        "masking": masking(),
        "transport": relay(data),
        "direct": rotate(),
        "small": [sample(p) for p in SMALL],
        "clocks": [alphabets(p, h) for p in (3, 5, 7) for h in (2, 3)],
    }


if __name__ == "__main__":
    emit(run)
