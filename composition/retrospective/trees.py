"""Rooted shapes, subtree frontiers and finite inverse odd Collatz trees."""

from math import comb
from collections import Counter
from functools import lru_cache
from itertools import product
from .moments import add, multiply, signature


def shapes(limit):
    """Unlabelled, non-plane and including unary vertices, by multiset of children."""
    available = []

    def children(left, start=0):
        if not left:
            yield ()
        else:
            for j in range(start, len(available)):
                n, child = available[j]
                if n > left:
                    break
                for tail in children(left - n, j):
                    yield (child,) + tail

    for n in range(1, limit + 1):
        layer = list(children(n - 1))
        yield layer
        available.extend((n, t) for t in layer)


@lru_cache(None)
def liu(tree):
    if not tree:
        return {(1, 0): 1}
    p = {(0, 0): 1}
    for child in tree:
        p = multiply(p, liu(child))
    return add(p, {(0, 1): 1})


def frontiers(tree):
    if not tree:
        return [(1, 0)]
    return [(0, 1)] + [
        (sum(xs), sum(ys))
        for row in product(*(frontiers(c) for c in tree))
        for xs, ys in [zip(*row)]
    ]


def odd_children(parent, cap=8):
    for delay in range(1, cap + 1):
        x, rem = divmod((1 << delay) * parent - 1, 3)
        if not rem and x > 1:
            assert x % 2 and 3 * x + 1 == parent << delay
            yield delay, x


def inverse(parent, depth, cap=8):
    if depth == 0:
        return ()
    return tuple((d, inverse(x, depth - 1, cap)) for d, x in odd_children(parent, cap))


def bare(tree):
    return tuple(sorted(bare(x) for _, x in tree))


def clock_reading(tree, conditional=False):
    """Count edge delays by depth. Optional conditioning on the whole earlier path."""
    result = Counter()
    for delay, child in tree:
        result[(delay,)] += 1
        for word, n in clock_reading(child, conditional).items():
            result[((delay if conditional else 0),) + word] += n
    return result


def census(group):
    polys = [liu(t) for t in group]
    classes = {
        f"{b},{m}": len({signature(p, b, m) for p in polys})
        for b, m in ((1, 1), (2, 1), (1, 2), (2, 2), (3, 1))
    }
    return dict(
        total=len(group),
        polynomials=len({tuple(sorted(p.items())) for p in polys}),
        largest_degree=max(max(map(sum, p)) for p in polys),
        classes=classes,
    )


def spine(offsets, leaves):
    """Attach the increment in offsets as leaf children along a single spine."""
    if offsets[0] != 0 or offsets[-1] >= leaves or offsets != sorted(offsets):
        raise ValueError("invalid cumulative leaf counts")
    t = ((),) * (leaves - offsets[-1])
    for lo, hi in reversed(list(zip(offsets, offsets[1:]))):
        t = ((),) * (hi - lo) + (t,)
    return t


def obstruction(k, m):
    delta = {(j * m, 1): (-1) ** (k - j) * comb(k, j) for j in range(k + 1)}
    polys = []
    for sign in (-1, 1):
        offsets = [0] + [j for (j, _), c in delta.items() for _ in range(sign * c)]
        polys.append(liu(spine(offsets, k * m + 1)))
    p, q = polys
    assert add(q, {a: -v for a, v in p.items()}) == delta
    assert signature(p, k - 1, m) == signature(q, k - 1, m)
    assert signature(p, k, m) != signature(q, k, m)
    return dict(order=k, modulus=m, vertices=m * k + 2 + 2 ** (k - 1))


def first_collisions():
    pending = {k: {} for k in ((1, 1), (2, 1), (3, 1), (2, 2), (1, 2))}
    result = []
    for n, layer in enumerate(shapes(13), 1):
        for tree in layer:
            for pair in list(pending):
                key = signature(liu(tree), *pair)
                if key in pending[pair]:
                    u, other = pending.pop(pair)[key]
                    assert liu(other) != liu(tree)
                    result.append(
                        dict(observer=pair, sizes=[u, n], trees=[other, tree])
                    )
                else:
                    pending[pair][key] = (n, tree)
            if not pending:
                return result
    raise AssertionError("missing collision")


