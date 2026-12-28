"""Independent finite tests of the cycle bound, with no numerical search for atoms."""

from collections import Counter
from itertools import combinations_with_replacement, permutations, product
from math import gcd

CHAINS = {
    5: (1, 2, 4, 5),
    7: (1, 2, 4, 6, 7),
    11: (1, 2, 3, 5, 10, 11),
    13: (1, 2, 3, 6, 12, 13),
    17: (1, 2, 4, 8, 16, 17),
    19: (1, 2, 3, 6, 9, 18, 19),
    23: (1, 2, 3, 5, 10, 20, 23),
}


def incidence_cycles(nodes, edges):
    """Count closing edges, retaining parallel incidences and isolated vertices."""
    colors = list(range(nodes))
    cost = 0
    for i, j in edges:
        a, b = colors[i], colors[j]
        if a == b:
            cost += 1
        else:
            colors = [a if k == b else k for k in colors]
    return cost


def chain_diagram(chain):
    # Point slot zero stores x. Every equality gets a fresh identity leaf.
    slots = {1: 0}
    zeroes = set()
    gates = []
    size = 1
    for w in chain[1:]:
        a, b = next((slots[u], slots[w - u]) for u in slots if w - u in slots)
        if a == b:
            gates.append((a, size, size + 1))
            zeroes.add(size)
            b = size + 1
            size += 2
        gates.append((a, b, size))
        slots[w] = size
        size += 1
    zeroes.add(size - 1)
    assert all(len(set(gate)) == 3 for gate in gates)
    return size, zeroes, gates


def chain_panel():
    results = {}
    for p, chain in CHAINS.items():
        size, zeroes, gates = chain_diagram(chain)
        cost = incidence_cycles(
            size + len(gates),
            ((size + row, x) for row, gate in enumerate(gates) for x in gate),
        )
        assert cost == (p - 2).bit_length() + 1
        truths = []
        for q in (2, 3, *CHAINS, 29, 31):
            # All continuations, once x is fixed, are forced by forward addition.
            good = 0
            for x in range(1, q):
                values = [x] + [0] * (size - 1)
                for a, b, c in gates:
                    values[c] = (values[a] + values[b]) % q
                good += all((v == 0) == (i in zeroes) for i, v in enumerate(values))
            assert good == (p - 1 if p == q else 0)
            if good:
                truths.append(q)
        results[p] = {
            "cycles": cost,
            "variables": size,
            "gates": len(gates),
            "hits": truths,
        }
    return results


def matching_panel():
    # Up to permuting columns, any support with a perfect matching contains
    # the diagonal. Include even the supports that exceed the gate arity.
    options = [(i, j) for i, j in product(range(4), repeat=2) if i != j]
    matchings = [
        sum(1 << options.index((i, j)) for i, j in enumerate(perm) if i != j)
        for perm in permutations(range(4))
    ]
    census = Counter()
    largest = {}
    for mask in range(1 << len(options)):
        count = sum(mask & m == m for m in matchings)
        if count % 2:
            # Contract the four matching edges. Parallel edges remain distinct.
            r = incidence_cycles(4, (e for j, e in enumerate(options) if mask >> j & 1))
            assert count <= (2 ** (r - 1) + 1 if r else 1)
            census[r] += 1
            largest[r] = max(largest.get(r, 0), count)
    return {
        "supports": 4096,
        "odd_by_cycles": dict(census),
        "largest_odd_by_cycles": largest,
    }


def kernel_forms(rows, p):
    """Solve Mx=0 modulo p, returning one linear form per column in free variables."""
    a = [[x % p for x in row] for row in rows]
    n = len(a[0])
    pivots = []
    for j in range(n):
        k = len(pivots)
        i = next((i for i in range(k, len(a)) if a[i][j]), None)
        if i is None:
            continue
        a[k], a[i] = a[i], a[k]
        factor = pow(a[k][j], -1, p)
        a[k] = [factor * v % p for v in a[k]]
        for i in range(len(a)):
            if i != k and a[i][j]:
                a[i] = [(v - a[i][j] * w) % p for v, w in zip(a[i], a[k])]
        pivots.append(j)
    free = [j for j in range(n) if j not in pivots]
    return [
        [(-a[pivots.index(i)][j]) % p if i in pivots else int(i == j) for j in free]
        for i in range(n)
    ]


