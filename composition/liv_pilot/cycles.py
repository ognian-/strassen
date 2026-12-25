"""Integral product cycles, their Laurent deformation and actual edge actions."""

from collections import Counter
from itertools import product
from math import comb, factorial, lcm, prod

from .. import planar_pilot as planar


def terms(pairs):
    """Mask, sign and q-degree. Labels are zero-based. The first is even."""
    for choice in product((0, 1), repeat=len(pairs)):
        labels = [e[i] for i, e in zip(choice, pairs)]
        yield sum(1 << v for v in labels), (-1) ** sum(labels), choice.count(0)


def products(pairs):
    return {s: sign for s, sign, _ in terms(pairs)}


def lower(coeff):
    out = Counter()
    for s, value in coeff.items():
        t = s
        while t:
            out[s ^ (t & -t)] += value
            t &= t - 1
    return {s: v for s, v in out.items() if v}


def permute(coeff, i, j):
    def exchange(s):
        return s ^ (1 << i) ^ (1 << j) if ((s >> i) ^ (s >> j)) & 1 else s

    return {exchange(s): v for s, v in coeff.items()}


def elementary(matrix, p):
    """Count p-valuations by unit elimination, retaining one more digit than needed."""
    n = len(matrix)
    modulus = p
    while modulus <= n + 1:
        modulus *= p
    # In fact p^(v+1) suffices when v is the largest valuation.
    a = [[x % modulus for x in r] for r in matrix]
    levels = []
    level = 0
    while a:
        pivot = next(
            ((i, j) for i, r in enumerate(a) for j, x in enumerate(r) if x % p), None
        )
        if pivot is None:
            if modulus == p:
                raise ArithmeticError("insufficient precision or singular")
            modulus //= p
            level += 1
            a = [[x // p for x in r] for r in a]
            continue
        i, j = pivot
        b = a.pop(i)
        inv = pow(b.pop(j), -1, modulus)
        for k, r in enumerate(a):
            f = r.pop(j) * inv % modulus
            if f:
                a[k] = [(x - f * y) % modulus for x, y in zip(r, b)]
        levels.append(level)
    return levels


def invariants(matrix):
    factors = [1] * len(matrix)
    for p in (2, 3, 5, 7):
        factors = [a * p**e for a, e in zip(factors, elementary(matrix, p))]
    # A separate exact determinant rules out omitted primes.
    assert prod(factors) == abs(planar.bareiss(matrix))
    return dict(Counter(factors))


def products_at_t(pairs, t):
    """Represent q^d in Z[q]/(q^2-tq+1) by its two coefficients."""
    powers = [(1, 0)]
    for _ in pairs:
        a, b = powers[-1]
        powers.append((-b, a + t * b))
    return {
        s: (sign * powers[d][0], sign * powers[d][1]) for s, sign, d in terms(pairs)
    }


def carrier(p=6):
    """Check all product pairings, including every coefficient of each Laurent product."""
    diagrams = [planar.matching(planar.dyck(t)) for t in planar.trees(p)]
    pairs = [tuple((i, j) for i, j in enumerate(m) if i < j) for m in diagrams]
    cycles = [products(path) for path in pairs]
    full = (1 << (2 * p)) - 1
    lead = [sum(1 << i for i, _ in path) for path in pairs]

    # Smaller labels are more significant in the lexicographic monomial order.
    def key(s):
        return tuple((s >> i) & 1 for i in range(2 * p))

    assert len(set(lead)) == len(pairs) == comb(2 * p, p) // (p + 1)
    for s, z in zip(lead, cycles):
        assert not lower(z) and max(z, key=key) == s and abs(z[s]) == 1
    laurent = [{s: (sign, d) for s, sign, d in terms(path)} for path in pairs]
    counts = planar.loop_rows(p)
    gram = [[2**e for e in row] for row in counts]
    for i, a in enumerate(laurent):
        for j, b in enumerate(laurent):
            ell = counts[i][j]
            expected = {ell - 2 * k: comb(ell, k) for k in range(ell + 1)}
            coeff = Counter()
            for s, (x, d) in a.items():
                if full ^ s in b:
                    y, f = b[full ^ s]
                    coeff[d - f] += (-1) ** p * x * y
            assert dict(coeff) == expected
            assert (
                sum(v * cycles[j].get(u, 0) for u, v in cycles[i].items()) == gram[i][j]
            )
    # Check descent to the extra hyperbolic plane without dividing by the discriminant.
    for t in (-2, 1, 2):
        descended = [products_at_t(path, t) for path in pairs]
        for i, a in enumerate(descended):
            for j, b in enumerate(descended):
                value = 0
                for s, (x, y) in a.items():
                    r, v = b.get(full ^ s, (0, 0))
                    value += x * (r + t * v) + y * v
                assert value == (-1) ** p * t ** counts[i][j]

    # Reorient by the matching permutations between the even and odd labels.
    sign = [(-1) ** (p - e) for e in counts[0]]
    negative = [[(-2) ** e for e in row] for row in counts]
    assert all(
        negative[i][j] == (-1) ** p * sign[i] * sign[j] * x
        for i, row in enumerate(gram)
        for j, x in enumerate(row)
    )
    derivative = planar.centered(counts)
    centered = planar.centered(negative)
    assert all(
        (x + 3 * y) % 9 == 0 for r, s in zip(centered, derivative) for x, y in zip(r, s)
    )
    smith = invariants(gram)
    predicted = Counter()
    for h in range(1, p + 1):
        predicted[lcm(*range(1, h + 2))] += planar.bounded(p, h) - planar.bounded(
            p, h - 1
        )
    assert smith == predicted
    jet = invariants(derivative)
    assert jet == planar.smith(p)
    result = {
        "pairs": p,
        "states": len(cycles),
        "entries": len(cycles) ** 2,
        "loops": Counter(v for row in counts for v in row),
        "primitive": smith,
        "derivative": jet,
    }
    if p == 6:
        result.update(actions(diagrams, cycles, counts))
    return result


def distances(n, edges):
    adj = [set() for _ in range(n)]
    for i, j in edges:
        adj[i].add(j)
        adj[j].add(i)
    for i in range(n):
        d = {i: 0}
        queue = [i]
        for j in queue:
            for k in adj[j] - d.keys():
                d[k] = d[j] + 1
                queue.append(k)
        assert len(d) == n
        yield [d[j] for j in range(n)]


def actions(diagrams, cycles, counts):
    n = len(diagrams[0])

    def named(v):
        return tuple(sorted(v.items()))

    index = {named(z): i for i, z in enumerate(cycles)}
    links = set()
    forward = [[] for _ in diagrams]
    for i, z in enumerate(cycles):
        for j in range(n - 1):
            s = permute(z, j, j + 1)
            diff = {
                u: z.get(u, 0) - s.get(u, 0)
                for u in z.keys() | s.keys()
                if z.get(u) != s.get(u)
            }
            if diagrams[i][j] == j + 1:
                assert diff == {u: 2 * v for u, v in z.items()}
            else:
                k = index[named(diff)]
                if j != n // 2 - 1:
                    links.add(tuple(sorted((i, k))))
                    forward[i].append((j, k))
    edges = planar.edges(n // 2)
    assert links == edges["shared"] | edges["tl_only"]
    dihedral = {}
    for i, m in enumerate(diagrams):
        d = set()
        for direction in (1, -1):
            for c in range(n):
                transformed = [0] * n
                for u, v in enumerate(m):
                    transformed[(direction * u + c) % n] = (direction * v + c) % n
                d.add(tuple(transformed))
        dihedral[i] = d
    p = n // 2
    unit = set()
    for i, a in enumerate(diagrams):
        for j, b in enumerate(diagrams[:i]):
            if counts[i][j] == p - 1:
                moved = [k for k in range(0, n, 2) if a[k] != b[k]]
                assert len(moved) == 2 and permute(cycles[i], *moved) == cycles[j]
                unit.add((j, i))
    for row, r in zip(distances(len(cycles), unit), counts):
        assert row == [p - e for e in r]
    tl = list(distances(len(cycles), links))
    # Left/right multiplication may decrease, but never increase, propagation.
    height = [sum(x >= p for x in m[:p]) for m in diagrams]
    paths = []
    for i in range(len(diagrams)):
        path = {i: ()}
        todo = [i]
        for j in todo:
            for gate, k in forward[j]:
                if k not in path:
                    path[k] = path[j] + (gate,)
                    todo.append(k)
        assert set(path) == {j for j, h in enumerate(height) if h <= height[i]}
        paths.append(path)
    data = {}
    for group, E in edges.items():
        common = rigid = 0
        prices = Counter()
        excess = Counter()
        directed = Counter()
        witnesses = {}
        for i, j in sorted(E):
            price = p - counts[i][j]
            prices[price] += 1
            excess[tl[i][j] - price] += 1
            for u, v in ((i, j), (j, i)):
                word = paths[u].get(v)
                label = (
                    "blocked"
                    if word is None
                    else "exact"
                    if len(word) == price
                    else "detour"
                )
                directed[label] += 1
                witnesses.setdefault(
                    label,
                    {
                        "pair": [u, v],
                        "crossing": [height[u], height[v]],
                        "lower": price,
                        "path": word,
                    },
                )
            common += diagrams[j] in dihedral[i]
            rigid += all(
                counts[i][k] == counts[j][k]
                for k in range(len(cycles))
                if k not in (i, j)
            )
        data[group] = {
            "edges": len(E),
            "swaps": prices,
            "tl_excess": excess,
            "dihedral": common,
            "isolated_swap": rigid,
            "directed": directed,
            "witnesses": witnesses,
        }
    return {"edges": data, "unit_edges": len(unit), "reachable": sum(map(len, paths))}


def moments():
    diag = [factorial(i) for i in range(37)]

    def val(x, p):
        n = 0
        while x % p == 0:
            x //= p
            n += 1
        return n

    index = prod(diag)
    return {
        "places": 37,
        "decimal_digits": len(str(index)),
        "largest": diag[-1],
        "valuations": {p: val(index, p) for p in (2, 3, 5, 7)},
    }


def rotations(tree, start=0):
    """Orient ((a,b),c) to (a,(b,c)), keeping the printed chord positions."""
    if not tree:
        return
    left, right = tree
    if left:
        a, b = left
        yield (a, (b, right)), start, len(planar.dyck(a)) // 2
    for changed, i, k in rotations(left, start + 1):
        yield (changed, right), i, k
    for changed, i, k in rotations(right, start + 2 + len(planar.dyck(left))):
        yield (left, changed), i, k


def sweep(m, gates):
    a = list(m)
    for i in gates:
        u, v = a[i], a[i + 1]
        assert u != i + 1
        a[u], a[v] = v, u
        a[i], a[i + 1] = i + 1, i
    return tuple(a)


def sweep_counts(p):
    hist = Counter()
    seen = set()
    index = {t: i for i, t in enumerate(planar.trees(p))}
    for tree, i in index.items():
        src = planar.matching(planar.dyck(tree))
        for target, start, k in rotations(tree):
            dst = planar.matching(planar.dyck(target))
            interior = range(start + 1, start + 2 * k + 3)
            forward = [j - 1 for j in interior if src[j] > j]
            backward = [j - 1 for j in reversed(interior) if src[j] < j]
            assert len(forward) == len(backward) == k + 1 == p - planar.loops(src, dst)
            assert p - 1 not in forward or p - 1 not in backward
            assert sweep(src, forward) == dst and sweep(dst, backward) == src
            seen.add(tuple(sorted([i, index[target]])))
            hist[k + 1] += 1
    edges = planar.edges(p)
    assert seen == edges["shared"] | edges["rotation_only"]
    assert hist[1] == len(edges["shared"])
    assert hist == {
        k + 1: comb(2 * k, k) // (k + 1) * comb(2 * (p - k - 1), p - k - 2)
        for k in range(p - 1)
    }
    return hist


def run():
    return {
        "sizes": [carrier(p) for p in range(2, 7)],
        "consecutive": moments(),
        "rotations": {p: sweep_counts(p) for p in range(2, 10)},
    }
