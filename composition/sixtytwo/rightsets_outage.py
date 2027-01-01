"""One physical point, one indexed support and two indistinguishable routes."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations

from ..sixty.rightsets_eleven import OTHER, STANDARD, expand
from ..sixtyone.rightsets_programs import native
from ..sixtyone.rightsets_windows import P, T, clean, read
from ._write import emit


def routed(path, t):
    E, V, G = expand(path)
    n = len(E)
    R = []
    for i in t:
        a, b, c = E[i]
        row = [(q == c) - (q == a) - (q == b) for q in range(n + 1)]
        R.append([v * row[i + 1] for v in row])
    w = [G[-1][i] for i in t]
    assert all(
        sum(a * b for a, b in zip(w, col, strict=True)) == d
        for col, d in zip(
            zip(*R, strict=True), [-V[-1]] + [0] * (n - 1) + [1], strict=True
        )
    )
    return R, w


def requirements(R, w, p):
    demands = []
    columns = []
    for col in list(zip(*R, strict=True))[1:-1]:
        I = [i for i, c in enumerate(col) if c]
        columns.append(col)
        assert len(I) >= 2
        for m in range(1, 1 << (len(I) - 1)):
            if not sum(w[i] * col[i] for j, i in enumerate(I) if m >> j & 1) % p:
                raise AssertionError((p, I, m))
            demands.append(
                frozenset(
                    (i, j, -col[i] * col[j])
                    for a, i in enumerate(I)
                    for b, j in enumerate(I)
                    if i < j and (m >> a ^ m >> b) & 1
                )
            )
    return columns, demands


def price(req, usable):
    ordered = sorted(set(req), key=lambda d: (len(d), sorted(d)))
    rows = []
    for d in ordered:
        if all(not e <= d for e in rows):
            rows.append(d)
    masks = defaultdict(int)
    for k, d in enumerate(rows):
        for e in d:
            masks[e] |= 1 << k

    @cache
    def best(left):
        if not left:
            return 0, 0, []
        r = rows[(left & -left).bit_length() - 1]
        scores = []
        for e in r:
            u, v, L = best(left & ~masks[e])
            scores.append((1 + u, int(e not in usable) + v, [e] + L))
        return min(scores)

    bill = best((1 << len(rows)) - 1)
    assert all(set(bill[2]) & d for d in req)
    return [len(rows), best.cache_info().currsize, *bill]


def loss(row):
    t, p = row["permutation"], row["p"]
    a, b = [path for path in STANDARD + OTHER if path[-1] == p]
    if p == 577:
        a, b = b, a
    A, u = routed(a, range(len(t)))
    B, v = routed(b, t)
    X, Y = set(native(A)), set(native(B))
    assert X & Y == set(map(tuple, row["common"]))
    ax, rx = requirements(A, u, p)
    by, ry = requirements(B, v, p)
    i, j = next(
        (i, j)
        for i, j in combinations(range(len(t)), 2)
        if (u[i] * v[j] - u[j] * v[i]) % p
    )
    delta = (u[i] * v[j] - u[j] * v[i]) % p
    zap = [0] * len(t)
    zap[i] = 2 * u[j] * pow(delta, -1, p) % p
    zap[j] = -2 * u[i] * pow(delta, -1, p) % p
    assert sum(x * y for x, y in zip(u, zap, strict=True)) % p == 0
    assert sum(x * y for x, y in zip(v, zap, strict=True)) % p == p - 2
    assert set(ax) & set(by)
    return {
        "p": p,
        "routing": [a, b],
        "paths": [u, v],
        "collision": zap,
        "shared": sorted(set(ax) & set(by)),
        "prices": [price(*z) for z in [(rx, X), (ry, Y), (rx + ry, X & Y)]],
        "forced": [
            [i, j, d]
            for i, j, d in sorted({next(iter(r)) for r in rx + ry if len(r) == 1})
        ],
    }


def backups():
    index = {min(t, 65535 ^ t): i for i, t in enumerate(T)}
    bank = defaultdict(list)
    for size in (2, 3):
        for z in combinations(range(len(T)), size):
            w = T[z[0]] ^ T[z[1]] ^ (T[z[2]] if size == 3 else 0)
            i = index.get(min(w, 65535 ^ w))
            if i is not None and len({P[j] for j in (*z, i)}) == size + 1:
                bank[i].append(z)
    weak = [
        j
        for j in range(len(T))
        if not any(
            len({P[k] for k in a + b}) == len(a + b)
            for a, b in combinations(bank[j], 2)
        )
    ]
    left = tuple(j for j in range(len(T)) if P[j] != P[51] and j not in weak)
    possible = clean(T[51], left, 3)
    pairs = defaultdict(list)
    for a, b in combinations(range(len(T)), 2):
        pairs[T[a] ^ T[b]].append((a, b))
    for j in weak:
        for x, V in pairs.items():
            for y in (T[j] ^ x, T[j] ^ x ^ 65535):
                for a, b in V:
                    for c, d in pairs.get(y, ()):
                        if b < c and len({P[u] for u in (a, b, c, d, j)}) == 5:
                            bank[j].append((a, b, c, d))
    return bank, weak, possible


def build(banks, i, S):
    blocked = {P[j] for j in S + [i]}

    def arm(node, used):
        if isinstance(node, int):
            return node
        j, a, b = node
        F = [q for q in banks[j] if all(P[k] not in used for k in q)]
        for p, q in combinations(F, 2):
            other = {P[k] for k in p + q}
            if len(other) != len(p + q):
                continue
            u = arm(a, used | other)
            if u is None:
                continue
            v = arm(b, used | other)
            if v is not None:
                return [j, p, q, u, v]
        return None

    # Stronger prescription. No helper touches any member of the base bank.
    sides = [clean(t, tuple(S), 3) for t in (T[i], 65535 ^ T[i])]
    assert all(t is not None for t in sides)
    return [arm(w, blocked) for w in sides]


def check(i, tree):
    stock = set()
    counts = Counter()
    for x in range(16):
        for bad in [-1, *sorted(set(P) - {P[i]})]:
            for mode in (1, 2):
                v = tree[1 - (T[i] >> x & 1)]
                used = {P[i]}
                stock.add(i)

                def estimate(L, j, used=used, bad=bad, mode=mode, x=x):
                    s = 0
                    dead = False
                    for k in L:
                        assert P[k] not in used
                        stock.add(k)
                        used.add(P[k])
                        if bad == P[k] and mode == 1:
                            dead = True
                        s ^= T[k] ^ (65535 * (P[k] == bad))
                    if dead:
                        return -1
                    assert s in (T[j], T[j] ^ 65535)
                    return (s >> x & 1) ^ int(T[j] != Lvalue(L))

                while isinstance(v, list):
                    j, p, q, a, b = v
                    c = [estimate([j], j), estimate(p, j)]
                    if mode == 2:
                        c.append(estimate(q, j))
                    y = max(c) if mode == 1 else int(sum(c) >= 2)
                    v = a if y else b
                assert v == x
                counts[mode, len(used)] += 1
    return sorted(stock), sorted(counts.items())


def Lvalue(L):
    s = 0
    for i in L:
        s ^= T[i]
    return s


def run():
    prior = read("rightsets_programs", 61)
    allroutes = [loss(row) for row in prior["exchange"]]
    banks, weak, possible = backups()
    windows = []
    for old in read("rightsets_windows", 60)["results"]:
        i = old["root"]
        for d, f, S, *_ in old["attained"]:
            if f:
                continue
            tree = build(banks, i, S)
            if all(tree):
                break
        else:
            raise AssertionError(i)
        windows.append([i, S, tree, *check(i, tree)])
    S = [80, 7, 107, 9, 1, 4, 12]
    tree = build(banks, 51, S)
    assert all(tree)
    windows.append([51, S, tree, *check(51, tree)])
    return {"routes": allroutes, "windows": windows, "weak": weak, "possible": possible}


if __name__ == "__main__":
    emit(run)
