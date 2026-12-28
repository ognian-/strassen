"""Anonymous return-calendar controls. Run with python -B -m composition.lvii_pilot."""

from collections import Counter
from itertools import pairwise, product
from math import factorial, gcd, lcm, prod
from random import Random


class Clock:
    """The verifier owns the conversion between a supplied grid and opaque points."""

    def __init__(self, size, seed=5717):
        rng = Random(seed)
        self.size = size
        self.orders = [size // gcd(t, size) for t in range(size)]
        names = sorted(set(self.orders))
        rng.shuffle(names)
        self.layer = {d: object() for d in names}
        points = [None] * size
        self.blocks = {}
        for d in names:
            indices = [i for i, order in enumerate(self.orders) if order == d]
            rng.shuffle(indices)
            self.blocks[self.layer[d]] = tuple(indices)
            for i in indices:
                points[i] = object()
        self.zero = points[0]
        self.translations = [
            {p: points[(i + x) % size] for i, p in enumerate(points)}
            for x in range(size)
        ]

    def relation(self):
        # Only the truth of each entry is passed to the layer observer.
        return {
            (a, b): frozenset(
                self.layer[self.orders[(x + y) % self.size]] for x in xs for y in ys
            )
            for a, xs in self.blocks.items()
            for b, ys in self.blocks.items()
        }

    def triangle(self, a):
        # One difference gate per side. All three differences must belong to a.
        points = self.blocks[a]
        allowed = set(points)
        return any(
            (x - y) % self.size in allowed
            and (y - z) % self.size in allowed
            and (z - x) % self.size in allowed
            for x, y, z in product(points, repeat=3)
        )


def principal_sets(table):
    """LVI two- and three-fold support reconstruction on a complete board."""
    return {
        a: row.union(*(table[a, c] for c in row))
        for (a, b), row in table.items()
        if a == b
    }


def relabellings(down, table):
    """Find all order symmetries first. Test the whole table, including misses."""
    choices = {a: [b for b in down if len(down[b]) == len(down[a])] for a in down}
    names = sorted(down, key=lambda a: len(choices[a]))
    image = {}

    def visit():
        if len(image) == len(names):
            preserves = all(
                {image[c] for c in row} == table[image[a], image[b]]
                for (a, b), row in table.items()
            )
            yield image.copy(), preserves
            return
        a = names[len(image)]
        for b in choices[a]:
            if b in image.values():
                continue
            if all(
                (a in down[u]) == (b in down[v]) and (u in down[a]) == (v in down[b])
                for u, v in image.items()
            ):
                image[a] = b
                yield from visit()
                del image[a]

    yield from visit()


def layer_panel(clock):
    table = clock.relation()
    down = principal_sets(table)
    atoms = [a for a, row in down.items() if len(row) == 2]
    triangle = {a: clock.triangle(a) for a in atoms}
    actions = list(relabellings(down, table))
    good = [f for f, ok in actions if ok]
    # The following decodes only for the verifier.
    label = {a: d for d, a in clock.layer.items()}
    origin_counts = {
        a: sum((x + y) % clock.size == 0 for x, y in product(block, repeat=2))
        for a, block in clock.blocks.items()
    }
    for a, row in down.items():
        assert {label[b] for b in row} == {d for d in clock.layer if label[a] % d == 0}
        assert sum(origin_counts[b] for b in row) == label[a]
    axes = sorted(atoms, key=label.get)
    return {
        "layers": len(down),
        "true_triples": sum(map(len, table.values())),
        "atoms": [label[a] for a in axes],
        "origin_counts_by_layer": {
            label[a]: value for a, value in origin_counts.items()
        },
        "order_actions": len(actions),
        "atom_images_preserving_table": sorted(
            [label[f[a]] for a in axes] for f in good
        ),
        "atoms_with_triangle": sorted(label[a] for a in atoms if triangle[a]),
        "after_triangle": sum(
            all(triangle[f[a]] == triangle[a] for a in axes) for f in good
        ),
    }


def is_sum(zero, tx, ty, tz):
    """No clock size, labels, counters, ordered addresses or fresh samples."""
    u = w = zero
    while True:
        u, w = tx[u], tz[w]
        if w is zero:  # Even a tie here is too soon. The second lap is positive.
            return False
        if u is zero:
            break
    while True:
        u, w = ty[u], tz[w]
        if u is zero or w is zero:
            return u is zero and w is zero


def is_product(zero, tx, ty, tz):
    """Substitute one whole y-lap at each x-edge, comparing against a z-lap."""
    u = v = w = zero
    while True:
        v, w = ty[v], tz[w]
        if v is zero:
            u = tx[u]
            if u is zero:
                return w is zero
        if w is zero:
            return False


def quotient_product(zero, tx, tz, included, in_subgroup):
    """Two live cursors if a subgroup membership test is supplied."""
    if not included:
        return False
    u = w = zero
    while True:
        u, w = tx[u], tz[w]
        hit = w in in_subgroup
        if u is zero or hit:
            return u is zero and hit


def calendar_panel(clock):
    # All counters, numerical reference answers and deadlines belong to the verifier.
    steps = clock.translations
    zero = clock.zero
    orders = clock.orders
    for t, d in zip(steps, orders):
        u = zero
        for i in range(1, d + 1):
            u = t[u]
            assert (u is zero) == (i == d)

    refreshed = []
    for domain in clock.blocks.values():
        if any(steps[y][steps[x][zero]] is zero for x, y in product(domain, repeat=2)):
            refreshed.append(orders[domain[0]])
    assert set(refreshed) == set(orders)

    # Give a separate observer one extra sensor. Assemble each subgroup
    # from the anonymous Boolean table and separately supplied point layers.
    down = principal_sets(clock.relation())
    subgroups = {
        a: {steps[i][zero] for d in row for i in clock.blocks[d]}
        for a, row in down.items()
    }
    inputs = [clock.layer[m] for m in orders]
    hits = Counter()
    for x, tx in enumerate(steps):
        for y, ty in enumerate(steps):
            total = orders[x] + orders[y]
            area = orders[x] * orders[y]
            subgroup = subgroups[inputs[y]]
            for z, tz in enumerate(steps):
                s = is_sum(zero, tx, ty, tz)
                p = is_product(zero, tx, ty, tz)
                q = quotient_product(
                    zero, tx, tz, inputs[y] in down[inputs[z]], subgroup
                )
                if s != (total == orders[z]) or p != (area == orders[z]) or q != p:
                    raise AssertionError((x, y, z, s, p, q))
                hits[s, p] += 1
    labels = set(orders)
    pairs = list(product(labels, repeat=2))
    return {
        "point_laps": len(steps),
        "refreshed_two_step_hits": sorted(refreshed),
        "point_triples": sum(hits.values()),
        "sum_true": hits[True, False] + hits[True, True],
        "product_true": hits[False, True] + hits[True, True],
        "quotient_agreements": sum(hits.values()),
        "both_true": hits[True, True],
        "layer_pairs_with_sum_absent": sum(m + n not in labels for m, n in pairs),
        "layer_pairs_with_product_absent": sum(m * n not in labels for m, n in pairs),
    }


def averaging_panel(clock):
    """Use regular point columns and an augmentation restriction on the same lattice."""
    N = clock.size
    groups = {d: [x for x in range(N) if d % clock.orders[x] == 0] for d in clock.layer}
    for m, n in product(groups, repeat=2):
        fibres = Counter((x + y) % N for x in groups[m] for y in groups[n])
        assert set(fibres) == set(groups[lcm(m, n)])
        assert set(fibres.values()) == {len(set(groups[m]) & set(groups[n]))}
        assert sum(fibres.values()) == m * n
    # Generators of L_s are s times e_0 and all e_i - e_0. Average preserves
    # augmentation, so integral coefficients suffice for membership of d P_m L_s.
    results = {}
    for s in sorted(groups):
        denoms = []
        for m in sorted(groups):
            group = set(groups[m])
            numerators = [s * int(j in group) for j in range(N)]
            numerators.extend(int(i in group) - 1 for i in range(1, N))
            # The differences of two coset indicators have only 0, +/-1.
            # Any disjoint pair is already witnessed at position zero.
            denominator = m // gcd(m, *numerators)
            assert denominator == (m if m < N else N // s)
            denoms.append(denominator)
        results[s] = denoms[-1]
    return {
        "products_checked": len(groups) ** 2,
        "lattices_checked": len(groups),
        "proper_denominators_on_each": sorted(groups)[:-1],
        "full_denominator_by_augmentation_multiple": results,
    }


def interval_panel(B):
    """What remains of anonymity on a board whose very cutoff encodes size?"""
    # Directly add primitive points on each pair's own common clock.
    points = {n: [a for a in range(n) if gcd(n, a) == 1] for n in range(1, B + 1)}
    table = {}
    for m, first in points.items():
        for n in range(m, B + 1):
            N = lcm(m, n)
            scaled = [b * (N // n) for b in points[n]]
            row = {N // gcd(N, a * (N // m) + b) for a in first for b in scaled}
            table[m, n] = table[n, m] = frozenset(d for d in row if d <= B)
    down = principal_sets(table)
    assert all(row == {d for d in points if m % d == 0} for m, row in down.items())

    groups = {}
    for a in points:
        if len(down[a]) == 2 and a in table[a, a]:
            groups.setdefault(sum(a in row for row in down.values()), []).append(a)
    blocks = [names for names in groups.values() if len(names) > 1]
    generators = 0
    for block in blocks:
        for p, q in pairwise(block):
            generators += 1
            sigma = {
                n: n // p * q if n % p == 0 else n // q * p if n % q == 0 else n
                for n in points
            }
            assert set(sigma.values()) == set(points)
            assert all(
                {sigma[c] for c in row} == table[sigma[m], sigma[n]]
                for (m, n), row in table.items()
            )
    return {
        "through": B,
        "true_triples": sum(map(len, table.values())),
        "movable_blocks": blocks,
        "generators_checked": generators,
        "symmetries": prod(factorial(len(block)) for block in blocks),
    }
