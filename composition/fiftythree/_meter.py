"""Count the matching polynomial of receipt transitions, with a named start."""

from collections import Counter
from math import comb, factorial, perm


def matching(V, S, y):
    # Rows with the same set of origins are interchangeable target sites
    # until used. A matching consumes one specific site of that type.
    U = sorted({b for a in V for b in S[a]})
    kinds = Counter(tuple(a for a in V if u in S[a]) for u in U)
    slots = list(kinds.values())
    start = tuple(0 for _ in slots)
    M = {start: 1}

    def hist():
        H = Counter()
        for t, n in M.items():
            H[sum(t)] += n
        return [H[i] for i in range(max(H) + 1)]

    for a in [t for t in V if t != y] + [y]:
        if a == y:
            first = hist()
        nxt = M.copy()
        for t, n in M.items():
            for i, L in enumerate(kinds):
                if a not in L or t[i] == slots[i]:
                    continue
                k = (*t[:i], t[i] + 1, *t[i + 1 :])
                nxt[k] = nxt.get(k, 0) + n * (slots[i] - t[i])
        M = nxt
    allcounts = hist()
    first.extend([0] * (len(allcounts) - len(first)))
    return first, [b - a for a, b in zip(first, allcounts, strict=True)]


def max_match(V, S, y):
    # Start with y. Every augmentation keeps prior left vertices covered.
    M = {}

    def add(a, seen):
        for b in sorted(S[a] - seen):
            if b in seen:
                continue
            seen.add(b)
            if b not in M or add(M[b], seen):
                M[b] = a
                return True
        return False

    for a in [y] + [a for a in V if a != y]:
        add(a, set())
    return [(y, b) for b in M if M[b] == y] + sorted(
        (a, b) for b, a in M.items() if a != y
    )


def dist(N, k, a, b):
    # Count k distinct extra sites after a designated opening receipt.
    def choose(n, r):
        return comb(n, r) if 0 <= r <= n else 0

    M = [
        factorial(k - j)
        * (v * choose(N - 2 * j, k - 2 * j) + w * choose(N - 2 * j + 1, k - 2 * j + 1))
        for j, (v, w) in enumerate(zip(a, b, strict=True))
        if j <= k
    ]
    H = [
        sum((-1) ** (j - r) * comb(j, r) * M[j] for j in range(r, len(M)))
        for r in range(len(M))
    ]
    assert min(H) >= 0 and sum(H) == perm(N, k)
    return H


def premium(V, S, y, x, one, k):
    # Deterministic output machine for the decision alone and paired
    # with a one-kind / two-kind accounting bit. Repeated sites allowed.
    rows = sorted(set(S.values()), key=lambda z: (len(z), sorted(z)))
    rank = {v: rows.index(S[v]) for v in V}
    letters = sorted({(tuple(int(v in t) for t in rows), rank[v], v in one) for v in V})
    found = []
    for disclose in (False, True):
        states = [(0, rank[y], True)]
        index = {states[0]: 0}
        D = []
        for u, i, m in states:
            delta = []
            for g, r, b in letters:
                q = min(k, u + g[i])
                t = (q, r if q < k else 0, b and m if disclose else True)
                if t not in index:
                    index[t] = len(states)
                    states.append(t)
                delta.append(index[t])
            D.append(delta)
        C = [(h >= k, m) for h, _, m in states]
        log = [len(set(C))]
        while True:
            keys = {}
            R = [
                keys.setdefault((y, tuple(C[j] for j in d)), len(keys))
                for y, d in zip(C, D, strict=True)
            ]
            if len(keys) == log[-1]:
                break
            log.append(len(keys))
            C = R
        assert (
            log[-1]
            == len(states)
            == 1 + k * len(rows) + disclose * len({rank[v] for v in one})
        )
        found.append(log)
    assert x in rows[rank[y]]
    return found
