"""Exact point, path and population observations on the supplied cyclic grids."""

from collections import Counter, defaultdict
from itertools import combinations, product
from math import gcd, lcm

from .calendar import Clock


def relative(N, x, y):
    """Use known orders only on the verifier side of the experiment."""
    a, b = gcd(N, x), gcd(N, y)
    m, n = N // a, N // b
    g = gcd(m, n)
    if g == 1:
        return 0
    return ((y // b) * pow(x // a, -1, g)) % g


def matching_rank(pairs):
    """Rank of the two marginal maps by a forest on feasible sign pairs."""
    edges = [((0, a), (1, b)) for a, b in pairs]
    vertices = {v for e in edges for v in e}
    component = {v: v for v in vertices}
    for a, b in edges:
        u, v = component[a], component[b]
        if u != v:
            component = {x: u if y == v else y for x, y in component.items()}
    return len(vertices) - len(set(component.values()))


def boundary_panel(clock):
    """Compare actual unit orbits with the responses of every unmarked path."""
    N, d = clock.size, clock.orders
    points = range(N)
    sizes = Counter(d)
    units = [u for u in points if d[u] == N]
    directed = {}
    groups = defaultdict(lambda: defaultdict(set))
    profiles = defaultdict(set)
    for x, y in product(points, repeat=2):
        m, n = d[x], d[y]
        minus, plus = d[(x - y) % N], d[(x + y) % N]
        profiles[m, n].add((minus, plus))
        # Every coefficient for composing one more radial gate. The sign
        # change on the endpoint is covered separately by (x, -y).
        profile = Counter((d[z], d[(x - z) % N], d[(z - y) % N]) for z in points)
        assert directed.setdefault((m, n, minus), profile) == profile

        k = relative(N, x, y)
        g = gcd(m, n)
        assert [i for i in range(g) if (i * (m // g) * x - (n // g) * y) % N == 0] == [
            k
        ]
        groups[m, n][k].add((x, y))

    tree = linear = full = losses = 0
    for (m, n), fibres in groups.items():
        assert len(fibres) == sizes[gcd(m, n)]
        for fibre in fibres.values():
            x, y = next(iter(fibre))
            assert {(x * u % N, y * u % N) for u in units} == fibre
        tree += len(profiles[m, n])
        linear += matching_rank(profiles[m, n])
        full += len(fibres)
        losses += len(fibres) > len(profiles[m, n])

    # The observer is now fixed to a point of each possible order, in turn.
    marked = {}
    for h in sorted(sizes):
        pin = d.index(h)
        stabilizer = [u for u in units if u * pin % N == pin]
        orbits = Counter()
        unseen = set(product(points, repeat=2))
        while unseen:
            x, y = unseen.pop()
            orbits[d[x], d[y]] += 1
            unseen.difference_update((x * u % N, y * u % N) for u in stabilizer)
        for (m, n), count in orbits.items():
            assert count * sizes[lcm(m, n, h)] == sizes[m] * sizes[n] * sizes[h]
        marked[h] = sum(orbits.values())
    assert marked[1] == full and marked[N] == N**2
    return {
        "layer_pairs": len(groups),
        "point_pairs": N**2,
        "directed_path_types": len(directed),
        "tree_types": tree,
        "tree_marginal_rank": linear,
        "unrestricted_types": full,
        "layer_pairs_merging_orbits_in_trees": losses,
        "types_by_fixed_observer_order": marked,
    }


def prime_panel(p):
    """Test the actual six comparisons against all rows of size at most two."""
    pairs = list(product(range(1, p), repeat=2))
    tree, loop, bounded = set(), set(), set()
    for x, y in pairs:
        t = ((x - y) % p == 0, (x + y) % p == 0)
        s = t + tuple(
            (2 * a + sign * b) % p == 0 for a, b in ((x, y), (y, x)) for sign in (-1, 1)
        )
        tree.add(t)
        loop.add(s)
        bounded.add(
            tuple((a * x + b * y) % p == 0 for a, b in product(range(-2, 3), repeat=2))
        )
    assert len(bounded) == len(loop)
    return [len(tree), len(loop), p - 1]


def primitive():
    """The six-slot reading of LVI, with common-unit coordinates retained."""
    signed = Counter()
    marginal = [Counter() for _ in range(3)]
    result = {}
    for bits in product(range(2), repeat=3):
        triple = tuple(pair[i] for pair, i in zip(((5, 25), (3, 9), (22, 4)), bits))
        key = tuple(relative(30, x, y) for x, y in combinations(triple, 2))
        closes = sum(triple) % 30 == 0
        assert result.setdefault(key, closes) == closes
        weight = (-1) ** sum(bits)
        signed[key] += weight
        for counts, k in zip(marginal, key):
            counts[k] += weight
    assert all(not any(c.values()) for c in marginal)
    return {
        "joint_types": len(result),
        "closing_keys": [list(key) for key in result if result[key]],
        "signed_reading": sum(signed[key] for key in result if result[key]),
    }


def mixed_population():
    # Supply the same x on every record. The two positive tables have different
    # joints even though the row and column sums agree.
    d = Clock(35).orders
    panels = [
        [(d[(1 - y) % 35], d[(1 + y) % 35]) for y in ys] for ys in ((6, 2), (16, 27))
    ]
    assert all(
        Counter(a[j] for a in panels[0]) == Counter(a[j] for a in panels[1])
        for j in (0, 1)
    )
    profiles = {(d[(1 - y) % 35], d[(1 + y) % 35]) for y in range(35) if d[y] == 35}
    return {
        "populations": panels,
        "hits_on_both": [panel.count((7, 5)) for panel in panels],
        "tree_types": len(profiles),
        "marginal_rank": matching_rank(profiles),
    }


def closure_records():
    """The two exact five-edge records on the previously supplied K5."""
    d = Clock(210).orders
    rows = [[112, 147, z, 175, 40] for z in (156, 114)]
    layers = [[d[t] for t in row] for row in rows]
    assert layers[0] == layers[1] == [15, 10, 35, 6, 21]
    tests = [
        [(d[(x - y) % 210], d[(x + y) % 210]) for x, y in combinations(row, 2)]
        for row in rows
    ]
    assert tests[0] == tests[1]
    return {
        "grid": 210,
        "layers": layers[0],
        "points": rows,
        "all_ten_tree_answers": tests[0],
        "total_residues": [sum(row) % 210 for row in rows],
        "order_after_reuse": [d[(2 * row[1] + row[2]) % 210] for row in rows],
    }


def second_loop():
    """Every one-loop pair comparison misses a change in the 11-component."""
    N = 462
    rows = [[196, 357, 360, 385, 88], [196, 105, 234, 385, 88]]

    def order(v):
        return N // gcd(N, v)

    def tags(record):
        return [
            order(a * x + b * y)
            for x, y in combinations(record, 2)
            for a, b in product(range(-2, 3), repeat=2)
        ]

    layers = [[order(x) for x in row] for row in rows]
    assert layers[0] == layers[1] == [33, 22, 77, 6, 21]
    assert tags(rows[0]) == tags(rows[1])
    # Available comparisons a*x +/- y and a*y +/- x by at most two
    # doublings or a doubling followed by one extra addition.
    recovered = {}
    for p in (2, 3, 5, 7, 11):
        codes = {
            tuple(
                (a * x + sign * y) % p == 0
                for a in range(1, 5)
                for x, y in ((1, k), (k, 1))
                for sign in (-1, 1)
            )
            for k in range(1, p)
        }
        assert len(codes) == p - 1
        recovered[p] = len(codes)
    return {
        "grid": N,
        "layers": layers[0],
        "points": rows,
        "equal_order_tests": len(tags(rows[0])),
        "total_residues": [sum(row) % N for row in rows],
        "order_at_three_minus_one": [order(3 * row[0] - row[1]) for row in rows],
        "two_cycle_types_by_prime": recovered,
    }
