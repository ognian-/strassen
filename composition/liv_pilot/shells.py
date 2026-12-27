"""Exact angular restoration. All physical labels in the evidence are one-based."""

from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import chain, combinations, product
from math import isqrt
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory


def point(i):
    if i < 1:
        raise ValueError("the first label is 1")
    if i == 1:
        return (0, 0)
    r = (isqrt(i - 1) + 1) // 2
    side, j = divmod(i - 1 - (2 * r - 1) ** 2, 2 * r)
    x, y = r, 1 - r + j
    for _ in range(side):
        x, y = -y, x
    return (x, y)


def index(x, y):
    if x == y == 0:
        return 1
    r = max(abs(x), abs(y))
    for side in range(4):
        if x == r and y > -r:
            return (2 * r - 1) ** 2 + side * 2 * r + r + y
        x, y = y, -x
    raise AssertionError


def dist(p, q):
    return max(abs(p[0] - q[0]), abs(p[1] - q[1]))


def exceptions(limit):
    """Update the set of unconfusable pairs with every added centre or target."""
    rows = []
    absent = set()
    points = []
    found = []
    for j in range(1, limit + 1):
        p = point(j)
        assert index(*p) == j
        row = {}
        absent.update((i, j) for i in range(1, j))
        for i, q in enumerate(points, 1):
            d = dist(p, q)
            a = rows[i - 1].setdefault(d, [])
            b = row.setdefault(d, [])
            for k in a:
                absent.discard((k, j))
            for k in b:
                absent.discard((k, i))
            a.append(j)
            b.append(i)
        rows.append(row)
        points.append(p)
        w = (isqrt(j - 1) - 1) // 2
        expected = set()
        if w >= 0 and w + 1 <= j - (2 * w + 1) ** 2 <= 3 * w + 1:
            expected.add((index(-w, 0), index(w + 1, 0)))
        assert absent == expected
        if absent:
            found.append([j, *next(iter(absent))])
    return {"limit": limit, "missing": found}


def panel(ordered):
    P = [point(i) for i in range(1, 33)]
    return [
        [
            tuple(
                j + 1
                for j, p in enumerate(P)
                if dist(p, q) == r and (not ordered or j >= i)
            )
            for i, q in enumerate(P)
        ]
        for r in range(1, 6)
    ]


def graph(rows):
    g = {}
    for F in rows:
        for i in F:
            g.setdefault(i, set()).update(set(F) - {i})
    return g


def clique(g, goal):
    def visit(nodes, k):
        if not k:
            return []
        while len(nodes) >= k:
            x = max(nodes, key=lambda a: (len(nodes & g[a]), len(g[a]), -a))
            y = visit(nodes & g[x], k - 1)
            if y is not None:
                return [x, *y]
            nodes.remove(x)
        return None

    return visit(set(g), goal)


def colours(g, limit):
    """Break symmetry by order of first use. Try eligible colours in order."""
    seen = {}

    def visit(n):
        if len(seen) == len(g):
            return True
        best = (-1, -1, 0)
        for i in g.keys() - seen.keys():
            used = {seen[j] for j in g[i] if j in seen}
            score = (len(used), len(g[i]), -i)
            if score > best:
                best = score
                x, excluded = i, used
        for c in range(min(n + 1, limit)):
            if c not in excluded:
                seen[x] = c
                if visit(max(n, c + 1)):
                    return True
                del seen[x]
        return False

    if visit(0):
        return [seen.get(i, -1) for i in range(1, 33)]


def verify(rows, word, k):
    for F in rows:
        D = {word[i - 1]: i for i in F}
        assert len(D) == len(F) and all(0 <= c < k for c in D)
        assert all(D[word[i - 1]] == i for i in F)


def bounds(rows):
    g = graph(rows)
    proof = []
    pool = set(g)
    while pool:
        x = max(pool, key=lambda a: (len(pool & g[a]), len(g[a]), -a))
        proof.append(x)
        pool &= g[x]
    k = len(proof)
    code = colours(g, k)
    assert code is not None
    verify(rows, code, k)
    assert all(v in g[u] for u, v in combinations(proof, 2))
    directions = {(u - 1) ^ (v - 1) for u, v in combinations(g, 2) if v in g[u]}
    return {
        "edges": sum(map(len, g.values())) // 2,
        "public": max(map(len, rows)),
        "fires": sum(map(bool, rows)),
        "hidden": k,
        "clique": sorted(proof),
        "code": code,
        "unused_xor": sorted(set(range(1, 32)) - directions),
    }


