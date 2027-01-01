"""LX. Extending an all-singular rank-three pivot in the rational Walsh target."""

from collections import Counter
from itertools import combinations, permutations, product
from math import gcd
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from sympy.polys.domains import ZZ
from sympy.polys.rings import ring

from ..fiftynine.projective import script, singular

PATTERNS = [
    [[0, 0, 1], [0, 0, 2], [1, 3, 1]],
    [[0, 0, 1], [0, 2, 2], [1, 2, 1]],
]
R, a, b, c = ring("a,b,c", ZZ)
X = [R.one, a, b, c]
Y = [R.from_dict({tuple(-j for j in next(iter(x))): 1}) for x in X]


def bit(i, j):
    return (i & j).bit_count() % 2


def character(i, j):
    return (-1) ** bit(i, j)


def directions(table):
    return [(x != y) + 2 * (x != z) for x, y, z in table]


def cols(C):
    return list(zip(*C))


def det(A):
    a0, a1, a2 = A
    return sum(
        a0[i] * (a1[(i + 1) % 3] * a2[(i + 2) % 3] - a1[(i + 2) % 3] * a2[(i + 1) % 3])
        for i in range(3)
    )


def channels(C):
    D, E = directions(C), directions(cols(C))

    def chan(T, G):
        return [(i, g, (t[0], t[g & -g])) for i, (t, g) in enumerate(zip(T, G))]

    P = [(i, 4 * g, w) for i, g, w in chan(C, D)]
    Q = [(4 * i, g, w) for i, g, w in chan(cols(C), E)]
    S = [
        [character(j, d) * character(i, e) for j, e in enumerate(E)]
        for i, d in enumerate(D)
    ]
    assert abs(det(S)) == 4
    return P, Q, S


