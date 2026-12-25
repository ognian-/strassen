"""Complete physical priority closures and their continuation classes."""

from collections import Counter
from math import comb

from ._priority import assemble, execute, prefixes

M = 54
ALL = (1 << M) - 1


def text():
    G, B, _, _, _, K, _ = assemble()
    data = [list(map(len, B)), [12, [u[0] for u in B[12]].index(9)]]
    for b in B:
        for c in B:
            data.append(
                [sum(1 << j for j, t in enumerate(c) if t == v or t in G[v]) for v in b]
            )
    data.extend([p.index(j) for j in range(len(B))] for p in K)
    return "".join(" ".join(map(str, row)) + "\n" for row in data)


def first(mask):
    assert mask
    return (mask & -mask).bit_length() - 1


def features(rows, n):
    stable = [a | (b << M) for h, u, v, a, b, *r in rows]
    return [sum(1 << i for i, t in enumerate(stable) if t >> j & 1) for j in range(n)]


def reach(C, E):
    # Shortest words of priority additions, starting with no orders.
    D = {E: ()}
    q = [E]
    hist = Counter()
    for u in q:
        hist[len(D[u])] += 1
        for i, k in enumerate(C):
            v = u & k
            if v not in D:
                q.append(v)
                D[v] = D[u] + (i,)
    return D, sorted(hist.items())


def study(log, n):
    rows = [r for r in log if r[0] >= 0]
    C = features(rows, n)
    empty = (1 << len(rows)) - 1
    assert len({tuple(a[3:5]) for a in rows}) == len(rows)
    states, hist = reach(C, empty)
    assert states.keys() and set(map(first, states)) == set(range(len(rows)))
    irredundant = list(map(sum, zip(*(r[5:] for r in rows), strict=True)))
    assert all(len(states[k]) <= 4 for k in states)
    # Check that every archived generating family selects its own class.
    for i, (_, a, b, u, v, *counts) in enumerate(rows):
        m = a | (b << M)
        d = empty
        for j, k in enumerate(C):
            if m >> j & 1:
                d &= k
        assert first(d) == i and counts[m.bit_count()] > 0
        assert u == 0 or v == 0 or u == v
    # A spectrum by exact number of distinct order labels, unrestricted.
    bits = n + 1
    S = {empty: 1}
    for c in C:
        Q = S.copy()
        for u, a in S.items():
            Q[u & c] = Q.get(u & c, 0) + (a << bits)
        S = Q
    assert set(S) == set(states)
    out = Counter()
    for u, v in S.items():
        out[first(u)] += v
    assert sum(out.values()) == sum(comb(n, k) << (bits * k) for k in range(n + 1))
    spectra = []
    for k in range(1, 10):
        H = Counter()
        for u, z in out.items():
            value = (z >> (bits * k)) & ((1 << bits) - 1)
            if value:
                H[u] = value
        assert sum(H.values()) == comb(n, k)
        spectra.append(
            [k, len(H), len({rows[j][0] for j in H}), sum(H.values()), H[len(rows) - 1]]
        )
    edge = sorted(Counter(rows[first(z)][0] for z in states if z != empty).items())
    sizes = Counter(first(z) for z in states)
    # Same closed graph now. A single additional order can still split.
    groups = {}
    example = None
    for z, b in states.items():
        i = first(z)
        for t in groups.setdefault(i, []):
            for j, c in enumerate(C):
                v, w = first(z & c), first(t & c)
                if rows[v][0] != rows[w][0]:
                    key = (len(b) + len(states[t]), b, states[t], j, i, v, w)
                    if example is None or key < example:
                        example = key
        groups[i].append(z)
    assert example
    return {
        "passes": [v for v in log if v[0] < 0],
        "minimal": irredundant,
        "graphs": len(rows) - 1,
        "counts": len(edge),
        "alphabet": len(set(C)),
        "states": hist,
        "sizes": sorted(Counter(sizes.values()).items()),
        "spectra": spectra,
        "split": example,
    }, rows


def mark_test(rows):
    _, _, _, _, P, K, sig = assemble()
    C = features(rows, 108)
    E = (1 << len(rows)) - 1
    top = sum(1 << j for j, p in enumerate(K) if p[-1] == 12)
    assert all(
        (p.index(19) < min(p.index(0), p.index(26))) == bool(top >> s & 1)
        for p, s in zip(P, sig, strict=True)
    )
    assert all(t[3] == t[4] or (t[3] | t[4]) & ~top == 0 for t in rows)
    # Close all triples in parallel. Compare physical graphs by index.
    D = {(E, E, True): ()}
    q = list(D)
    changed = set()
    counts = Counter()
    for a, b, yes in q:
        if a != E:
            i, j, k = map(first, (a, b, a & b))
            h, u, v = [rows[x][0] for x in (i, j, k)]
            assert (h - u, h - v) == ((12, 42) if yes else (0, 0))
            if yes:
                changed.add((i, j, k))
            else:
                assert i == j == k
            counts[yes] += 1
        for s in range(M):
            z = (a & C[s], b & C[s + M], yes and bool(top >> s & 1))
            if z not in D:
                D[z] = D[a, b, yes] + (s,)
                q.append(z)
    assert sum(counts.values()) == 821
    compact = sorted(changed)
    # A current graph plus a nonempty set of paths determines the
    # correction, even at unbounded horizon.
    assert len({i for i, j, k in compact}) == len(compact)
    return {
        "special": top,
        "orders": sum(top >> h & 1 for h in sig),
        "profiles": [counts[False], counts[True]],
        "triples": compact,
    }


def run(times, inputs):
    z = text()
    plain, _A = study(execute("orders", z, "1"), 54)
    marked, B = study(execute("orders", z, "2"), 108)
    change = mark_test(B)
    assert plain["graphs"] + 2 * len(change["triples"]) == marked["graphs"]
    return {
        "plain": plain,
        "marked": marked,
        "mark": change,
        "paths": prefixes(),
        "classes": B,
    }
