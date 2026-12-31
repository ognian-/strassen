"""Common translations on a dependent block, and explicit register prices."""

from collections import Counter
from functools import cache
from itertools import combinations, product

from ..fiftyseven.choicesbase import normalized, past


@cache
def outer(y, z):
    return sum(z << (9 * j) for j in range(9) if y >> j & 1)


def tensor(W):
    a = 0
    for x, y, z in W:
        b = outer(y, z)
        for t in range(9):
            if x >> t & 1:
                a ^= b << (81 * t)
    return a


def normal(B, x):
    for k in sorted(B, reverse=True):
        if x >> k & 1:
            x ^= B[k]
    return x


def span(rows):
    B = {}
    for x in rows:
        t = normal(B, x)
        if t:
            B[t.bit_length() - 1] = t
    return B


def decode(row):
    return tuple((v & 511, (v >> 9) & 511, v >> 18) for v in row)


def witnesses(W, TT, unit):
    assert tensor(W) == unit
    A = {(y, z) for x, y, z in W}
    assert len(span(outer(y, z) for y, z in A)) == 15
    J = [(len(A & V), j) for j, V in enumerate(TT)]
    h = max(J)[0]
    hits = []
    for n, j in J:
        if n != h:
            continue
        B = span(outer(y, z) for y, z in A & TT[j])
        new = [u for u in W if u[1:] not in TT[j]]
        assert (
            len(new) == 15 - h == len(span(normal(B, outer(y, z)) for x, y, z in new))
        )
        v = tensor(new)
        a = [normal(B, (v >> (81 * l)) & ((1 << 81) - 1)) for l in range(9)]
        assert a == [normal(B, (unit >> (81 * l)) & ((1 << 81) - 1)) for l in range(9)]
        j1, j2 = next((x, z) for x, z in combinations(new, 2) if x[0] != z[0])
        assert normal(B, outer(*j1[1:]) ^ outer(*j2[1:]))
        hits.append((j, len(span(a))))
    return [13 - h, hits, [x + (y << 9) + (z << 18) for x, y, z in W]]


@cache
def dependencies(X):
    B = {}
    F = [0]
    for j, x in enumerate(X):
        t = 1 << j
        while x and x.bit_length() in B:
            u, r = B[x.bit_length()]
            x ^= u
            t ^= r
        if not x:
            F.extend([m ^ t for m in F])
        else:
            B[x.bit_length()] = (x, t)
    return [tuple(i for i in range(len(X)) if m >> i & 1) for m in F if m]


def shifts(A):
    # Rank one must use a cover by a row and a column. For a common row
    # or column the same output positions have independent other legs.
    X, Y, Z = zip(*A, strict=True)
    for ids in dependencies(X):
        ys = {Y[i] for i in ids}
        zs = {Z[i] for i in ids}
        if len(ys) < 2 or len(zs) < 2:
            raise AssertionError("collinear dependent block")
        if len(ids) < 3:
            continue  # common-leg basis moves and permutations
        u = ids[0]
        v = (
            next(i for i in ids if Y[i] != Y[u] and Z[i] != Z[u])
            if any(Y[i] != Y[u] and Z[i] != Z[u] for i in ids)
            else None
        )
        if v is None:
            v = next(i for i in ids if Y[i] != Y[u])
            u = next(i for i in ids if Z[i] != Z[u])
        a, b, c, d = Y[u], Z[u], Y[v], Z[v]
        for y, z in ((a, d), (c, b)):
            if all((Y[i] == y) ^ (Z[i] == z) for i in ids):
                H = list(A)
                for i in ids:
                    H[i] = (X[i], y, Z[i] ^ z) if Y[i] == y else (X[i], Y[i] ^ y, z)
                yield 1, ids, outer(y, z), H
        if len(ids) > 6 or not ys <= {a, c, a ^ c} or not zs <= {b, d, b ^ d}:
            continue
        T = {outer(y, z): (y, z) for y, z in product((a, c, a ^ c), (b, d, b ^ d))}
        for e in (0, outer(a, d), outer(c, b)):
            D = e ^ outer(a, b) ^ outer(c, d)
            if all(outer(Y[i], Z[i]) ^ D in T for i in ids):
                H = list(A)
                for i in ids:
                    H[i] = (X[i], *T[outer(Y[i], Z[i]) ^ D])
                yield 2, ids, D, H


