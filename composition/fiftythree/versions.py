"""Complete equality-distance census of count-preserving redistributions."""

from collections import Counter, defaultdict, deque
from itertools import combinations, permutations

from ._versions import allrows, prices
from .common import old


def relations(K):
    return sum(1 << j for j, (u, v) in enumerate(combinations(K, 2)) if u == v)


def summary(D):
    k = min(D.values())
    return [k, sorted(i for i, c in D.items() if c == k)]


def distances(K):
    # Minimum number of interchanges with respect to the named word.
    q = deque([K])
    seen = {K: 0}
    while q:
        T = q.popleft()
        for a, b in combinations(range(len(T)), 2):
            V = list(T)
            V[a], V[b] = V[b], V[a]
            W = tuple(V)
            if W not in seen:
                seen[W] = seen[T] + 1
                q.append(W)
    return seen


def inspect(job, control):
    K, R = job
    evaluate = prices(K, R)
    D = distances(K)
    assert set(D) == set(permutations(K))
    oldkey, G, swaps = control
    assert list(K) == oldkey and G == list(map(summary, evaluate(K)))
    items = []
    by = defaultdict(list)
    for word, h in sorted(D.items()):
        eq = relations(word)
        x = (relations(K) ^ eq).bit_count()
        rec = list(map(summary, evaluate(word)))
        items.append([word, x, h, rec])
        by[eq].append(rec)
    full = {k: (x, r) for k, x, h, r in items}
    for a, b, r, v in swaps:
        V = list(K)
        V[a], V[b] = V[b], V[a]
        assert full[tuple(V)] == (r, v)
    changes = []
    for cap in range(2):
        baseline = set(G[cap][1])
        for kind in ("different", "disjoint", "bill", "lost", "gain"):

            def keep(U, cap=cap, kind=kind, baseline=baseline):
                z, s = U[-1][cap]
                return {
                    "different": set(s) != baseline,
                    "disjoint": baseline.isdisjoint(s),
                    "bill": z != G[cap][0],
                    "lost": z > G[cap][0],
                    "gain": z < G[cap][0],
                }[kind]

            L = [t for t in items if keep(t)]
            score = Counter((x, h) for w, x, h, r in L)
            if not L:
                changes.append([cap + 3, kind, 0])
                continue
            first = min(L, key=lambda t: (t[1], t[2], t[0]))
            second = min(L, key=lambda t: (t[2], t[1], t[0]))
            changes.append(
                [cap + 3, kind, len(L), first[:3], second[:3], sorted(score.items())]
            )
    hidden = []
    for cap in range(2):
        changed = forced = cost = 0
        for lists in by.values():
            choices = [set(t[cap][1]) for t in lists]
            changed += int(any(s != choices[0] for s in choices))
            forced += int(not set.intersection(*choices))
            cost += int(len({t[cap][0] for t in lists}) > 1)
        hidden.append([cap + 3, changed, forced, cost])
    return {
        "word": K,
        "stability": stability(items),
        "classes": len(by),
        "hidden": hidden,
        "changes": changes,
        "all": items,
    }


def run(times, inputs):
    z = [
        inspect(job, control)
        for job, control in zip(allrows(), old("versions"), strict=True)
    ]
    assert z[0] == z[1] == z[2]
    return {"indices": [0, 0, 0, 1], "panels": [z[0], z[3]]}


def stability(rows):
    # Every named baseline, using the same acquisition tariffs.
    out = []
    X = [(W, relations(W), [set(g) for z, g in d]) for W, c, h, d in rows]
    for cap in (0, 1):
        for disjoint in (False, True):
            stats = Counter()
            for word, E, G in X:
                choices = []
                for T, M, U in X:
                    diff = G[cap].isdisjoint(U[cap]) if disjoint else G[cap] != U[cap]
                    if diff:
                        choices.append(
                            (
                                (M ^ E).bit_count(),
                                sum(a != b for a, b in zip(T, word)) == 2,
                            )
                        )
                nearest = min(q for q, _ in choices)
                swap = min((q for q, w in choices if w), default=-1)
                stats[nearest, swap] += 1
            out.append([cap + 3, disjoint, sorted(stats.items())])
    return out
