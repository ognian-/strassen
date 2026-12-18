"""Flat transport, three overlaps, and actual product changes on mod-four fibres."""

from collections import Counter
from itertools import combinations, product
from random import Random
from time import perf_counter

from ..eight import transport as t
from ..geometry import indices
from ..nine.transport import small
from ..seven.fibres import components
from ..six.contact import draw, replay, representatives


def dot(x, rows):
    return sum(t.pair(x, v) << i for i, v in enumerate(rows))


def balanced(cols, b):
    # The images of the pair complements must be two axes and the graph
    # of an isomorphism. The readings must therefore add after alignment.
    a = [t.kernel(c) for c in cols]
    h = t.kernel(sum(cols, []))
    blocks = [t.kernel(cols[i] + cols[j]) for i, j in combinations(range(3), 2)]
    d = len(blocks[0]) - len(h)
    if (
        d <= 0
        or any(len(v) != len(h) + d for v in blocks)
        or any(len(v) != len(h) + 2 * d for v in a)
    ):
        return
    flags = [int(bool(dot(b, v))) for v in blocks]
    on_h = bool(dot(b, h))
    ok = on_h or sum(flags) in (0, 2) or (sum(flags) == 3 and d >= 2)
    return dict(common=len(h), width=d, reading=on_h, blocks=flags, feasible=ok)


def factor_maps(left, right, src, dst, b, shared):
    """Primal G maps the presentation, so covectors travel by G^{-T}."""
    target = sorted(t.basis(dst), reverse=True)
    total = compatible = fixed = 0
    for order, g in t.mappings(left, right):
        total += 1
        action = t.action(g)
        if any(t.reduce(t.apply(action, x), target) for x in src):
            raise ArithmeticError("derivative")
        if t.reduce(t.apply(action, b) ^ b, target):
            continue
        compatible += 1
        if all(dot(x, action) == x for x in shared):
            fixed += 1
    return total, compatible, fixed


def quotient(a, cols, pairs):
    # Direct sum modulo the edge identifications. Its map to the ambient
    # sum is injective exactly when every relation is generated on edges.
    dim = len(a[0])
    coords = [t.mapper(u, [1 << j for j in range(dim)]) for u in a]
    relations = []
    for i, j in pairs:
        for x in t.kernel(cols[i] + cols[j]):
            relations.append((coords[i](x) << (dim * i)) ^ (coords[j](x) << (dim * j)))
    return len(a) * dim - len(t.basis(relations)), len(t.basis(sum(a, [])))


def consistent(candidates, edges, a, exact):
    assigned = []
    pivots = [sorted(t.basis(u), reverse=True) for u in a]

    def visit(i, diffs):
        if i == len(candidates):
            yield assigned.copy()
            return
        for x in sorted(candidates[i]):
            if any(
                (x in common or assigned[j] in common) and x != assigned[j]
                for j, common in edges[i]
            ):
                continue
            add = t.basis([*diffs, x ^ assigned[0]]) if i else []
            if (
                exact
                and len(add) > len(diffs)
                and any(len(t.basis(t.reduce(v, p) for v in add)) < len(add) for p in pivots)
            ):
                continue
            assigned.append(x)
            yield from visit(i + 1, add)
            assigned.pop()

    yield from visit(0, [])


def projections(a, b, section):
    # Force the chosen vectors to have identical coordinates and include
    # the reading among the coordinates. A positive result is checkable.
    diffs = t.basis([x ^ section[0] for x in section[1:]])
    if any(len(t.basis(s + diffs)) < len(s) + len(diffs) for s in a):
        return
    allowed = t.kernel(diffs)
    dim = len(a[0])
    rng = Random(1001)
    for trial in range(1, 101):
        rows = [b]
        images = [[dot(b, s)] for s in a]
        for j in range(4096):
            if len(rows) == dim:
                return rows, trial
            v = 0
            for k in indices(rng.getrandbits(len(allowed))):
                v ^= allowed[k]
            choices = [dot(v, s) for s in a]
            if any(len(t.basis([*u, x])) == len(u) for u, x in zip(images, choices)):
                continue
            for u, x in zip(images, choices):
                u.append(x)
            rows.append(v)
    return None


