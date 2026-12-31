"""Two independently ordered tapes changing the same signed window."""

from collections import Counter
from functools import cache
from itertools import combinations
from math import gcd

from ..fiftyseven.rightsets import read


@cache
def atlas():
    from ..fiftyfive.oddmotion import expand, sectors

    # The signed coefficient basis is fixed throughout. Normalize a row by
    # sign for span comparisons, retaining physical masks for every restart.
    V = {}
    for j, orbit in enumerate(sectors(8)):
        for M, s in orbit.items():
            for x, t in expand(M).items():
                if x not in V:
                    V[x] = [0] * 30
                V[x][j] += t * s
    rows = {0: 0}
    coder = {}
    for x, a in sorted(V.items()):
        r = tuple(a)
        if not any(r):
            rows[x] = 0
            continue
        r = min(r, tuple(-v for v in r))
        rows[x] = 1 << coder.setdefault(r, len(coder))
    assert all(rows.get(x, 0) == rows.get(65535 ^ x, 0) for x in range(65536))
    return rows, tuple(coder)


def positions(word):
    p = list(range(16))
    states = [tuple(p)]
    for i in word:
        assert 0 <= i <= 14
        p[i], p[i + 1] = p[i + 1], p[i]
        states.append(tuple(p))
    return states


def mask(order, i):
    return sum(1 << j for j in (order + order)[i + 1 : i + 9])


def price(p):
    return sum(y < x for i, x in enumerate(p) for y in p[i + 1 :])


def selected(mask):
    while mask:
        b = mask & -mask
        yield b.bit_length() - 1
        mask ^= b


@cache
def rank2(S):
    basis = {}
    for j in selected(S):
        row = binary(j)
        while row:
            a = row.bit_length()
            if a not in basis:
                basis[a] = row
                break
            row ^= basis[a]
    return len(basis)


@cache
def binary(j):
    return sum((x & 1) << i for i, x in enumerate(atlas()[1][j]))


def rank(S):
    if rank2(S) == 30:
        return 30
    basis = {}
    for j in selected(S):
        r = atlas()[1][j]
        while r:
            k = next((i for i, x in enumerate(r) if x), None)
            if k is None:
                break
            if k not in basis:
                basis[k] = r
                break
            v = basis[k]
            d = gcd(v[k], r[k])
            a, b = v[k] // d, r[k] // d
            r = tuple(a * x - b * y for x, y in zip(r, v))
    return len(basis)


def split(w):
    assert 7 not in w
    return tuple(i for i in w if i < 7), tuple(i for i in w if i > 7)


def network(A, B, cap):
    # A vertex knows both permutations even when the path is concealed.
    U, V = positions(A), positions(B)
    h, l = list(map(price, U)), list(map(price, V))
    G = {}
    for i, x in enumerate(U):
        for j, y in enumerate(V):
            if h[i] + l[j] > cap:
                continue
            p = x[:8] + y[8:]
            prev = []
            for t, word, k in (((i - 1, j), A, i), ((i, j - 1), B, j)):
                if k and t in G:
                    m = word[k - 1]
                    prev.append((t, m, mask(p, m)))
            if prev or not i + j:
                G[i, j] = p, prev
    final = len(A), len(B)
    need = {final}
    for t in reversed(G):
        if t in need:
            need.update(x for x, _, _ in G[t][1])
    return {t: G[t] for t in G if t in need} if final in G else {}


def paths(G):
    D = {(0, 0): 1}
    for t, (_, arcs) in G.items():
        if arcs:
            D[t] = sum(D[v] for v, _, _ in arcs)
    return D[next(reversed(G))] if G else 0


def native(w, origin=None):
    rows = atlas()[0]
    p = positions(w)
    inv = list(range(16)) if origin is None else [origin.index(a) for a in range(16)]
    return [
        rows.get(mask(tuple(inv[x] for x in t), m), 0)
        for t, m in zip(p[1:], w, strict=True)
    ]


def merge(A, B, cap, client, lead=(), max_nodes=80000):
    """Count all physically possible merges after the indicated forced letters.
    The second mask only marks readings seen at least twice.
    """
    G = network(A, B, cap)
    if not G:
        return 0, "height", 0, 0, None
    rows = atlas()[0]
    # A suffix cannot collect more nonzero answers than this longest
    # additive path. Distinct signed values give a second bound.
    left = {t: 0 for t in G}
    future = left.copy()
    for t, (_, arcs) in reversed(G.items()):
        for v, _, m in arcs:
            b = rows.get(m, 0)
            left[v] = max(left[v], left[t] + bool(b))
            future[v] |= future[t] | b
    seen = {(0, 0): {(0, 0): ()}}
    counts = {(0, 0): 1}
    nodes = 0
    for t, (_, arcs) in G.items():
        d = sum(t)
        if not d:
            continue
        block = {}
        counts[t] = 0
        for v, e, m in arcs:
            if d <= len(lead) and e != lead[d - 1]:
                continue
            counts[t] += counts[v]
            b = rows.get(m, 0)
            for (S, D), w in seen[v].items():
                H = S | b
                if H.bit_count() + left[t] < 30 or (H | future[t]).bit_count() < 30:
                    continue
                multi = D | (S & b) if client == "H" else 0
                if client == "H" and left[t] and H.bit_count() + left[t] <= 30:
                    continue
                block.setdefault((H, multi), w + (e,))
        seen[t] = block
        nodes += len(block)
        if nodes > max_nodes:
            return paths(G), "ceiling", nodes, 0, None
    M = 0
    for (S, D), w in seen[t].items():
        if client == "Q":
            r = rank(S)
        elif client == "H":
            r = min([rank2(S), *(rank2(S ^ (1 << j)) for j in selected(S ^ D))])
        else:
            r = rank2(S)
        M = max(M, r)
        if r == 30:
            return counts[t], "candidate", nodes, M, w
    return counts[t], "exclusion", nodes, M, None