def primitive(q):
    """Normalize scalar, sign and Laurent monomial."""
    if not q:
        return "0"
    offset = list(map(min, zip(*q)))
    g = gcd(*q.values()) * (1 if q[max(q)] > 0 else -1)
    z = R.from_dict(
        {tuple(r - s for r, s in zip(M, offset)): v // g for M, v in q.items()}
    )
    return str(z).replace("**", "^").replace(" ", "")


def extend(P, Q, inputs, reciprocal):
    unused = [y for y in range(16) if y not in {i for j, d, h in Q for i in [j, j ^ d]}]

    def G(y):
        return tuple(character(i, y) * inputs[ch[bit(y, d)]] for i, d, ch in P)

    def B(y):
        return tuple(-character(i ^ d, y) * reciprocal[ch[bit(y, d)]] for i, d, ch in P)

    for y, z in combinations(unused, 2):
        l, r = G(y), G(z)
        w, v = r[1] - r[0], l[0] - l[1]
        m = l[0] * w + r[0] * v
        assert w and v
        if not m:
            continue
        cond = l[2] * w + r[2] * v - m
        col = [v * t - w * s for t, s in zip(B(y), B(z))]
        yield (y, z), (w, v), m, cond, col


def mixed(p, q, S):
    (u, v), (x, y), d, _, L = p
    (r, t), (f, g), e, _, B = q
    A = (
        x * f * character(u, r)
        + y * f * character(v, r)
        + x * g * character(u, t)
        + y * g * character(v, t)
    )
    U = (
        y * g * character(u, r)
        - x * g * character(v, r)
        - y * f * character(u, t)
        + x * f * character(v, t)
    )
    Z = det(S) * U
    for i in range(3):
        T = [row[:] for row in S]
        for j in range(3):
            T[j][i] = B[j]
        Z -= L[i] * det(T)
    return A - d * e, Z


def stage(k, group, require_schur=True):
    C = PATTERNS[k]
    P, Q, S = channels(C)
    old = {str(x) for x in X[1 : 4 - k]}
    for i, j in combinations(range(4 - k), 2):
        if i == 2 and j == 3:
            continue
        old.update(primitive(X[i] + e * X[j]) for e in [-1, 1])
    M = list(extend(Q, P, Y, X))
    N = list(extend(P, Q, X, Y))
    entries = {(p[0], q[0]): (p, q) for p, q in product(M, N)}
    reps = {e: min(orbit(e, group) & entries.keys()) for e in entries}
    systems = {}
    for pair in sorted(set(reps.values())):
        p, q = entries[pair]
        req = old | {primitive(p[2]), primitive(q[2])}
        eq = {
            primitive(t)
            for t in (*mixed(p, q, S)[: 2 if require_schur else 1], p[3], q[3])
        } - {"0"}
        systems[pair] = (3 - k, tuple(sorted(eq)), tuple(sorted(req - {"1"})))
    return reps, systems


def solve(systems):
    with TemporaryDirectory() as td:
        name = Path(td) / "pivot.sing"
        name.write_text(
            "option(redSB);\n"
            + "".join(script(i, *desc) for i, desc in enumerate(systems))
            + "quit;\n"
        )
        rows = check_output([*singular(), str(name)], text=True).splitlines()
    out = []
    for i, row in enumerate(rows):
        n, d, _u, s = row.split(maxsplit=3)
        assert int(n) == i and "z" not in s
        assert int(d) >= 1 or s == "1"
        out.append((max(-1, int(d) - 1), s))
    assert len(out) == len(systems)
    return out


def edges(P):
    return [tuple(sorted((x, x ^ d))) for x, d, _ in P]


def symmetries(P, Q):
    # The six row slots affinely span F2^4. A permutation of three
    # pairs with endpoint flips determines at most one affine map.
    L, M = edges(P), edges(Q)
    u = [x for e in L for x in e]
    assert u[0] == 0 and M[0][0] == 0
    for A in permutations(L):
        for bits in product(range(2), repeat=3):
            dst = [x for (p, q), h in zip(A, bits) for x in ((q, p) if h else (p, q))]
            t = dst[0]
            m = {0: 0}
            for x, v in zip(u, dst):
                m.update({j ^ x: w ^ t ^ v for j, w in m.items()})
            if len(set(m.values())) < 16 or any(m[x] != v ^ t for x, v in zip(u, dst)):
                continue
            assert len(m) == 16 and all(m[x] ^ m[y] == m[x ^ y] for x in m for y in m)
            dual = [sum(bit(m[1 << i], j) << i for i in range(4)) for j in range(16)]
            q = [dual.index(j) for j in range(16)]
            for f in (j for E in M for j in E):
                if sorted(tuple(sorted([q[x] ^ f, q[y] ^ f])) for x, y in M) == sorted(
                    M
                ):
                    yield [m[i] ^ t for i in range(16)], [x ^ f for x in q]


def orbit(pair, group):
    def act(p, x):
        return tuple(sorted(p[t] for t in x))

    return {(act(p, pair[0]), act(q, pair[1])) for p, q in group}


def label(table):
    codes = {}
    return tuple(codes.setdefault(v, len(codes)) for row in table for v in row)


def canonical(table):
    perms = list(permutations(range(3)))
    return min(
        label([[table[i][j] for j in q] for i in p])
        for p, q in product(perms, repeat=2)
    )


def colors():
    """Choose one minority in each row and column of the pivot."""
    counts = Counter()
    for A, B in product(product(range(3), repeat=3), repeat=2):
        cells = list(product(range(3), repeat=2))
        S = [[(-1) ** ((j == A[i]) + (i == B[j])) for j in range(3)] for i in range(3)]
        if not det(S):
            continue
        counts["sign"] += 1
        H = {(i, j): i * 3 + j for i, j in cells}
        for (i, j), (u, v) in combinations(cells, 2):
            if (i == u and j != A[i] and v != A[u]) or (
                j == v and i != B[j] and u != B[v]
            ):
                h, l = H[i, j], H[u, v]
                H = {k: (l if color == h else color) for k, color in H.items()}
        T = [[H[i, j] for j in range(3)] for i in range(3)]
        if not all(len(set(row)) == 2 for row in T + cols(T)):
            continue
        counts[str([canonical(C) for C in PATTERNS].index(canonical(T)))] += 1
    return dict(counts)


def lifts(C):
    """Residual shears and column shifts with fixed row pairs."""
    D, E = directions(C), directions(cols(C))

    def code(L):
        return sum((h not in (0, e)) << j for j, (h, e) in enumerate(zip(L, E)))

    hit = set()
    for u, v, w in product(range(2), repeat=3):
        a, b = u * D[0] ^ v * D[1], u * D[0] ^ w * D[2]
        for r in range(4):
            hit.add(code([r ^ (bit(i, a) + 2 * bit(i, b)) for i in range(3)]))
    # In pattern I the common-color square requires equal first two lift bits.
    assert hit == ({0, 3, 4, 7} if C == PATTERNS[0] else set(range(8)))
    return sorted(hit)


def rectangles(good):
    pool = {}
    for p, q in good:
        pool.setdefault(p, set()).add(q)
    return sum(
        set(x).isdisjoint(y)
        for p, r in combinations(pool, 2)
        if set(p).isdisjoint(r)
        for x, y in combinations(pool[p] & pool[r], 2)
    )


def panel(k, schur=True):
    C = PATTERNS[k]
    P, Q, _ = channels(C)
    group = list(symmetries(P, Q))
    # The existence of a normalized solution is invariant under every such map.
    reps, G = stage(k, group, schur)
    V = sorted(set(reps.values()))
    W = dict(zip(V, solve([G[t] for t in V]), strict=True))
    good = sorted(e for e, v in reps.items() if W[v][0] >= 0)
    out = {
        "crossings": len(reps),
        "group": len(group),
        "systems": len(W),
        "nonempty": len(good),
        "by_dimension": sorted(Counter(v[0] for v in W.values()).items()),
        "rectangles": rectangles(good),
    }
    if schur:
        out["lifts"] = lifts(C)
        out["edges"] = good
        out["records"] = [
            [p, G[p][1], G[p][2], dim, basis] for p, (dim, basis) in W.items()
        ]
        assert not out["rectangles"]
    return out


def run():
    return {
        "colors": colors(),
        "patterns": [{"pivot": panel(k), "direct": panel(k, False)} for k in range(2)],
    }


if __name__ == "__main__":
    from .walkcells import save

    save(run())
