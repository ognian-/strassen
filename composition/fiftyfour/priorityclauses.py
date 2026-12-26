"""Positive clauses for all edges, simultaneously over all marked priority sets."""

from collections import Counter
from functools import lru_cache, reduce
from itertools import combinations, product

from ..fiftythree._priority import assemble, prefixes

TRUE = ()
FALSE = (0,)


def minimal(clauses):
    out = []
    for q in sorted(clauses, key=lambda a: (a.bit_count(), a)):
        if not any((t & q) == t for t in out):
            out.append(q)
    return tuple(out)


@lru_cache(maxsize=120000)
def either(a, b):
    if not a or not b:
        return TRUE
    if a == b or a == FALSE:
        return b
    if b == FALSE:
        return a
    return minimal({x | y for x in a for y in b})


@lru_cache(maxsize=120000)
def both(a, b):
    if not a or a == b:
        return b
    if not b:
        return a
    if a == FALSE or b == FALSE:
        return FALSE
    return minimal(set(a) | set(b))


def flags():
    _, blocks, *_ = assemble()
    mid = [u[0] for u in blocks[13]]
    raw = prefixes()
    assert [s for s, p in raw] == [1, 9]
    for s, paths in raw:
        assert sorted(p[1] for p in paths) == blocks[13]
        assert all(
            p[0][0] == s and p[0] in blocks[12] and p[2] == paths[0][2] for p in paths
        )
    assert raw[0][1][0][2] == raw[1][1][0][2] in blocks[14]
    # (1,) reduces to (), and (m,1) reduces to (m,).
    return (
        [(), (9,)]
        + [(m,) for m in mid]
        + [(m, 9) for m in mid]
        + [(s, m) for s, _ in raw for m in mid]
    )


def ties(u, t):
    return (*[u[0] != m for m in t], u[0])


def predicates(marks, blocks, orders):
    n = len(marks)
    z = range(len(blocks))
    positions = [[p.index(i) for i in z] for p in orders]
    rows = [((1 << n) - 1) << (k * n) for k in range(len(orders))]
    tri = {
        (i, j, h): (
            sum(
                mask
                for mask, p in zip(rows, positions, strict=True)
                if max(p[i], p[j]) < p[h]
            ),
        )
        for i, j, h in product(z, repeat=3)
    }
    less = {}
    repeat = sum(1 << (k * n) for k in range(len(orders)))
    for g in blocks:
        for a, b in combinations(g, 2):
            assert a[0] != b[0]
            m = sum(1 << j for j, t in enumerate(marks) if ties(a, t) < ties(b, t))
            less[a, b] = repeat * m
            less[b, a] = repeat * (((1 << n) - 1) ^ m)
    return tri, less


def fixed(step):
    changes = []
    while n := step():
        changes.append(n)
    return changes


def solve(marks):
    G, B, _, _, _, K, _ = assemble()
    higher, less = predicates(marks, B, K)
    z = range(len(B))
    touch = {
        (a, j): TRUE if any(b in G[a] for b in B[j]) else FALSE for a in G for j in z
    }
    word = {
        (i, j): reduce(either, (touch[a, j] for a in B[i]))
        for i, j in product(z, repeat=2)
    }

    def groups():
        changed = 0
        for i, j in combinations(z, 2):
            q = word[i, j]
            if q == TRUE:
                continue
            for h in z:
                if h != i and h != j:
                    q = either(q, both(higher[i, j, h], both(word[i, h], word[j, h])))
            changed += word[i, j] != q
            word[i, j] = word[j, i] = q
        return changed

    def contacts():
        changed = 0
        for i, j in product(z, repeat=2):
            if i == j:
                continue
            for a in B[i]:
                q = touch[a, j]
                if q == TRUE:
                    continue
                for h in z:
                    if h != i and h != j:
                        q = either(
                            q, both(higher[i, j, h], both(touch[a, h], word[j, h]))
                        )
                for b in B[i]:
                    if a != b:
                        # Both comparisons must hold in the SAME selected order.
                        q = either(
                            q, both(touch[b, j], (higher[j, j, i][0] & less[a, b],))
                        )
                changed += q != touch[a, j]
                touch[a, j] = q
        return changed

    first = fixed(groups)
    second = fixed(contacts)
    passes = Counter()
    all_pairs = []
    for i, j in combinations(z, 2):
        pairs = list(product(B[i], B[j]))
        edge = {}
        for a, b in pairs:
            q = TRUE if b in G[a] else FALSE
            if q == FALSE:
                for h in z:
                    if h != i and h != j:
                        q = either(
                            q, both(higher[i, j, h], both(touch[a, h], touch[b, h]))
                        )
            edge[a, b] = q

        def extend(i=i, j=j, edge=edge, pairs=pairs):
            changed = 0
            for a, b in pairs:
                q = edge[a, b]
                if q == TRUE:
                    continue
                for c in B[i]:
                    if a != c:
                        q = either(
                            q, both(edge[c, b], (higher[j, j, i][0] & less[a, c],))
                        )
                for c in B[j]:
                    if b != c:
                        q = either(
                            q, both(edge[a, c], (higher[i, i, j][0] & less[b, c],))
                        )
                changed += q != edge[a, b]
                edge[a, b] = q
            return changed

        passes[len(fixed(extend))] += 1
        all_pairs.extend(edge.values())
    either.cache_clear()
    both.cache_clear()
    return all_pairs, [first, second, sorted(passes.items())]


def pack(mask, width, num):
    parts = Counter()
    for j in range(num):
        q = mask & ((1 << width) - 1)
        if q:
            parts[q] += 1 << j
        mask >>= width
    assert mask == 0
    return list(parts.items())


def expand(parts, width):
    return sum(
        value << (width * j)
        for value, rows in parts
        for j in range(rows.bit_length())
        if rows >> j & 1
    )


def run(times, inputs):
    marks = flags()
    edges, sweeps = solve(marks)
    funcs = sorted(set(edges))
    clauses = sorted({c for f in funcs for c in f})
    labels = {x: j for j, x in enumerate(clauses)}
    names = {f: j for j, f in enumerate(funcs)}
    orders = len(assemble()[5])
    coded = [pack(q, len(marks), orders) for q in clauses]
    assert [expand(p, len(marks)) for p in coded] == clauses
    return {
        "marks": marks,
        "orders": orders,
        "sweeps": sweeps,
        "parts": coded,
        "functions": [[labels[c] for c in f] for f in funcs],
        "pairs": [names[f] for f in edges],
        "totals": [len(edges), len(funcs), len(clauses), sum(map(len, funcs))],
        "sizes": sorted(Counter(map(len, funcs)).items()),
    }
