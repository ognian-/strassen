"""Finite weighted obstructions, integral strip codes and two infinite tails."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ..fiftyfour._cornercert import members, place, verify
from ..fiftyfour._ringgraph import bits, physical
from ..fiftyfour.common import past
from ..fiftyfour.cornerturn import boxes

# Height zero phases in increasing d. Extend by adding the height.
STRIP = {
    3: [6, 12, 11, 10, 17, 18, 24, 22, 3, 14, 7, 19, 0],
    4: [26, 1, 0, 38, 37, 36, 8, 17, 15, 13, 22, 4, 32, 27, 9, 18, 0],
}
# On a full turn negative entries are distinct constant names.


def phase(r, d):
    if d == 2 - r:
        return -1
    if d == r - 1:
        return -2
    if d <= 0:
        return -r * d + (r if d > 2 - r else 0)
    return (r + 1) * (r - d - int(d < r - 1))


def label(r, d, h, full):
    if not full:
        return (STRIP[r][d + r + 1] + h) % ({3: 25, 4: 39}[r])
    m = r * r + (r + 1) ** 2
    p = phase(r, d)
    if d in (2 - r, r - 1):
        return m - p - 1
    return (p + h) % m


def pos(d, h=0):
    return h - max(d, 0), h + min(d, 0)


def chart(x, y):
    return max(x, y), y - x


def differences(r, bound):
    """Conflict (i,j,v) iff diagonals i,j can meet at heights h,h+v."""
    out = set()
    steps = [p for p in product(range(-r, r + 1), repeat=2) if max(map(abs, p)) == r]
    for d in range(-bound - 2 * r, bound + 2 * r + 1):
        x, y = pos(d)
        later = []
        for a, b in steps:
            u, i = chart(x + a, y + b)
            if (u, i) > (0, d) and abs(i) <= bound:
                later.append((i, u))
        for (i, p), (j, q) in combinations(sorted(later), 2):
            assert abs(q - p) <= r and j - i <= 4 * r
            out.add((i, j, q - p))
    return sorted(out)


def upper(r, edges, full):
    m = (r * r + (r + 1) ** 2 + 2) if full else {3: 25, 4: 39}[r]
    count = 0
    for i, j, t in edges:
        if not full and not -r - 1 <= i <= j < 3 * r:
            continue
        assert label(r, i, 0, full) != label(r, j, t, full)
        count += 1
    return [m, count, [phase(r, d) for d in range(-r, r)] if full else STRIP[r]]


def weights(r, t):
    # Taper the ends of the height interval. The interior law has weight
    # one per inner diagonal and then r+1,...,r+1,r,...,1 on the top.
    for h in range(t + r):
        for d in range(-r - 1, 3 * r):
            w = (1 if d < r else min(r + 1, 3 * r - d)) * int(h < t)
            if h < r:
                w -= int(h == 0 or d > h) if d < r else min(r - h, 3 * r - d)
            if h >= t:
                j = h - t
                w += (
                    int(j == 0 or d > j)
                    if d < r
                    else min(r - j - int(d > 2 * r), 3 * r - d)
                )
            assert w >= 0
            if w:
                yield d, h, w


def independent(G, W):
    @cache
    def best(U):
        if not U:
            return 0, 0
        i = U.bit_length() - 1
        tail = U ^ (1 << i)
        x, m = best(tail & ~G[i])
        return max(best(tail), (x + W[i], m | 1 << i))

    z, m = best((1 << len(G)) - 1)
    assert sum(W[i] for i in bits(m)) == z and all(m & G[i] == 0 for i in bits(m))
    return [z, list(bits(m)), best.cache_info().currsize]


def finite(r, edges):
    t = r * (r - 1) // 2 + 1
    V = list(weights(r, t))
    W = [w for d, h, w in V]
    E = set(edges)
    direct = [
        sum(
            1 << j
            for j, (b, y, _) in enumerate(V)
            if (a, b, y - x) in E or (b, a, x - y) in E
        )
        for a, x, _ in V
    ]
    Q = upper(r, edges, False)[0]
    assert sum(W) == (Q - 1) * t + 1
    proof = []
    for shift, seam in (
        (5 * r, False),
        (5 * r, True),
        (r + 1, False),
        (r + 1, True),
        (r, False),
    ):
        P = [place(*pos(d, h), shift, seam) for d, h, w in V]
        names = [label(r, d, h, False) for d, h, _ in V]
        lists, G = physical(P, r)
        if shift == 5 * r:
            assert G == direct
        h = independent(G, W)
        collision = next(
            ([i, j] for i, M in enumerate(G) for j in bits(M) if names[i] == names[j]),
            None,
        )
        if shift >= r + 1:
            assert h[0] == t and collision is None
            assert len({i for a in lists.values() for i in bits(a)}) == len(V)
        proof.append(
            [
                shift,
                int(seam),
                max(max(map(abs, p)) for p in P),
                sum(g.bit_count() for g in G) // 2,
                *h,
                collision,
            ]
        )
    return {"terms": V, "weight": sum(W), "checks": proof}


def density(r, edges):
    """Independent-set potentials for the interior weights, using all windows."""
    lo, hi = -r - 1, 3 * r
    D = hi - lo
    E = set(edges)
    Z = [(d, h) for h in range(r + 1) for d in range(lo, hi)]
    compatible = [
        sum(
            1 << i
            for i, (b, y) in enumerate(Z[:j])
            if (a, b, y - x) not in E and (b, a, x - y) not in E
        )
        for j, (a, x) in enumerate(Z)
    ]
    S = set()
    T = []

    def visit(U, m):
        u = m & ((1 << (D * r)) - 1)
        v = m >> D
        z = sum(
            1 if Z[j][0] < r else min(r + 1, 3 * r - Z[j][0])
            for j in bits(m & ((1 << D) - 1))
        )
        S.update((u, v))
        T.append((u, v, z))
        while U:
            i = U.bit_length() - 1
            U ^= 1 << i
            visit(compatible[i] & U, m | 1 << i)

    visit((1 << len(Z)) - 1, 0)
    P = dict.fromkeys(S, 0)
    for k in range(20):
        nxt = P.copy()
        for u, v, z in T:
            nxt[v] = max(nxt[v], P[u] + z - 1)
        if P == nxt:
            break
        P = nxt
    assert all(z + P[u] <= 1 + P[v] for u, v, z in T)
    return [len(S), len(T), k, sorted(Counter(P.values()).items())]


def partitions(n, low=1):
    if not n:
        yield []
        return
    for m in range(low, n + 1):
        for z in partitions(n - m, m):
            yield [m, *z]


def equivariant(E):
    # On a straight top clique all phases belong to long cycles.
    edges = [(20 - j, 20 - i, -t) for i, j, t in E if -20 <= i <= j <= 20]
    D = set(E)
    G = [chart(*p) for p in members(4, (True, 4, 0, 0))]
    assert len(G) == 37 and all(4 <= d <= 20 for h, d in G)
    assert all(
        (i, j, y - x) in D or (j, i, x - y) in D
        for (x, i), (y, j) in combinations(G, 2)
    )
    assert all((d, d, t) in D for _, d in G for t in range(1, 5))
    types = [
        a + b for u in range(4) for a in partitions(u) for b in partitions(40 - u, 5)
    ]
    data = [f"41 {len(edges)}"]
    data.extend(" ".join(map(str, row)) for row in edges)
    data.extend(" ".join(map(str, [len(t), *t])) for t in types)
    with TemporaryDirectory() as d:
        path = Path(d) / "strip"
        check_call(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                Path(__file__).with_name("_distant.cpp"),
                "-o",
                path,
            ]
        )
        out = check_output([path], text=True, input="\n".join(data) + "\n")
    stats = defaultdict(list)
    for t, line in zip(types, out.splitlines(), strict=True):
        visits, ok = map(int, line.split())
        assert not ok
        stats[tuple(x for x in t if x < 5)].append(visits)
    return [[s, len(L), sum(L), max(L)] for s, L in sorted(stats.items())]


def inequalities(r, s, t, i, j):
    # Every entry is affine in r. Ordered emissions have increasing diagonal.
    jumps = [(0, 0), (0, -1), (r - 1, 0), (r, 0)]
    lo = [None, 3 - r, 1, r]
    hi = [1 - r, 0, r - 2, None]
    x, y = jumps[s]
    a, b = jumps[t]
    u = i * r + j * (r + 1) + x - a
    v = i * (r + 1) - j * r + y - b
    d = v - u
    L = [] if lo[s] is None else [lo[s]]
    U = [] if hi[s] is None else [hi[s]]
    if lo[t] is not None:
        L.append(lo[t] - d)
    if hi[t] is not None:
        U.append(hi[t] - d)
    M = [2 * r - u, 2 * r + u, 2 * r - v, 2 * r + v, d - 1]
    if t < 2:
        M.extend([r - u, r + u])
    elif s >= 2:
        M.extend([r - v, r + v])
    else:
        L.append(-r - v)
        U.append(r - v)
    M.extend(z - w for z in U for w in L)
    return M


def eligible():
    rows = []
    for s, t in combinations_with_replacement(range(4), 2):
        for i, j in product(range(-2, 3), repeat=2):
            bounds = [inequalities(r, s, t, i, j) for r in (3, 4)]
            low, high = 3, None
            for u, v in zip(*bounds, strict=True):
                a = v - u
                if a < 0:
                    cap = 3 + u // (-a)
                    high = min(high, cap) if high is not None else cap
                elif a > 0:
                    low = max(low, 3 - u // a)
                elif u < 0:
                    high = 2
            if high is None or low <= high:
                rows.append([s, t, i, j, low, high])
    return rows


def run(times, inputs):
    result = []
    old = past(54, "cornerturn")
    for r in (3, 4):
        assert old["boxes"][r - 1] == boxes(r)
        positive = verify(r)
        assert positive == old["positive"][r - 2]
        E = differences(r, 7 * r)
        data = {
            "r": r,
            "clique": [23, 37][r - 3],
            "joint_control": positive["ratio"],
            "central": upper(r, E, False),
            "plane": upper(r, E, True),
            "lower": finite(r, E),
            "density": density(r, E),
        }
        if r == 4:
            data["permutations"] = equivariant(E)
            data["all_r"] = eligible()
        result.append(data)
    return result
