"""Sharp prepaid signals, simultaneous eight-row deliveries and one later loss."""

from functools import cache
from itertools import combinations

from ..fiftyfour._reserve import TABLE, bits, sums
from ..fortyseven.common import past

U = tuple(range(11))
H = (5, 7)
O = tuple(i for i in U if i not in H)
bad = (5, 7, 9)
TRI = tuple(combinations(U, 3))


def allowed(t):
    return bool(set(H).intersection(t)) and tuple(sorted(t)) != bad


def det(A):
    B = [list(row) for row in A]
    s = 1
    prev = 1
    for i in range(len(B) - 1):
        if not B[i][i]:
            j = next((k for k in range(i + 1, len(B)) if B[k][i]), None)
            if j is None:
                return 0
            B[i], B[j] = B[j], B[i]
            s = -s
        v = B[i][i]
        for j in range(i + 1, len(B)):
            for k in range(i + 1, len(B)):
                B[j][k] = (B[j][k] * v - B[j][i] * B[i][k]) // prev
        prev = v
    return s * B[-1][-1]


def actual():
    banks = []
    for B in past(55, "spare")["two_stock"]["winners"]:
        labels = list(bits(B))
        assert sums(B) == 36995
        F = []
        for t in TRI:
            val = [
                det([A[labels[i]] for i in U if i not in t]) for A in TABLE["systems"]
            ]
            assert all(val) == allowed(t)
            F.append(val)
        banks.append([labels, F])
    assert len(banks) == 8
    return banks


def opportunities(first, second):
    return {tuple(sorted((i, j))) for i in first for j in second if i != j}


def cover(first, second=U):
    """Fixed bank. Omit a triple containing the lost pair."""
    V = [x for x in O if x in first] + [x for x in O if x in second and x not in first]
    G = [x for x in H if x in first] + [x for x in H if x in second and x not in first]
    r = sum(x in first for x in O)
    h = sum(x in first for x in H)
    n = len(V)
    assert r + h and len(G) >= 1
    rows = []

    def add(a, b, c):
        rows.append(tuple(sorted((a, b, c))))

    def match(tail, label):
        W = list(tail)
        if len(W) % 2:
            W.append(next(x for x in V if x not in W) if len(W) == 1 else W[0])
        for a, b in zip(W[::2], W[1::2], strict=True):
            add(a, b, label)

    m = r * (2 * n - r - 1) // 2
    if r >= 2 or (r == 1 and h == 0):
        for i, j in combinations(range(n), 2):
            if i < r:
                add(V[i], V[j], G[(i + j) % len(G)])
        if h and len(G) == 2:
            add(*G, next(x for x in V if x != 9))
        opt = m + int(bool(h) and len(G) == 2)
    elif r == 1:
        if len(G) == 1:
            for j in V[1:]:
                add(V[0], j, G[0])
            opt = m
        else:
            c = next(x for x in V[1:] if x != 9)
            add(*G, c)
            for x in V[1:]:
                add(V[0], x, G[int(x == c)])
            if h == 2:
                match([x for x in V[1:] if x != c], G[1])
            opt = m + 1 + (n - 1) // 2 * int(h == 2)
    else:
        z = 0 if len(G) == 1 else (2 if h == 2 and n % 2 == 0 else 1)
        C = [x for x in V if x != 9][:z]
        for x in C:
            add(*G, x)
        for k in G[:h]:
            match([x for x in V if x not in C], k)
        opt = n if h == 2 else (n + int(len(G) == 2) + 1) // 2
    assert len(rows) == len(set(rows)) == opt and all(allowed(t) for t in rows)
    demand = opportunities(first, second)
    assert demand <= {p for t in rows for p in combinations(t, 2)}
    return rows


def width(n):
    return (n - 1).bit_length()


