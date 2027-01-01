"""LXI. Divided sign jets on genuine labelled collapses and branching flags."""

from collections import Counter
from itertools import permutations
from math import comb, factorial

from ..fiftyseven.choicesbase import past
from .conflicts_paths import exercises, inversion
from .observations import emit


def forests(n):
    if n == 0:
        yield ()
    for i in range(1, n + 1):
        for branches in forests(i - 1):
            for rest in forests(n - i):
                yield (branches, *rest)


def geometry(f):
    kids = []

    def visit(children):
        roots = []
        for subtree in children:
            roots.append(len(kids))
            kids.append(None)
            j = len(kids) - 1
            kids[j] = visit(subtree)
        return roots

    roots = visit(f)
    sizes = [1] * len(kids)
    for j in reversed(range(len(kids))):
        sizes[j] += sum(sizes[i] for i in kids[j])
    return roots, kids, sizes


def cover(n, links):
    opts = [m for m in range(1 << n) if all(m & (1 << i | 1 << j) for i, j in links)]
    v = min(map(int.bit_count, opts))
    return v, [m for m in opts if m.bit_count() == v]


def mult(a, b):
    C = Counter()
    for i, m in a.items():
        for j, k in b.items():
            C[i + j] += m * k
    return C


def hooks(sizes):
    poly = Counter({0: 1})
    for j in sizes:
        poly = mult(poly, Counter(range(j)))
    return poly


def jet(poly):
    for k in range(max(poly) + 1):
        z = sum(n * comb(i, k) * (-1) ** (i - k) for i, n in poly.items() if i >= k)
        if z:
            return [k, z]
    raise ValueError("identical zero")


def collapse(p, sizes):
    # Stable promotion of each root in its own subtree subword.
    p = list(p)
    for i, k in enumerate(sizes):
        places = [j for j, x in enumerate(p) if i <= x < i + k]
        images = [p[j] for j in places if p[j] != i]
        for j, x in zip(places, [i, *images], strict=True):
            p[j] = x
    return tuple(p)


def evaluate(f, replay=False):
    _roots, kids, sizes = geometry(f)
    edges = [(j, i) for j, K in enumerate(kids) for i in K]
    n = len(kids)
    v, names = cover(n, edges)
    m = sum(1 - x % 2 for x in sizes)
    matching = [
        (j, next(i for i in kids[j] if sizes[i] % 2))
        for j, x in enumerate(sizes)
        if not x % 2
    ]
    assert len({x for pair in matching for x in pair}) == 2 * m
    assert m <= v <= n // 2
    if not replay:
        return (n, v, m, n // 2 - m)
    core = hooks(sizes)
    logs = {}
    for p in permutations(range(n)):
        q = collapse(p, sizes)
        assert all(q.index(i) < q.index(j) for i, j in edges)
        assert (q == p) == all(p.index(i) < p.index(j) for i, j in edges)
        logs.setdefault(q, Counter())[inversion(p) - inversion(q)] += 1
    assert all(t == core for t in logs.values())
    extensions = Counter(map(inversion, logs))
    assert mult(core, extensions) == hooks(range(1, n + 1))
    first = jet(core)
    last = jet(extensions)
    assert (
        first[0] == m
        and last[0] + m == n // 2
        and first[1] * last[1] == factorial(n // 2)
    )
    return {
        "edges": edges,
        "marks": names,
        "price": v,
        "extensions": len(logs),
        "polynomial": sorted(core.items()),
        "jet": first,
        "complement": last,
        "matched": matching,
    }


def physical():
    # Keep exactly the direct-use comparison with and without one removed arrow.
    dependencies = []
    for n in (5, 4):
        pairs = [(0, 1), (1, 2), (3, 0)] + ([(4, 0)] if n == 5 else [])
        orders = [
            p
            for p in permutations(range(n))
            if all(p.index(i) < p.index(j) for i, j in pairs)
        ]
        assert all(p.index(0) < p.index(2) for p in orders)
        dependencies.append(
            [orders, cover(n, pairs), jet(Counter(map(inversion, orders)))]
        )
    # Six physical labels. Sign dates now distinguish permissible orderings.
    row = past(57, "freezepath")["3.11.shuffle.2"]
    labs, _flips, _d, O, _live = exercises(row)
    samples = []
    for edges in (
        [(0, 1)],
        [(0, 1), (0, 2)],
        [(1, 0), (2, 0)],
        [(0, 1), (0, 2), (1, 3), (2, 3)],
    ):
        observed = {}
        for p, masks, b in O:
            if all(p.index(i) < p.index(j) for i, j in edges):
                observed.setdefault(b, Counter())[inversion(p)] += 1
        data = [
            [b, sum(poly.values()), jet(poly)] for b, poly in sorted(observed.items())
        ]
        total = sum(observed.values(), Counter())
        samples.append([edges, cover(6, edges), jet(total), data])
    return {"dependencies": dependencies, "six": samples, "labels": labs}


def run():
    census = Counter()
    for n in range(1, 8):
        for f in forests(n):
            if len(f) == 1:
                census[evaluate(f)] += 1
                if n <= 5:
                    evaluate(f, True)
    cases = {
        "old_jones": (((),), (), (), ()),
        "fork": (((), ()),),
        "jones_branch": (((), ()), (), ()),
        "release_branch": (((), ()), (), (), ()),
        "odd_comb": (((), ((), ((), ()))),),
        "direct_dual": (((((), ()),),),),
        "linear4": (((((),),),),),
    }
    return {
        "trees": [[*k, v] for k, v in sorted(census.items())],
        "cases": {k: evaluate(f, True) for k, f in cases.items()},
        "physical": physical(),
    }


if __name__ == "__main__":
    emit(run)
