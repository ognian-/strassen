"""Two more paths, sign inversion and interchange."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, product


def contained(u, v, multiple=1):
    """Test multiple of the row lattice of u inside that of v."""
    (a, b, c), (_, d, e), (_, _, f) = v
    for x, y, z in u:
        i, rem = divmod(x * multiple, a)
        if rem:
            return False
        j, rem = divmod(y * multiple - i * b, d)
        if rem or (z * multiple - i * c - j * e) % f:
            return False
    return True


def lattices(R):
    identity = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    for a, d, f in product(range(R + 1), repeat=3):
        for b, c, e in product(range(2**d), range(2**f), range(2**f)):
            if a * d * f and (b | c | e) % 2 == 0:
                continue
            u = ((1 << a, b, c), (0, 1 << d, e), (0, 0, 1 << f))
            for r in range(max(a, d, f), R + 1):
                if contained(identity, u, 1 << r):
                    yield r, a + d + f, u
                    break


def graph(R):
    ls = sorted(lattices(R))
    adj = [set() for _ in ls]
    for i, (r, n, u) in enumerate(ls):
        if r == R:
            break
        for j in range(i + 1, len(ls)):
            s, m, v = ls[j]
            if s > r + 1:
                break
            if abs(m - n) not in (1, 2):
                continue
            a, b = (u, v) if n < m else (v, u)
            if contained(b, a) and contained(a, b, 2):
                adj[i].add(j)
                adj[j].add(i)
        assert len(adj[i]) == 14
    return ls, adj


def diamonds(R=2):
    ls, adj = graph(R + 1)
    n = sum(r <= R for r, _, _ in ls)
    kinds = [(r, t - r) for r, t, _ in ls]
    ends, diag, packets, missing, comm = (Counter() for _ in range(5))
    examples = {}
    balance = [Counter() for _ in ls[:n]]
    edges = triangles = 0
    for i in range(n):
        X = adj[i]
        edges += sum(j < n for j in X)
        triangles += sum(k < n for j in X if j < n for k in X & adj[j])
        for j in range(i, n):
            if (ls[i][1] - ls[j][1]) % 3:
                continue
            common = X & adj[j]
            if not common:
                continue
            plus, minus = [
                sorted(k for k in common if (ls[k][1] - ls[i][1]) % 3 == d)
                for d in (1, 2)
            ]
            assert len(plus) == len(minus) == (7 if i == j else 1)
            p, q = (sum(k < n for k in group) for group in (plus, minus))
            key = str((p, q))
            (diag if i == j else ends)[key] += 1
            if i != j:
                a, b = plus[0], minus[0]
                u, v = ls[a][2], ls[b][2]
                if ls[a][1] > ls[b][1]:
                    u, v = v, u
                assert contained(v, u) and contained(u, v, 2)
                if p * q == 0:
                    missing[a if p == 0 else b] += 1
                    packets[str((kinds[i], kinds[j], p, q))] += 1
                examples.setdefault(key, [ls[k] for k in (i, a, j, b)])
            if p != q:
                comm[str((p - q, i == j))] += 1
                balance[i][kinds[j]] += p - q
                if i != j:
                    balance[j][kinds[i]] += p - q
    flux = {}
    for i, row in enumerate(balance):
        value = {str(k): v for k, v in sorted(row.items()) if v}
        assert flux.setdefault(str(kinds[i]), value) == value
    return {
        "radius": R,
        "shells": sorted(Counter(x[0] for x in ls).items()),
        "edges": edges // 2,
        "triangles": triangles // 6,
        "different": ends,
        "backtracks": diag,
        "flux": flux,
        "entries": comm,
        "kinds": packets,
        "first": examples,
        "outside_for_distinct": len(missing),
        "repairs": sorted(Counter(missing.values()).items()),
    }


@lru_cache(None)
def alpha(x, y, size=8):
    """Three real Cayley--Dickson doublings. Return the sign."""
    m = size // 2
    if not m:
        return 1
    if x < m and y < m:
        return alpha(x, y, m)
    if x < m:
        return alpha(y - m, x, m)
    if y < m:
        return alpha(x - m, y, m) * (-1 if y else 1)
    return alpha(y - m, x - m, m) * (-1 if y > m else 1)


def cocycles():
    grades = range(8)
    basis = (1, 2, 4)
    phi = {
        (x, y, z): alpha(x, y) * alpha(x ^ y, z) * alpha(y, z) * alpha(x, y ^ z)
        for x, y, z in product(grades, repeat=3)
    }
    assert all(
        phi[x, y, z] * phi[x, y ^ z, t] * phi[y, z, t]
        == phi[x ^ y, z, t] * phi[x, y, z ^ t]
        for x, y, z, t in product(grades, repeat=4)
    )

    def slot(x, y):
        return 1 << (7 * (x - 1) + y - 1) if x * y else 0

    pivots = {}
    for x, y, z in phi:
        v = slot(x, y) ^ slot(x ^ y, z) ^ slot(x, y ^ z) ^ slot(y, z)
        while v:
            a = v.bit_length()
            if a not in pivots:
                pivots[a] = v
                break
            v ^= pivots[a]
    pairs = list(combinations(basis, 2))
    names = [(x, x) for x in basis] + pairs + [(1, 2), (1, 4), (2, 4), (3, 4)]
    tables, signatures, octs = set(), set(), set()
    legal = illegal = 0
    classes = Counter()
    for bilinear in range(64):
        coeff = [(i, j) for b, (i, j) in enumerate(names[:6]) if bilinear >> b & 1]
        for gauge in range(16):
            neg = {i for b, i in enumerate((3, 5, 6, 7)) if gauge >> b & 1}
            C = {
                (x, y): (-1)
                ** (
                    sum(1 for i, j in coeff if x & i and y & j)
                    + (x in neg)
                    + (y in neg)
                    + ((x ^ y) in neg)
                )
                for x, y in product(grades, repeat=2)
            }
            detail = tuple(C[x, x] for x in basis) + tuple(
                C[x, y] * C[y, x] for x, y in pairs
            )
            signatures.add(detail + tuple(C[p] for p in names[6:]))
            tables.add(tuple(C.values()))
            classes[sum(v < 0 for v in detail)] += 1
            V = [0] * 8
            for i, s in ((3, 1), (4, -1)):
                for j, t in ((5, 1), (6, -1), (7, -1)):
                    V[i ^ j] += s * t * C[i, j] * alpha(i, j)
            answer = (C[1, 2], *V)
            if not bilinear:
                octs.add(answer)
            elif answer in octs:
                illegal += 1
            if all(C[x, x] == 1 for x in range(1, 8)):
                legal += 1
    assert len(signatures) == len(tables) == 1 << (49 - len(pivots))
    return {
        "rank": len(pivots),
        "tables": len(tables),
        "signatures": len(signatures),
        "exchange_square_weights": sorted(classes.items()),
        "imaginary_square_ok": legal,
        "fixed_frame_replies": len(octs),
        "impostors": illegal,
        "named_flip": [
            (x, y, alpha(x, y), alpha(x, y) * (-1 if (x & 1 and y & 2) else 1))
            for x, y in ((1, 2), (2, 1), (3, 3))
        ],
    }


def interchange():
    examples = []
    for a, b in product((0, 1), repeat=2):
        index = [
            min(2 * i + j, 2 * (i ^ a) + (j ^ b))
            for i, j in product(range(2), repeat=2)
        ]
        separate = [(i * (1 - a), j * (1 - b)) for i, j in product(range(2), repeat=2)]
        examples.append((a, b, len(set(index)), len(set(separate))))
    for i, j, k in product(range(2), repeat=3):
        assert ((i * j + j * k + i * k) % 2) == ((k * j + k * i + j * i) % 2)
    return {
        "diagonal_and_separate": examples,
        "koszul": [
            (i, j, -3 * i + 2 * j, -2 * j + 3 * i) for i, j in ((1, 0), (0, 1), (2, 3))
        ],
    }


def run(times=None, inputs=None):
    return {
        "ball": [diamonds(r) for r in (1, 2)],
        "signs": cocycles(),
        "exchange": interchange(),
    }