def test_prefix():
    q = read("shallow", 57)["insured_after_five"]
    w = q["robust"]
    A, B = split(w)
    ans = []
    for k in (6, 7, 8, 9, 10):
        d = merge(A, B, 13, "H", tuple(q["Q"][:k]))
        ans.append([k, *d])
    return ans


def opened():
    q = read("shallow", 57)["open_upper"]
    results = []
    for cap, delnum, client in ((11, 1, "Z"), (10, 1, "Z"), (11, 2, "Q")):
        A, B = split(q[str(cap)]["word"])
        shape = Counter()
        for lost in combinations(range(len(A) + len(B)), delnum):
            x = tuple(m for i, m in enumerate(A) if i not in lost)
            y = tuple(m for i, m in enumerate(B, len(A)) if i not in lost)
            shape[x, y] += 1
        histogram = Counter()
        words = []
        visits = 0
        for (x, y), copies in sorted(shape.items()):
            v, status, _, _, w = merge(x, y, cap, client, max_nodes=2400)
            histogram[status] += 1
            visits += v
            if w:
                words.append(w)
        results.append([cap, delnum, len(shape), dict(histogram), visits, words[:5]])
    return results


def opposed(w, cap):
    # Filter both height budgets first, then require a common ideal through t.
    a, b = split(w)
    G = network(a, b, cap)
    if not G:
        return [cap, 0, [], []]
    full = len(a), len(b)
    rows = atlas()[0]
    counts = Counter()

    def inversions(Q):
        return sum(
            1 << (j * 16 + k)
            for j in range(16)
            for k in range(j)
            if Q.index(j) < Q.index(k)
        )

    orders = {v: inversions(Q) for v, (Q, _) in G.items()}
    unresolved = []
    for t, (P, _) in G.items():
        d = min(sum(t), 42 - sum(t))
        if d < 2 or P == tuple(range(16)):
            continue
        inv = tuple(P.index(h) for h in range(16))
        D = {(0, 0): 1}
        for v, (Q, arcs) in G.items():
            if not arcs or (v[0] - t[0]) * (v[1] - t[1]) < 0:
                continue
            n = sum(D.get(x, 0) for x, _, _ in arcs)
            if not n:
                continue
            if (orders[v] ^ orders[t]).bit_count() <= cap:
                D[v] = n
        if full not in D:
            counts["incompatible"] += 1
            continue
        possible = {full}
        S = set()
        for v in reversed(D):
            if v in possible:
                for u, _, m in G[v][1]:
                    if u in D:
                        possible.add(u)
                        S.add(m)
        assert t in possible
        columns = 0
        for m in S:
            columns |= rows.get(sum(1 << inv[h] for h in selected(m)), 0)
        if columns.bit_count() < 30:
            counts["types"] += 1
            continue
        if rank(columns) < 30:
            counts["span"] += 1
            continue
        counts["pending"] += 1
        unresolved.append([t, D[full], columns.bit_count()])
    return [cap, paths(G), sorted(counts.items()), unresolved]


def checked(w, cap, erased=False):
    from ..fiftysix.rebase import invariants

    rows = atlas()[1]
    obs = [rows[x.bit_length() - 1] if x else (0,) * 30 for x in native(w)]
    high = max(map(price, positions(w)))
    assert high <= cap
    if erased:
        a = [
            list(v) + [int(i == j) for j in range(len(obs))] for i, v in enumerate(obs)
        ]
        unit = True
        for c in range(30):
            for i in range(c + 1, len(a)):
                while a[i][c]:
                    r = a[c][c] // a[i][c]
                    a[c], a[i] = a[i], [x - r * y for x, y in zip(a[c], a[i])]
            if abs(a[c][c]) != 1:
                unit = False
                break
        if unit:
            gs = [gcd(*(r[j + 30] for r in a[30:])) for j in range(len(obs))]
            vals = [(30 - int(not g), 29 + g % 2, g or None) for g in gs]
        else:
            vals = [invariants(obs[:i] + obs[i + 1 :]) for i in range(len(w))]
    else:
        vals = [invariants(obs)]
    return [len(w), high, [list(v) for v in vals]]


def run(times, inputs):
    # Every old schedule is checked with its own order and signs.
    u = read("shallow", 57)
    common = read("crossing", 57)
    controls = []
    for case in (common, u["insured_after_five"]):
        q = case["Q"]
        z = case["Z"][0] if "protected" in case else case["Z"]
        h = case.get("protected", case.get("robust"))
        controls.append([checked(q, 13), checked(z, 13), checked(h, 13, True)])
    old = read("resets", 58)
    closed = []
    for v in old:
        w = v["source"]
        assert positions(w)[-1] == tuple(range(16))
        original = checked(w, v["peak"])
        low = merge(*split(w), 11, "Q")
        shifted = [opposed(w, c) for c in (12, 13)]
        closed.append([v["peak"], original, low, shifted])
    retained = []
    for cap in (10, 11):
        w = u["open_upper"][str(cap)]["word"]
        retained.append(checked(w, cap))
    prefix = test_prefix()
    suffix = opened()
    backup = [[k, checked(w, 13, True)] for k, _, _, _, _, w in prefix if w]
    candidates = [[c, l, checked(w, c)] for c, l, _, _, _, wins in suffix for w in wins]
    return {
        "controls": controls,
        "old_open": retained,
        "closed": closed,
        "prefix": prefix,
        "open": suffix,
        "backup": backup,
        "candidates": candidates,
    }