def stripe(p, r, H):
    """Forward symbol with the receiver disclosing a class H of centre rows mod 2r."""
    L = 2 * r
    x, y = p
    period, a = divmod(y - r, L)
    # The cap residues are exactly H in y-r coordinates.
    if a in H:
        j = (period * len(H) + H.index(a)) % (len(H) + 1)
        return j * (L + 1) + x % (L + 1)
    return (len(H) + 1) * (L + 1) + 2 * (a - sum(i < a for i in H)) + (x // L) % 2


def check_stripes():
    total = 0
    for r in range(1, 6):
        L = 2 * r
        for size in range(1, L + 1):
            k = (size + 1) * (L + 1) + 2 * (L - size)
            for H in combinations(range(L), size):
                for i, y in enumerate(H):
                    x = (1 - 2 * (i % 2)) * (i + size)
                    y -= (i % 3) * L
                    F = {
                        (x + a, y + b)
                        for a, b in product(range(-r, r + 1), repeat=2)
                        if max(abs(a), abs(b)) == r
                    }
                    code = {stripe(p, r, H) for p in F}
                    assert len(code) == 8 * r and min(code) >= 0 and max(code) < k
                    total += 1
    return total


def census(P):
    fields = "\n".join(
        " ".join(str(sum(1 << (j - 1) for j in F)) for F in row) for row in zip(*P)
    )
    with TemporaryDirectory() as work:
        exe = Path(work) / "colour"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                Path(__file__).with_suffix(".cpp"),
                "-o",
                exe,
            ]
        )
        data = check_output([exe], input=fields + "\n", text=True)
    *ok, v, r = data.splitlines()
    assert v.startswith("V ") and r.startswith("R ")
    winners = {int(m) for m in ok}
    assert len(ok) == len(winners) and all(
        0 <= m < 2**32 and m % 2 == 0 for m in winners
    )
    return winners, {
        "prefixes": list(map(int, v.split()[1:])),
        "rejected": list(map(int, r.split()[1:])),
        "sha256": sha256("".join(f"{m}\n" for m in ok).encode()).hexdigest(),
    }


def parity(a):
    return sum(((i & a).bit_count() % 2) << i for i in range(32))


def codes(P, m, binary):
    result = []
    for rows in P:
        k = max(map(len, rows))
        if binary:
            k = 1 << (k - 1).bit_length()
        pair = []
        for b in (0, 1):
            use = [F for i, F in enumerate(rows) if m >> i & 1 == b]
            code = colours(graph(use), k)
            assert code is not None
            verify(use, code, k)
            pair.append(code)
        result.append(pair)
    return result


def affine_block(P, d):
    m = parity(d)
    for r, rows in enumerate(P[:3], 1):
        for b in (0, 1):
            group = [F for j, F in enumerate(rows) if (m >> j) & 1 == b]
            stop = clique(graph(group), 9 if r == 1 else 17)
            if stop:
                return [d, r, b, stop]
    return None


def cost_profiles(winners):
    p = list(map(parity, range(32)))
    gates = {d ^ (a & b) for a, b in combinations(p[1:], 2) for d in p}
    cheap = p[11] ^ (p[6] & p[26])
    assert winners & gates == {cheap}
    assert not (winners & set(p))
    bits = [p[1 << j] for j in range(5)]

    @cache
    def cost(S, T):
        if T in (0, S):
            return 0, 0
        # The two minima may use different trees.
        depth, reads = 6, 161
        for bit in bits:
            lo, hi = S & ~bit, S & bit
            if lo and hi:
                a, b = cost(lo, T & lo)
                c, d = cost(hi, T & hi)
                depth = min(depth, 1 + max(a, c))
                reads = min(reads, S.bit_count() + b + d)
        return depth, reads

    def fixed(m):
        return sum(bool((m ^ (m >> (1 << j))) & ~bit) for j, bit in enumerate(bits))

    table = {m: cost(2**32 - 1, m) for m in winners}
    price = Counter(table.values())
    cost.cache_clear()
    few = p[1] ^ ((p[16] & ~p[4]) & ~(p[8] ^ p[1]))
    assert {m for m, (d, t) in table.items() if d <= 3 or t <= 80} == {few}
    assert table[few] == (3, 80) and table[cheap] == (4, 128)
    small = sorted(m for m in winners if fixed(m) < 5)
    assert len(small) == 2 and all(fixed(m) == 4 for m in small)
    return {
        "size": len(winners),
        "one_product_tried": len(gates),
        "one_product": cheap,
        "few_reads": few,
        "fixed_four": small,
        "read_prices": [[d, t, count] for (d, t), count in sorted(price.items())],
    }


def run():
    two = {}
    for ordered in (True, False):
        P = panel(ordered)
        two["forward" if ordered else "free"] = [
            bounds(rows) for rows in [*P, list(chain(*P))]
        ]
    P = panel(False)
    assert [max(map(len, rows)) for rows in P] == [8, 16, 11, 11, 10]
    # The complete code for the fifth radius already fits its largest fibre.
    assert two["free"][4]["hidden"] == 10
    faults = [affine_block(P, d) for d in range(32)]
    assert [d for d, f in enumerate(faults) if f is None] == [17]
    winners, visited = census(P)
    profile = cost_profiles(winners)
    return {
        **two,
        "prefixes": exceptions(256),
        "stripes": check_stripes(),
        "binary_only": {
            "mask": parity(17),
            "code": codes(P, parity(17), True),
            "obstructions": [f for f in faults if f],
        },
        "exact": {
            **profile,
            **visited,
            "code": {
                k: codes(P, profile[k], False) for k in ("one_product", "few_reads")
            },
        },
    }