def primary_panel(p):
    # x+y=z, x+z=w, y+z=v on the primary clock of height two.
    N = p**2
    orders = [N // gcd(N, j) for j in range(N)]
    actual = {
        tuple(orders[t % N] for t in (x, y, x + y, 2 * x + y, x + 2 * y))
        for x, y in product(range(N), repeat=2)
    }
    rows = [[1, 1, -1, 0, 0], [1, 0, 1, -1, 0], [0, 1, 1, 0, -1]]
    predicted = set()
    for demand in product((1, p, N), repeat=5):
        possible = True
        for level in (N, p):
            active = [i for i, d in enumerate(demand) if d >= level]
            forms = kernel_forms([[r[i] for i in active] for r in rows], p)
            if any(not any(f) for i, f in zip(active, forms) if demand[i] == level):
                possible = False
        if possible:
            predicted.add(demand)
    assert (actual == predicted) == (p >= 5)
    return {
        "realized": len(actual),
        "false_positives": sorted(predicted - actual),
        "false_negatives": sorted(actual - predicted),
    }


def exceptional_shapes():
    # Four three-term rows, eight variables, four shared and four leaves.
    # A shared variable is an edge between its two row occurrences. The four
    # other slots are paired by inequalities. Include loops and parallel edges.
    choices = list(combinations_with_replacement(range(4), 2))
    for shared in combinations_with_replacement(choices, 4):
        if incidence_cycles(4, shared) != 1:
            continue
        degrees = Counter(v for edge in shared for v in edge)
        if max(degrees.values()) > 3:
            continue
        remaining = [v for v in range(4) for _ in range(3 - degrees[v])]
        for j in range(1, 4):
            a, b = remaining[0], remaining[j]
            c, d = remaining[1:j] + remaining[j + 1 :]
            yield shared, ((a, b), (c, d))


def exceptional_panel():
    # Check the only tight non-tree case of the simultaneous support argument
    # at seven. Normalize one coefficient per variable by its sign. The row
    # signs then fix three shared edges on a spanning tree, leaving three bits.
    shapes = tested = viable = 0
    for shared, inequalities in exceptional_shapes():
        shapes += 1
        other = next(
            i
            for i in range(4)
            if incidence_cycles(4, shared[:i] + shared[i + 1 :]) == 0
        )
        for sign, s1, s2 in product((-1, 1), repeat=3):
            tested += 1
            a = [[0] * 8 for _ in range(4)]
            for j, (u, v) in enumerate(shared):
                a[u][j] += 1
                a[v][j] += sign if j == other else 1
            for j, (u, v) in enumerate(inequalities):
                a[u][4 + 2 * j] += 1
                a[v][5 + 2 * j] += 1
            forms = kernel_forms(a, 7)
            for i, s in ((4, s1), (6, s2)):
                forms.append([(v + s * w) % 7 for v, w in zip(forms[i], forms[i + 1])])
            if not all(map(any, forms)):
                continue
            viable += 1
            # Any successful assignment scales so its first free value is one.
            assert any(
                all(sum(v * w for v, w in zip(row, (1, *rest))) % 7 for row in forms)
                for rest in product(range(1, 7), repeat=len(forms[0]) - 1)
            )
    return {
        "slot_patterns": shapes,
        "sign_patterns": tested,
        "simultaneously_viable": viable,
    }


def run():
    return {
        "explicit_gates": chain_panel(),
        "odd_matchings": matching_panel(),
        "two_cycle_height_two": {p: primary_panel(p) for p in (3, 5, 7)},
        "four_equations_at_seven": exceptional_panel(),
    }
