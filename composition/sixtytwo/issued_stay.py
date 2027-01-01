"""One stay in the fourteen-letter projection. Allow even a free local signature."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations

from ._write import emit
from .issued_pairs import (
    V,
    fixed,
    inspect,
    link_paths,
    read,
    selection,
    signature,
    sphere,
    xors,
)


def projections(adj):
    vertices = set(V)
    E = {i: adj[i] & vertices for i in V}

    def search(g, spent=False):
        if len(g) - len(set(g)) > 2:
            return
        if len(g) == 14:
            if g[0] not in E[g[-1]]:
                return
            holes = vertices - set(g)
            if len(holes) > 2 or len(holes) == 2 and max(holes) not in E[min(holes)]:
                return
            if any(
                g > L[h:] + L[:h]
                for L in (g, g[::-1])
                for h in range(14)
                if L[h] == g[0]
            ):
                return
            rev = [k for k in range(14) if g[k - 1] == g[(k + 1) % 14]]
            if len(rev) < 2:
                yield g, rev
            return
        for y in sorted(E[g[-1]]):
            turn = len(g) > 1 and g[-2] == y
            if y >= g[0] and not (turn and spent):
                yield from search(g + [y], spent or turn)

    return [q for i in V for q in search([i])]


def run():
    adj, _, _, _, D, _, _, _, z = sphere()
    W = read("issued_twelve", 61)["prefix"]
    R = [signature(t, D) for t in W]
    labels = {
        i: {
            xors(s & z[i] for j, s in enumerate(R[:8]) if a >> j & 1): a
            for a in range(256)
        }
        for i in V
    }
    old = {i: [labels[i][y & z[i]] for y in R[8:]] for i in V}
    base = {i: xors(old[i]) ^ 255 for i in V}
    pairs = {}
    for i, j in combinations(V, 2):
        if j in adj[i]:
            continue
        L = {0}
        for a, b in zip(old[i], old[j], strict=True):
            L |= {t ^ a ^ b for t in L}
        pairs[i, j] = L
    H = {i: {labels[i][signature(t, D) & z[i]] for t in link_paths(adj, i)} for i in V}
    d = {}
    for i in V:
        D0 = {0: 0}
        for q in range(1, 5):
            for a in list(D0):
                for b in H[i]:
                    D0.setdefault(a ^ b, q)
        d[i] = D0

    @cache
    def tails(i, a, k):
        if k == 0:
            return [()] if not a else []
        if not a or d[i][a] > k:
            return []
        out = []
        for S in combinations(sorted(H[i]), k - 1):
            t = a ^ xors(S)
            if t in H[i] and (not S or t > S[-1]):
                out.append((*S, t))
        return out

    @cache
    def ok(i, j, a, b):
        if d[i][a] + d[j][b] > 4:
            return False
        x = a ^ b ^ base[i] ^ base[j]
        L = pairs[min(i, j), max(i, j)]
        if x in L or (a and b and (a in L or b in L)):
            return False
        # The four late images in a space of dimension three must be distinct and nonzero.
        U = L | {x ^ y for y in L}
        C = [-1] * 256
        for y in range(256):
            if C[y] < 0:
                for t in U:
                    C[y ^ t] = y
        for k in (2, 1, 3, 4, 0):
            if d[i][a] > k or d[j][b] > 4 - k:
                continue
            for A in tails(i, a, k):
                T = {C[t] for t in A}
                if 0 in T or len(T) != k:
                    continue
                for B in tails(j, b, 4 - k):
                    F = T | {C[t] for t in B}
                    if len(F) == 4 and 0 not in F:
                        return True
        return False

    table = {}
    for h in inspect(adj, D, z)[0]:
        for j, y in enumerate(fixed(adj, D, z, h)):
            g = signature(y, D)
            m = [j % 2 ^ (j // 2 * (k % 2)) for k in range(14)]
            for k, i in enumerate(h):
                a, b = h[k - 1], h[(k + 1) % 14]
                u = labels[i][g & z[i]]
                for key in [(i, a, b, m[k - 1], m[k]), (i, b, a, m[k], m[k - 1])]:
                    assert table.setdefault(key, u) == u
    M = (1 << (1 << 14)) - 1
    bits = [
        (M // ((1 << (2 << j)) - 1)) * (((1 << (1 << j)) - 1) << (1 << j))
        for j in range(14)
    ]
    tb = [
        [
            (
                x,
                y,
                (bits[k - 1] if x else M ^ bits[k - 1])
                & (bits[k] if y else M ^ bits[k]),
            )
            for x in range(2)
            for y in range(2)
        ]
        for k in range(14)
    ]

    @cache
    def single(k, i, a, b):
        return {base[i] ^ table[i, a, b, x, y]: s for x, y, s in tb[k]}

    stats = Counter()
    examples = []
    for g, rev in projections(adj):
        u = g[rev[0]] if rev else 0
        stats[bool(u), "paths"] += 1
        A = {i: {base[i]: M} for i in V}
        for k, i in enumerate(g):
            if i == u:
                continue
            B = single(k, i, g[k - 1], g[(k + 1) % 14])
            if len(A[i]) == 1:
                A[i] = B
                continue
            q = defaultdict(int)
            for a, t in A[i].items():
                for b, r in B.items():
                    q[a ^ b ^ base[i]] |= t & r
            A[i] = q
        fresh = M if not u else 0
        owed = {u: M} if u else {}
        for i, j in pairs:
            if u in (i, j):
                continue
            good = xors(
                v & w
                for a, v in A[i].items()
                for b, w in A[j].items()
                if ok(i, j, a, b)
            )
            owed = {
                p: (v if p in (i, j) else v & good)
                for p, v in owed.items()
                if p in (i, j) or v & good
            }
            if fresh:
                failed = fresh & ~good
                if failed:
                    for p in (i, j):
                        if p in g:
                            owed[p] = owed.get(p, 0) | failed
                fresh &= good
            if not owed and not fresh:
                break
        assert not fresh
        for p, index in owed.items():
            B = [j for j in V if j != p and j not in adj[p]]
            for v in selection(index):
                stats[bool(u), "eligible"] += 1
                goal = {j: next(a for a, s in A[j].items() if (s >> v) & 1) for j in B}
                feasible = [
                    a
                    for a in range(256)
                    if all(ok(p, j, a, t) for j, t in goal.items())
                ]
                if feasible:
                    examples.append([g, p, v, feasible])
    return {"stats": sorted(stats.items()), "examples": examples}


if __name__ == "__main__":
    emit(run)