def lifts():
    TT = [{(y, z) for x, y, z in W} for _, _, W, _ in past(52, "split")["types"]]
    seed = [decode(v[1:]) for v in past(56, "sevenlabels")["packed"]]
    extra = past(58, "rightsets_rank")["flips"]
    assert sum(len(t[2]) for t in extra if t[0] == 8) == 822
    old = seed + [decode(v[3]) for v in extra]
    seen = {tuple(sorted(W)) for W in old}
    target = tensor(seed[0])
    assert len(seen) == 387
    fresh = {}
    stats = Counter()
    for j, W in enumerate(old):
        assert tensor(W) == target
        for t in range(3):
            A = [z[t:] + z[:t] for z in W]
            assert len({(y, z) for x, y, z in A}) == 15
            for r, G, D, H in shifts(A):
                C = tuple(sorted(q[-t:] + q[:-t] for q in H))
                assert tensor(C) == target
                stats[r, t, len(G), C in seen] += 1
                if C not in seen:
                    fresh.setdefault(C, [j, t, G, D])
    rows = [[key, witnesses(W, TT, target)] for W, key in fresh.items()]
    dependencies.cache_clear()
    return {"stats": [[*k, c] for k, c in sorted(stats.items())], "new": rows}


def replay(k):
    from ..fiftyseven.rightsets_rank import ORDER

    W = [decode(v[1:]) for v in past(56, "sevenlabels")["packed"] if v[0] == 7][26]
    T = list(ORDER)
    if k >= 3:
        h = T.index(("x", 0, 4, 32))
        t = T.index(("p", 0, 5, 2))
        block = [
            ("x", 0, 4, 32),
            ("y", 1, 16, 32),
            ("y", 2, 48, 128),
            ("y", 1 if k == 3 else 3, 176, 256),
            ("p", 1 if k == 3 else 3, 2, 32),
            ("x", 0, 36, 16),
            ("p", 2, 4, 34),
            ("x", 0, 52, 2),
        ]
        if k == 3:
            block.append(("y", 1, 16, 32))
        T[h:t] = block
        T = T[: T.index(("p", 1, 13, 0))] + [
            ("p", 1, 13, 0),
            ("x", 2, 16, 32),
            ("p", 2, 3, 18),
            ("s", 1, 2, 8),
            ("x", 0, 304, 128),
            ("p", 0, 14, 0),
            ("s", 1, 0, 128),
            ("y", 0, 1, 64),
            ("y", 0, 65, 128),
            ("p", 0, 10, 8),
            ("s", 1, 0, 65),
        ]
    R = [None] * k
    paid = Counter()
    wrong = []
    sent = [0] * 15
    births = set()
    for j, (s, d, u, v) in enumerate(T):
        paid[s] += 1
        if s in ("x", "y"):
            assert all(t.bit_count() == 1 or (s, t) in R for t in (u, v))
            R[d] = (s, u ^ v)
            continue
        if s == "p":
            assert u not in births and all(
                t.bit_count() == 1 or (a, t) in R
                for a, t in zip(("x", "y"), W[u][:2], strict=True)
            )
            births.add(u)
            b = 1 << u
        else:
            assert R[d][0] == R[u][0] == "p"
            b = R[d][1] ^ R[u][1]
        R[d] = ("p", b)
        paid["push"] += v.bit_count()
        for i in range(15):
            if b >> i & 1:
                if v & ~W[i][2]:
                    wrong.append([j, i, v & ~W[i][2], sent[i] & v])
                sent[i] ^= v
    assert len(births) == 15 and sent == [q[2] for q in W]
    return [sum(paid.values()) - 23, dict(paid), wrong, T]


def run(times=None, inputs=None):
    return normalized({"lifts": lifts(), "registers": [replay(k) for k in (2, 3, 4)]})
