"""Joins of lifts along all walks on the five-input associahedron."""

from collections import Counter, defaultdict, deque
from itertools import combinations, product


def trees(i, j):
    if i + 1 == j:
        yield ()
    for k in range(i + 1, j):
        for a, b in product(trees(i, k), trees(k, j)):
            yield a + b + ((i, k, j),)


def label(tree, x, n):
    values = []
    bits = []
    for i, k, j in tree:
        a, b = sum(x[i:k]) % n, sum(x[k:j]) % n
        t = (a + b) % n
        values.append(min(t, n - t))
        if 2 * a % n == 0 or 2 * b % n == 0:
            left = next((v for v in x[i:k] if 2 * v % n), 0)
            r = next((v for v in x[k:j] if 2 * v % n), 0)
            if left and r:
                bits.append((2 * left > n) ^ (2 * r > n))
    return tuple(values), tuple(bits)


def blocks(labels):
    out = defaultdict(int)
    for i, y in enumerate(labels):
        out[y] |= 1 << i
    return tuple(sorted(out.values()))


def walk(parts, adj, allowed):
    # With start fibre F, direct transport to j is sat_j(F).
    states = failures = starts = 0
    first = None
    for i in allowed:
        for F in parts[i]:
            starts += 1
            q = deque([((i,), F)])
            seen = {(i, F)}
            while q:
                path, S = q.popleft()
                v = path[-1]
                states += 1
                direct = sum(B for B in parts[v] if B & F)
                if S != direct:
                    failures += 1
                    if first is None or len(path) < len(first[0]):
                        first = [path, F, S, direct]
                for w in adj[v]:
                    if w not in allowed:
                        continue
                    T = sum(B for B in parts[w] if B & S)
                    if (w, T) not in seen:
                        seen.add((w, T))
                        q.append((path + (w,), T))
    return starts, states, failures, first


def prefix_graph(n=6, width=4):
    """Keep all prefix orbits. Check every additional interval menu."""
    edges = list(combinations(range(width), 2))

    def orbit(v):
        return min(v % n, -v % n)

    data = []
    for s in product(range(n), repeat=width):
        if s > tuple(-u % n for u in s):
            continue
        data.append((tuple(map(orbit, s)), tuple(orbit(s[i] - s[j]) for i, j in edges)))

    counts = Counter()
    for menu in range(1 << len(edges)):
        seen = Counter(
            (p, tuple(v for k, v in enumerate(d) if menu >> k & 1)) for p, d in data
        )
        for (p, _), size in seen.items():
            active = {i for i, v in enumerate(p) if 2 * v % n}
            parts = [{i} for i in active]
            for k, (i, j) in enumerate(edges):
                if not menu >> k & 1 or i not in active or j not in active:
                    continue
                a, b = (next(c for c in parts if x in c) for x in (i, j))
                if a != b:
                    a.update(b)
                    parts.remove(b)
            assert size == 1 << max(0, len(parts) - 1)
            counts[len(parts), size] += 1
    return {
        "modulus": n,
        "prefixes": width,
        "menus": 1 << len(edges),
        "fibres": [[*k, v] for k, v in sorted(counts.items())],
    }


def run(times, inputs, n=7):
    assert n == 7  # The fixed sign menus below use the original odd-order example.
    T = list(trees(0, 5))
    intervals = [{(i, j) for i, k, j in t[:-1]} for t in T]
    vertices = tuple(range(len(T)))
    adj = [[j for j in vertices if len(u ^ intervals[j]) == 2] for u in intervals]
    faces = [
        tuple(j for j in vertices if e in intervals[j])
        for e in sorted(set.union(*intervals))
    ]
    assert (
        len(T) == 14
        and all(len(a) == 3 for a in adj)
        and Counter(map(len, faces)) == {4: 3, 5: 6}
    )
    boundary = defaultdict(list)
    for x in product(range(n), repeat=5):
        if x > tuple(-i % n for i in x):
            continue
        boundary[tuple(min(i, n - i) for i in (*x, sum(x) % n))].append(x)
    cost = Counter()
    observations = Counter()
    pair_masks = list(combinations(range(5), 2))
    hits = set()
    widths = Counter()
    first = {}
    for b, X in boundary.items():
        P = []
        F = []
        fixed = [tuple((2 * v > n) for v in x if v)[1:] for x in X]
        assert len(set(fixed)) == len(X)
        for t in T:
            r = [label(t, x, n) for x in X]
            assert len(set(r)) == len(X)
            P.append(blocks([a for a, _ in r]))
            F.append(blocks([(a, z[:1]) for (a, _), z in zip(r, fixed)]))
            sizes = Counter(a for a, _ in r)
            for a, bits in r:
                assert sizes[a] == 1 << len(bits)
                cost[len(bits)] += 1
        # A bracketing-independent set of pair signs must separate every
        # collision. Absent pairs have constant value on each boundary.
        words = [
            sum(
                1 << j
                for j, (k, left) in enumerate(pair_masks)
                if x[k] and x[left] and (2 * x[k] > n) != (2 * x[left] > n)
            )
            for x in X
        ]
        local = {
            words[j] ^ words[k]
            for classes in P
            for block in classes
            for j, k in combinations([q for q in range(len(X)) if block >> q & 1], 2)
        }
        hits.update(local)
        widths[
            min(
                i
                for i in range(5)
                if any(
                    all(m & sum(1 << j for j in g) for m in local)
                    for g in combinations(range(10), i)
                )
            )
        ] += 1
        for name, part in [("fixed", F), ("plain", P)]:
            for region in [*faces, vertices]:
                key = name + str(len(region))
                if all(part[i] == part[region[0]] for i in region):
                    continue
                _starts, states, bad, w = walk(part, adj, region)
                assert bad and w
                observations[key] += 1
                observations[key + "-states"] += states
                observations[key + "-bad"] += bad
                if key not in first:
                    first[key] = [b, X, region, w]
    fixed_best = next(
        g
        for i in range(11)
        for g in combinations(range(10), i)
        if all(m & sum(1 << j for j in g) for m in hits)
    )
    return {
        "prefix_graph": prefix_graph(),
        "fixed": [pair_masks[i] for i in fixed_best],
        "local": sorted(widths.items()),
        "trees": T,
        "faces": faces,
        "orbits": sum(map(len, boundary.values())),
        "boundaries": len(boundary),
        "bits": sorted(cost.items()),
        "walks": observations,
        "witness": first,
    }
