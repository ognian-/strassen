"""Independent-set bounds inside a clique search. Named witnesses use bit sets."""

from ._ringgraph import bits, mask, valid


def largest(G, initial=0, all_at=0):
    best = initial
    size = all_at - 1 if all_at else initial.bit_count()
    calls = 0
    hits = []

    def visit(C, H, n, order):
        nonlocal size, best, calls
        calls += 1
        if n == all_at:
            hits.append(C)
            return
        if not H:
            if n > size:
                best, size = C, n
            return
        free = H
        choices = []
        k = 0
        # For a prefix through class k the best possible gain is k.
        while free:
            k += 1
            keep = free
            for j in order:
                a = 1 << j
                if a & keep:
                    keep &= ~(G[j] | a)
                    free ^= a
                    if k + n > size:
                        choices.append((j, k))
                    if not keep:
                        break
            if k + n + free.bit_count() <= size:
                return
        for j, k in reversed(choices):
            if k + n <= size:
                return
            a = 1 << j
            visit(C | a, H & G[j], n + 1, order)
            H ^= a

    J = (1 << len(G)) - 1
    while J:
        i = min(bits(J), key=lambda j, U=J: (G[j] & U).bit_count())
        H = G[i] & J
        J ^= 1 << i
        if H.bit_count() + 1 <= size:
            continue
        order = sorted(bits(H), key=lambda j, H=H: -(H & G[j]).bit_count())
        visit(1 << i, H, 1, order)
    if all_at:
        assert all(C.bit_count() == all_at and valid(G, C) for C in hits)
        return hits, calls
    assert valid(G, best)
    return best, calls


def contracted(G, labels):
    H = [0] * len(G)
    for i, g in enumerate(G):
        H[labels[i]] |= mask(labels[v] for v in bits(g))
    return H


def first_merge(G, k):
    """Contract only equalities obtained directly from two k-cliques."""
    patterns = {}
    labels = list(range(len(G)))
    B, calls = largest(G, all_at=k)
    pairs = []
    for C in B:
        for i in bits(C):
            a = C ^ (1 << i)
            j = patterns.setdefault(a, i)
            v, w = labels[i], labels[j]
            if v != w:
                pairs.append((i, j, list(bits(a))))
                labels = [w if t == v else t for t in labels]
    H = contracted(G, labels)
    assert not any(H[i] >> i & 1 for i in range(len(G)))
    Z, t = largest(H)
    return {
        "found": len(B),
        "calls": [calls, t],
        "equal": pairs,
        "joined": list(bits(Z)),
    }


def lift(G, k, proof):
    """Turn a conflict after equalities into a strict rate lower bound."""
    from collections import Counter, defaultdict
    from fractions import Fraction
    from itertools import combinations

    reps = proof["joined"]
    assert len(reps) > k
    adj = defaultdict(list)
    for i, j, H in proof["equal"]:
        U = mask(H)
        assert i != j and U.bit_count() == k - 1
        assert i not in H and j not in H
        A, B = U | 1 << i, U | 1 << j
        assert valid(G, A) and valid(G, B)
        adj[i].append((j, B, A))
        adj[j].append((i, A, B))

    def paths(root):
        tree = {root: []}
        todo = [root]
        while todo:
            i = todo.pop()
            for j, B, A in adj[i]:
                if j not in tree:
                    tree[j] = tree[i] + [(B, A)]
                    todo.append(j)
        return tree

    groups = {i: paths(i) for i in reps}
    assert len(set().union(*groups.values())) == sum(map(len, groups.values()))
    D = Counter()
    for i, j in combinations(reps, 2):
        _, a, b = min(
            (len(U) + len(V), a, b)
            for a, U in groups[i].items()
            for b, V in groups[j].items()
            if G[a] >> b & 1
        )
        for B, A in groups[i][a]:
            D[B, j] += 1
            D[A, j] -= 1
        for B, A in groups[j][b]:
            D[B, a] += 1
            D[A, a] -= 1
    T = sum(map(abs, D.values()))
    # Verify the off-diagonal support after substitutions exactly.
    check = Counter((i, j) for i, j in combinations(reps, 2))
    for (K, j), z in D.items():
        for i in bits(K):
            check[min(i, j), max(i, j)] += z
    s = len(reps)
    assert sum(check.values()) == s * (s - 1) // 2
    assert all(not w or (G[i] >> j & 1 and w == 1) for (i, j), w in check.items())
    mu = Fraction(s * (s - k), 2 * T * (k - 1))
    ratio = (mu * s * s + T * (k * k + mu * mu)) / (mu * s + T * (k + mu * mu))
    assert ratio > k
    return [T, mu.numerator, mu.denominator, ratio.numerator, ratio.denominator]
