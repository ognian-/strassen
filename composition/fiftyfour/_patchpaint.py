"""Bit-set implementation of the same ordered RDIC colouring policy."""

from functools import lru_cache

from ._rdic import counts, improve, packed


def evaluator(bad):
    # All groups are sets of four-channel positions. Symmetrize
    # the fixed forbidden pairs once per address relation.
    edges = {}
    for r, a, s, b in bad:
        assert max(a, b) < 66
        x = 1 << (r * 66 + a)
        y = 1 << (s * 66 + b)
        edges[x] = edges.get(x, 0) | y
        edges[y] = edges.get(y, 0) | x

    @lru_cache(maxsize=2048)
    def expand(g):
        assert all(v.bit_length() <= 66 for v in g)
        x = sum(v << (66 * j) for j, v in enumerate(g))
        z = x
        forbid = 0
        while z:
            p = z & -z
            forbid |= edges.get(p, 0)
            z -= p
        assert not x & forbid
        return x, forbid

    @lru_cache(maxsize=65536)
    def choose(G):
        n = len(G)
        vectors = list(map(expand, G))
        adj = [[] for _ in G]
        for j, (x, _) in enumerate(vectors):
            for i in range(j):
                if x & vectors[i][1]:
                    adj[i].append(j)
                    adj[j].append(i)
        c = {}
        masks = [0] * n
        degree = [len(row) for row in adj]

        def visit(w, used):
            if len(c) == n:
                return True
            top = -1
            j = -1
            for i in range(n):
                if i not in c:
                    v = masks[i].bit_count() * n + degree[i]
                    if v > top:
                        j = i
                        top = v
            for k in range(min(used + 1, w)):
                bit = 1 << k
                if masks[j] & bit:
                    continue
                c[j] = k
                changed = []
                for i in adj[j]:
                    if not masks[i] & bit:
                        masks[i] |= bit
                        changed.append(i)
                if visit(w, max(used, k + 1)):
                    return True
                del c[j]
                for i in changed:
                    masks[i] ^= bit
            return False

        # Failing smaller widths does not alter the first feasible solution.
        for w in range(2, n + 1):
            if visit(w, 0):
                break
        assert len(c) == n
        cols = improve(G, adj, c)
        B = packed(G, cols)
        return B, sum(counts(B))

    return choose