def program(first, second):
    """The sender can expose only a single label's loss at each internal node."""
    E = sorted(opportunities(first, second))
    tests = [sum(1 << j for j, p in enumerate(E) if i in p) for i in U]
    by_pair = [
        {k for k, t in enumerate(TRI) if allowed(t) and set(p) <= set(t)} for p in E
    ]

    @cache
    def tree(V):
        if V.bit_count() <= 3:
            ids = [j for j in range(len(E)) if V >> j & 1]
            W = set.intersection(*(by_pair[j] for j in ids))
            if W:
                return (0, 1, [min(W)])
        best = None
        for i, T in enumerate(tests):
            A = V & T
            if A and A != V:
                u, l, a = tree(A)
                v, m, b = tree(V ^ A)
                cand = (1 + max(u, v), l + m, [i, b, a])
                if best is None or cand < best:
                    best = cand
        assert best
        return best

    d, n, t = tree((1 << len(E)) - 1)
    tree.cache_clear()
    for p in E:
        node = t
        while len(node) > 1:
            node = node[1 + int(node[0] in p)]
        assert set(p) <= set(TRI[node[0]]) and allowed(TRI[node[0]])
    return d, n, t


def profiles(stock, immune):
    first = [x for x in U if x != stock]
    second = first if immune else U
    A = [x for x in first if x in O]
    G = [x for x in first if x in H]
    samples = {}
    for i in range(len(A) + 1):
        for j in range(len(G) + 1):
            if i + j:
                samples[i, j] = len(cover(A[:i] + G[:j], second))

    def parts(n, h, least=(0, 1)):
        if not n + h:
            yield ()
        for x, y in samples:
            if x <= n and y <= h and (x, y) >= least:
                for p in parts(n - x, h - y, (x, y)):
                    yield ((x, y), *p)

    front = []
    total = 0
    for p in parts(len(A), len(G)):
        total += 1
        a = [samples[q] for q in p]
        bill = (
            len(p),
            max(a),
            sum(a),
            width(len(p)) + width(max(a)),
            width(sum(1 << width(v) for v in a)),
        )
        if any(all(x <= y for x, y in zip(row[0], bill, strict=True)) for row in front):
            continue
        front = [
            row
            for row in front
            if not all(x <= y for x, y in zip(bill, row[0], strict=True))
        ]
        front.append((bill, p))
    data = []
    for cost, path in sorted(front):
        menus = []
        i = j = 0
        for x, y in path:
            group = A[i : i + x] + G[j : j + y]
            rows = cover(group, second)
            assert len(rows) == samples[x, y]
            menus.append([group, [TRI.index(t) for t in rows]])
            i += x
            j += y
        data.append([cost, menus])
    return {
        "spare": stock,
        "immune": immune,
        "profile count": total,
        "front": data,
        "prices": [[*p, v] for p, v in samples.items()],
    }


def third():
    # Build distinct leaves for the 36 outside pairs, assigning at most one other pair per leaf.
    groups = {}
    for i, j in combinations(range(9), 2):
        a, b = O[i], O[j]
        diff = min(j - i, 9 - j + i)
        h = 5 if diff == 1 else 7
        t = tuple(sorted((h, a, b)))
        groups[t] = [(a, b)]
        if diff <= 2:
            x = a if (i + diff) % 9 == j else b
            groups[t].append(tuple(sorted((x, h))))
    groups[0, 5, 7] = [(5, 7)]
    assert len(groups) == 37 and all(allowed(t) for t in groups)
    assert sorted(p for P in groups.values() for p in P) == list(combinations(U, 2))
    hits = []
    for p in combinations(U, 2):
        hits.append(sum(allowed((*p, k)) for k in U if k not in p))
    assert hits.count(9) == 16
    worst = 0
    for t, P in groups.items():
        for k in U:
            worst = max(worst, sum(k not in p and allowed((*p, k)) for p in P))
    assert worst == 2
    return {
        "letters": worst,
        "robust": hits.count(9),
        "completions": hits,
        "pairs": [[t, p] for t, p in groups.items()],
    }


def run(times, inputs):
    # A two-spare start needs all one- and two-loss tests.
    possible = []
    for S in combinations(U, 2):
        F = [x for x in U if x not in S]
        if all(
            allowed((*S, x))
            and any(all(allowed((s, x, y)) for y in U if y != s and y != x) for s in S)
            for x in F
        ):
            possible.append(S)
    assert not possible
    P = [
        profiles(s, immune)
        for s in (None, 5, 0)
        for immune in (False, True)
        if s is not None or not immune
    ]
    return {
        "banks": actual(),
        "profiles": P,
        "initial two spares": possible,
        "third": third(),
        "label tree": program(U, U),
    }