def flat(a, b, cols, candidates, pts, pairs, systems, labels, adj):
    q, ambient = quotient(a, cols, pairs)
    edges = [[] for _ in a]
    for i, j in pairs:
        edges[j].append((i, set(candidates[j]) & set(candidates[i])))
    attempts = []
    for limit in (1, 2):
        options = [{x for x, r in m.items() if len(r) <= limit} for m in candidates]
        tried = 0
        for section in consistent(options, edges, a, q == ambient):
            tried += 1
            result = projections(a, b, section)
            if result:
                break
            if tried >= 32:
                raise ArithmeticError("inconclusive frame search")
        else:
            attempts.append(tried)
            continue
        p, trial = result
        frames = [t.mapper([dot(x, p) for x in s], s) for s in a]
        base = [1 << i for i in range(len(p))]
        values = [[f(x) for x in base] for f in frames]
        maps = {
            (i, j): t.mapper(values[i], values[j]) for i in range(len(a)) for j in range(len(a))
        }
        for v, neighbours in enumerate(adj):
            i = labels[v]
            if not t.pair(section[i], t.pack(systems[v].rhs)):
                raise ArithmeticError("reading")
            for u in neighbours:
                j = labels[u]
                if maps[i, j](section[i]) != section[j]:
                    raise ArithmeticError("section")
        loops = t.loops(adj)
        for path in loops:
            for x in a[labels[path[0]]]:
                y = x
                for i, j in zip(path, path[1:]):
                    y = maps[labels[i], labels[j]](y)
                if x != y:
                    raise ArithmeticError("loop")
        return dict(
            quotient=q,
            ambient=ambient,
            rank=limit,
            rejected=attempts,
            attempt=tried,
            trial=trial,
            projection=p,
            loops=len(loops),
            terms=[[pts[v] for v in m[x]] for m, x in zip(candidates, section)],
        )
    raise ArithmeticError("no short section")


def cases():
    for k, v in t.trials():
        yield k, v, None
    selected = (2, 4, 9, 12, 17, 107, 364)
    for i, _, v, minima in draw(max(selected) + 1):
        if i in selected:
            yield str(i), v, minima


def analyse(v, minima):
    synthetic = minima is not None
    if not synthetic:
        minima = tuple(t.minimum_recipes(t.SHAPE, v, 5))
    target = (
        replay(t.SHAPE, representatives(t.SHAPE, minima[0])) if synthetic else t.bits(t.SHAPE, v)
    )
    groups, _ = t.fibres(minima, target, 2)
    lifts = [t.canonical(r) for _, g in groups for r in g]
    cc = list(components(lifts))
    chosen = max(cc, key=len)
    rows = [lifts[i] for i in chosen]
    adj = [sorted({rows.index(x) for x in t.neighbours(r)}) for r in rows]
    labels = [
        next(j for j, r in enumerate(minima) if sorted(t.binary(x)) == sorted(r)) for x in rows
    ]
    if set(labels) != set(range(len(minima))):
        raise ArithmeticError("component omits presentation")
    systems = [t.digit(t.SHAPE, r, target, precision=2) for r in rows]
    cols = [[t.pack(c) for c in systems[labels.index(i)].columns] for i in range(len(minima))]
    a = [t.kernel(c) for c in cols]
    h = t.kernel(sum(cols, []))
    if synthetic:

        def choices():
            for n in (1, 2, 3):
                for bits in combinations(range(64), n):
                    yield sum(1 << j for j in bits)

        # Keep the triple intersection silent to test transport itself.
        b = next(w for w in choices() if not dot(w, h) and all(dot(w, s) for s in a))
        target = tuple(x + 4 * ((b >> j) & 1) for j, x in enumerate(target))
        systems = [t.digit(t.SHAPE, r, target, precision=2) for r in rows]
    else:
        # Solve for a common ambient extension of the *readings*.
        eq = {}
        for i, s in zip(labels, systems):
            for x in a[i]:
                z = t.pair(x, t.pack(s.rhs))
                while x:
                    k = x.bit_length() - 1
                    if k not in eq:
                        eq[k] = x, z
                        break
                    u, c = eq[k]
                    x ^= u
                    z ^= c
                if not x and z:
                    raise ArithmeticError("inconsistent")
        b = 0
        for k, (u, c) in sorted(eq.items()):
            b |= (c ^ t.pair(b, u)) << k
    for i, s in zip(labels, systems):
        if s.dual is None or any(t.pair(b ^ t.pack(s.rhs), x) for x in a[i]):
            raise ArithmeticError("ambient")
    pairs = Counter(
        tuple(sorted((labels[i], labels[j])))
        for i, row in enumerate(adj)
        for j in row
        if i < j and labels[i] != labels[j]
    )
    edges = []
    for (i, j), n in sorted(pairs.items()):
        shared = t.kernel(cols[i] + cols[j])
        g = factor_maps(minima[i], minima[j], cols[i], cols[j], b, shared)
        edges.append(
            dict(
                pair=(i, j),
                multiplicity=n,
                dimension=len(shared),
                linear=len(a[i]) == len(a[j]),
                product=g,
            )
        )
    status = balanced(cols, b) if len(cols) == 3 else None
    solution = None
    if all(e["linear"] for e in edges):
        pts = {t.atom_mask(t.SHAPE, p): p for p in product(range(1, 16), repeat=3)}
        candidates = [small(c, b, pts) for c in cols]
        solution = flat(a, b, cols, candidates, pts, pairs, systems, labels, adj)
    return dict(
        tensor=v,
        offset=b if synthetic else None,
        reading=b,
        components=list(map(len, cc)),
        vertices=len(rows),
        edges=sum(map(len, adj)) // 2,
        dimensions=list(map(len, a)),
        common=len(h),
        balanced=status,
        mixed=edges,
        flat=solution,
    )


def run(times, inputs):
    result = {}
    for k, v, minima in cases():
        start = perf_counter()
        result[k] = analyse(v, minima)
        times[k] = perf_counter() - start
    return result