def binary():
    """Find a same-leaf collision. Lift it by an operation using only binary vertices."""
    layers = [[], [()]]
    for n in range(2, 12):
        layer = [
            (left, right)
            for i in range(1, n // 2 + 1)
            for left in layers[i]
            for right in layers[n - i]
            if 2 * i != n or left <= right
        ]
        layers.append(layer)
        seen = {}
        for t in layer:
            key = signature(liu(t), 1)
            if key in seen:
                s = seen[key]
                assert liu(s) != liu(t)
                a = ((s, s), (t, t))
                b = ((s, t), (s, t))
                assert signature(liu(a), 3) == signature(liu(b), 3)
                assert signature(liu(a), 4) != signature(liu(b), 4)
                return dict(
                    leaves=n,
                    trees=[s, t],
                    first=key,
                    layers=list(map(len, layers[1:])),
                    lifted_leaves=4 * n,
                    lifted_order=4,
                )
            seen[key] = t
    raise AssertionError("no binary pair")


def marked_binary(m):
    """Four-way interchange produces an invisible pair at every residue modulus."""

    def comb_tree(n):
        tree = ()
        for j in range(1, n):
            tree = ((), tree)
        return tree

    f, k = comb_tree(m + 1), ()
    g = (comb_tree(2), comb_tree(5))
    h = ((), (comb_tree(3), comb_tree(3)))
    p, q = ((f, g), (h, k)), ((f, h), (g, k))

    def fibre(t):
        result = Counter()
        for (_, j), c in liu(t).items():
            result[j] += c
        return dict(result)

    assert fibre(g) == fibre(h) == {0: 1, 1: 6, 2: 4}
    checks = []
    for bound in (1, 2):
        a, b = liu(p), liu(q)
        assert a != b and signature(a, bound - 1, m) == signature(b, bound - 1, m)
        checks.append(dict(leaves=(m + 16) * bound**2, through=bound - 1))
        p, q = ((p, p), (q, q)), ((p, q), (p, q))
    return dict(modulus=m, checks=checks)


def run():
    layers = list(shapes(10))
    group = [x for layer in layers for x in layer]
    for t in group:
        assert Counter(frontiers(t)) == liu(t)
    small = census(group)
    assert small["polynomials"] == len(group)
    # First actual shared observation within the same number of vertices.
    collision = None
    for n, layer in enumerate(layers, 1):
        seen = {}
        for t in layer:
            key = signature(liu(t), 1)
            if key in seen and not collision:
                other = seen[key]
                collision = dict(
                    n=n,
                    trees=[other, t],
                    first=key,
                    second=[signature(liu(x), 2) for x in (other, t)],
                )
            seen[key] = t
    # A finite, first-arrival cohort. Each root itself has a certified path to 1.
    roots = {1}
    for _ in range(4):
        roots |= {x for u in roots for d, x in odd_children(u)}
    labelled = {u: inverse(u, 3) for u in sorted(roots)}
    shapes_only = [bare(x) for x in labelled.values()]
    marked = next(
        (u, v)
        for u, v in product(labelled, repeat=2)
        if u < v
        and labelled[u] != labelled[v]
        and bare(labelled[u]) == bare(labelled[v])
    )
    arrivals = census(shapes_only)
    arrivals.update(
        roots=sorted(roots),
        timed=len(set(labelled.values())),
        shape_count=len(set(shapes_only)),
        witness=[[u, labelled[u]] for u in marked],
    )
    for conditional in (False, True):
        readings = [clock_reading(t, conditional) for t in labelled.values()]
        arrivals["paths" if conditional else "histograms"] = [
            len(
                {
                    tuple(sorted((k, v) for k, v in x.items() if len(k) <= d))
                    for x in readings
                }
            )
            for d in (1, 2, 3)
        ]
    assert arrivals["paths"][-1] == arrivals["timed"]
    return dict(
        layer_sizes=list(map(len, layers)),
        small=small,
        binary=binary(),
        marked_binary=[marked_binary(m) for m in (1, 2, 3, 5)],
        first=first_collisions(),
        spine_checks=[obstruction(k, m) for k in range(1, 8) for m in (1, 2, 3)],
        collision=collision,
        arrivals=arrivals,
    )
