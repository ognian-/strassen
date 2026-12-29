"""Point and hyperplane observations, integral transfer and independent authorities."""

import hashlib
import json
from collections import Counter
from itertools import combinations, product
from math import gcd, prod

POINTS = tuple(range(1, 8))
OLD = "theory199-fano-a2-building.json"
OLD_DIGEST = "f1f808d1e0fe643fd744932c4bf9bcf108229a4292eff134e40c216fee660546"


def incidence(a, b):
    return not ((a & b).bit_count() & 1)


def flat(e):
    return tuple(sorted((f"p{i}", f"l{j}") for i, j in e))


def building():
    e = [(i, j) for i in POINTS for j in POINTS if incidence(i, j)]
    pieces = []
    for p in combinations(POINTS, 3):
        if not p[0] ^ p[1] ^ p[2]:
            continue
        L = [j for j in POINTS if sum(incidence(i, j) for i in p) == 2]
        assert len(L) == 3
        pieces.append(flat((i, j) for i in p for j in L if incidence(i, j)))
    assert len(set(pieces)) == 28 and len(e) == 21
    assert Counter(c for p in pieces for c in p) == dict.fromkeys(flat(e), 8)
    return flat(e), sorted(pieces)


def old_panel(root):
    path = root / OLD
    raw = path.read_bytes()
    h = hashlib.sha256(raw).hexdigest()
    d = json.loads(raw)
    edges = tuple(sorted(map(tuple, d["incidence"])))
    pieces = sorted(tuple(sorted(map(tuple, p["edges"]))) for p in d["apartments"])
    assert h == OLD_DIGEST and (edges, pieces) == building()
    return h


def gen(letter):
    def act(i, dual):
        if letter == "y":
            return i ^ ((i & 1) << 1) if dual else i ^ ((i & 2) >> 1)
        return (i * (2 if letter == "x" else 4)) % 7 or 7

    return tuple(tuple(act(i, b) for i in POINTS) for b in (False, True))


def mul(x, y):
    return tuple(tuple(t[i - 1] for i in u) for t, u in zip(x, y, strict=True))


def fixed(t):
    return {i for i in POINTS if t[i - 1] == i}


def cycle(t):
    rest = set(POINTS)
    shape = []
    while rest:
        a = min(rest)
        k = 0
        while a in rest:
            rest.remove(a)
            k += 1
            a = t[a - 1]
        shape.append(k)
    return tuple(sorted(shape))


def group():
    words = {(POINTS, POINTS): ""}
    todo = list(words)
    for t in todo:
        for j in "xXy":
            h = mul(t, gen(j))
            if h not in words:
                words[h] = words[t] + j
                todo.append(h)
    assert len(words) == 168
    return words


def word(seq):
    a = (POINTS, POINTS)
    for letter in seq:
        assert letter in "xXy"
        a = mul(a, gen(letter))
    return a


def joint(x, y):
    return tuple(len(fixed(u) & fixed(v)) for u, v in zip(x, y, strict=True))


def census():
    words = group()
    e, pieces = building()
    hist = Counter()
    pairs = Counter()
    for a, b in words:
        hist[cycle(a)] += 1
        assert cycle(a) == cycle(b)
        for i, j in product(POINTS, repeat=2):
            assert incidence(i, j) == incidence(a[i - 1], b[j - 1])

        def moved(piece, x=a, y=b):
            return flat((x[int(i[1:]) - 1], y[int(j[1:]) - 1]) for i, j in piece)

        assert sorted(map(moved, pieces)) == pieces
    assert sorted(
        {
            len({(a[i - 1], b[j - 1]) for a, b in words})
            for i, j in product(POINTS, repeat=2)
        }
    ) == [21, 28]
    for g, s in words.items():
        for h, t in words.items():
            i, j = joint(g, h)
            pairs[len(s) + len(t), i, j] += 1
    distance = min(r for r, i, j in pairs if i != j)
    winners = sorted(
        (s, t, *joint(g, h))
        for g, s in words.items()
        for h, t in words.items()
        if len(s) + len(t) == distance and len(set(joint(g, h))) > 1
    )
    assert distance == 6 and len(winners) == 24
    z = "yxyXyxyX"
    assert joint(word("y"), word(z)) == (1, 3)
    assert [[len(fixed(t)) for t in word(w)] for w in ["y", z]] == [[3, 3], [3, 3]]
    return {
        "size": len(words),
        "incidences": len(e),
        "apartments": len(pieces),
        "lengths": sorted(Counter(map(len, words.values())).items()),
        "shapes": sorted(hist.items()),
        "joint": sorted((*p, c) for p, c in pairs.items()),
        "separating": winners,
        "commutator": [z, word(z), joint(word("y"), word(z))],
    }


def parameters(q, d):
    assert q >= 2 and d >= 3
    L = q ** (d - 2)
    lam = (L - 1) // (q - 1)
    k = L + lam
    n = q * k + 1
    assert k * k == L + lam * n and n - k == q * L and k * k > q * L
    return L, lam, k, n


def balanced(a, n):
    return (a + n // 2) % n - n // 2


def one(q, d):
    # For |a*c|<q the lower bound is obtained by minimizing over *all*
    # constant images in the needed residue class.
    L, lam, k, n = parameters(q, d)
    least = min(
        abs(balanced(k * a, n) * balanced(k * c, n)) - L * a * c
        for a in range(1, q)
        for c in range(1, 1 + (q - 1) // a)
    )
    assert least > 0
    assert k * q - n == -1 and k - n == -q * L
    assert k * (-lam) + lam * k == 0
    return [q, d, n, L, k, least]


def det(A):
    if not A:
        return 1
    return sum(
        (-1) ** i * a * det([row[:i] + row[i + 1 :] for row in A[1:]])
        for i, a in enumerate(A[0])
        if a
    )


def identity(r):
    return [[int(i == j) for j in range(r)] for i in range(r)]


def mm(A, B):
    return [
        [sum(a * b for a, b in zip(u, v, strict=True)) for v in zip(*B, strict=True)]
        for u in A
    ]


def scaled(A, q):
    return [[q * t for t in a] for a in A]


def minus(A, B):
    return [
        [x - y for x, y in zip(a, b, strict=True)] for a, b in zip(A, B, strict=True)
    ]


def diag(v):
    return [[a if i == j else 0 for j in range(len(v))] for i, a in enumerate(v)]


def lift(units, n):
    # Product-one diagonal modulo n. Split into pairs with the last slot.
    r = len(units)
    assert prod(units) % n == 1
    A = identity(r)
    Z = identity(r)
    for i, x in enumerate(units[:-1]):
        u = balanced(x, n)
        v = pow(u, -1, n * n)
        D = identity(r)
        D[i][i], D[-1][-1] = u, v
        D[i][-1], D[-1][i] = n, (u * v - 1) // n
        assert D[-1][i] % n == 0
        E = identity(r)
        E[i][i], E[-1][-1] = v, u
        E[i][-1], E[-1][i] = -n, -D[-1][i]
        A = mm(A, D)
        Z = mm(E, Z)
    assert mm(A, Z) == identity(r) and mm(Z, A) == identity(r)
    assert all(v % n == 0 for row in minus(A, diag(units)) for v in row)
    return A, Z


def make(q, d, r, entries, t):
    # Realize augmentation matrices A,A' and constant matrices M,M' at scale L*t.
    L, _, k, n = parameters(q, d)
    assert len(entries) == r and all((L * t) % e == 0 for e in entries)
    A, Z = lift([(-q * e) % n for e in entries], n)
    D = scaled(Z, t)
    M = diag(entries)
    R = diag([L * t // e for e in entries])

    def coeff(B, W):
        F = minus(W, scaled(B, k))
        assert all(v % n == 0 for row in F for v in row)
        return [[v // n for v in row] for row in F]

    B, E = coeff(A, M), coeff(D, R)
    assert scaled(mm(A, D), L) == mm(M, R) == scaled(identity(r), L * t)
    assert scaled(mm(D, A), L) == mm(R, M)
    return A, B, D, E


def entries(q, d, r):
    L, _, k, n = parameters(q, d)
    u = balanced(pow(k, r, n), n)
    h = r % d
    assert abs(u) == (1 if h == 0 else k if h == 1 else q ** (d - h))
    ret = []
    if h == 1:
        t = next(j for j in range(1, k + 1) if pow(j, r, k) == 0)
        v = []
        rest = k
        for _ in range(r):
            v.append(gcd(t, rest))
            rest //= v[-1]
        assert k == prod(v) and t**r % k == 0 and gcd(t, L) == 1
        v[0] *= u // k
        ret.append((v, t))
        v2 = [q * L] if r == 1 else [L, q] + [1] * (r - 2)
        v2[0] *= -u // k
        ret.append((v2, q if r == 1 else 1))
    else:
        ret.append(([u] + [1] * (r - 1), 1))
    return ret


def price(q, d, r):
    L, _, k, n = parameters(q, d)
    rows = []
    for v, t in entries(q, d, r):
        make(q, d, r, v, t)
        rows.append([abs(prod(v)), L * t, v])
    assert min(u[1] for u in rows) == L * (q if r == 1 else 1)
    assert min(u[0] for u in rows) == abs(balanced(pow(k, r, n), n))
    return rows


def explicit():
    C = [[int(incidence(x, y)) for x in POINTS] for y in POINTS]
    assert mm(C, C) == [[int(i == j) * 2 + 1 for j in POINTS] for i in POINTS]
    assert abs(det(C)) == 24
    R = minus(C, [[1] * 7 for _ in POINTS])
    assert abs(det(R)) == 32
    W = [[3, -1, 7, -3], [-7, 3, -16, 7], [-16, 7, -7, 3], [7, -3, 3, -1]]

    def blocks(r):
        return [
            [
                a * C[i][j] + b
                for a, b in zip(row[::2], row[1::2], strict=True)
                for j in range(7)
            ]
            for row in r
            for i in range(7)
        ]

    T = blocks(W[:2])
    S = blocks(W[2:])
    assert mm(T, S) == mm(S, T) == scaled(identity(14), 2)
    return {"incidence": C, "det": det(C), "complement": det(R), "two": W}


def run():
    return {
        "group": census(),
        "grades": grades(),
        "integral": explicit(),
        "planes": [one(q, d) for q in [2, 3, 4, 5, 7, 8, 9, 11] for d in range(3, 7)],
        "prices": [
            [q, d, r, price(q, d, r)]
            for q in [2, 3, 4, 5, 7, 8, 9]
            for d in range(3, 7)
            for r in range(1, 2 * d + 2)
        ],
    }


def grades():
    # Use the original Cayley--Dickson product, not a prescribed character table.
    from ...lvi_pilot.pentagon import table

    t = table()
    C = explicit()["incidence"]
    tests = []
    for a in POINTS:
        plane = [u for u in POINTS if incidence(a, u)]
        for b, c in product(plane, repeat=2):
            if b == c:
                continue
            plus = [t[v, b] * t[v ^ b, c] for v in POINTS]
            minus_row = [t[b, c] * t[v, b ^ c] for v in POINTS]
            row = [u * w for u, w in zip(plus, minus_row, strict=True)]
            assert row == [2 * i - 1 for i in C[a - 1]]
            tests.append((a, b, c, row))
    assert len(tests) == 42
    sign = minus(scaled(C, 2), [[1] * 7 for _ in POINTS])
    loss = minus(C, [[1] * 7 for _ in POINTS])
    assert mm(sign, loss) == mm(loss, sign) == scaled(identity(7), 4)
    B = [[1] * 8] + [[1, *row] for row in sign]
    assert mm(B, B) == scaled(identity(8), 8)
    return {"bases": len(tests), "sign": sign, "det": det(sign), "card": len(tests) * 7}
