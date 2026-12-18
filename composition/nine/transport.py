"""Preserve product witnesses on overlaps, then allow two simple summands."""

from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from math import prod

from ..eight import transport as t
from ..geometry import span, unfold
from ..planes import column_space


def three(x, pts):
    cuts = unfold(t.SHAPE, x)
    if any(len(t.basis(c)) > 3 for c in cuts):
        return
    keys = {t.atom_mask(t.SHAPE, p) for p in product(*(column_space(c) for c in cuts))}
    if x in keys:
        return (pts[x],)
    for a in sorted(keys):
        if x ^ a in keys:
            return (pts[a], pts[x ^ a])
    for a, b in combinations(sorted(keys), 2):
        if x ^ a ^ b in keys:
            return (pts[a], pts[b], pts[x ^ a ^ b])


def first_section(frames, rhs, pts):
    vectors = [span(f) for f in frames]
    for j, x in enumerate(vectors[0]):
        if not t.pair(rhs[0], x):
            continue
        terms = []
        for v in vectors:
            facts = three(v[j], pts)
            if not facts:
                break
            terms.append(facts)
        if len(terms) == 3:
            return dict(coordinate=j, terms=terms)
    raise ArithmeticError("no section through rank three")


def adapted(cols, rhs, ranks, masks, pts):
    # Use x in the 02 overlap as a coordinate axis. Its mate in A1
    # must differ from a reading-one point of 12 by a nonzero 01 class.
    h = t.kernel(sum(cols, []))
    d, xs, ys = [t.kernel(cols[i] + cols[j]) for i, j in combinations(range(3), 2)]
    x = min(ranks[0])
    y = next(v for v in sorted(masks[1]) if any(t.pair(v, c) for c in cols[2]))
    z = next(v for v in span(t.complement(h, d)) if not any(t.pair(v ^ y, c) for c in cols[2]))

    def block(v, s, b):
        return [v] + t.align(t.complement(h + [v], s), b, v)

    X, Y, D = block(x, xs, rhs[0]), block(y ^ z, ys, rhs[1]), [z] + t.complement(h + [z], d)
    frames = [
        h + X + [a ^ b for a, b in zip(X, D)],
        h + [a ^ b for a, b in zip(Y, D)] + Y,
        h + X + Y,
    ]
    for i, f in enumerate(frames):
        if len(t.basis(f)) != 16 or any(t.pair(u, c) for u in f for c in cols[i]):
            raise ArithmeticError("frame")
        if not t.pair(f[len(h)], rhs[i]):
            raise ArithmeticError("section")
        for j, g in enumerate(frames):
            move = t.mapper(f, g)
            if any(move(u) != u for u in t.kernel(cols[i] + cols[j])) or any(
                t.pair(u, rhs[i]) != t.pair(move(u), rhs[j]) for u in f
            ):
                raise ArithmeticError("overlap or reading")
    return dict(
        frames=frames,
        coordinate=1 << len(h),
        terms=[[pts[p] for p in m[f[len(h)]]] for m, f in zip(masks, frames)],
    )


def partial(space, target, shared, left, right, b1, b2):
    # Simultaneous elimination detects all linear relations on the marked
    # subspace, even when several witness pairs impose the same quotient map.
    u, v = list(shared), list(shared)
    for x, y in zip(left, right, strict=True):
        a, b = len(t.basis(u + [x])), len(t.basis(v + [y]))
        if a != b:
            return
        if a == len(u):
            if t.mapper(u, v)(x) != y:
                return
        else:
            u.append(x)
            v.append(y)
    dim = len(u)
    anchor = next((x for x in u if t.pair(x, b1)), None)

    def extend(basis, ambient, b):
        pivot = next((x for x in basis if t.pair(x, b)), None)
        return basis + t.align(t.complement(basis, ambient), b, pivot)

    source = extend(u, space, b1)
    dest = extend(v, target, b2)
    move = t.mapper(source, dest)
    if any(t.pair(x, b1) != t.pair(move(x), b2) for x in source):
        raise ArithmeticError("reading")
    if len(t.basis(dest)) != len(source):
        raise ArithmeticError("singular")
    # For nonempty matchings the reading is surjective already.
    extensions = prod((2**16 - 2**j) // 2 for j in range(dim, 16)) if anchor else None
    return dict(source=source, destination=dest, dimension=dim, extensions=extensions)


def optimum(A, B, H, X, Y, b, c):
    for k in reversed(range(min(len(X), len(Y)) + 1)):
        plans = []
        for left in combinations(sorted(X), k):
            for right in permutations(sorted(Y), k):
                result = partial(A, B, H, left, right, b, c)
                if result:
                    plans.append(result)
        if plans:
            plan = plans[0]
            move = t.mapper(plan["source"], plan["destination"])
            if len({move(x) for x in X} & Y) != k:
                raise ArithmeticError("matching")
            return dict(
                size=k,
                matchings=len(plans),
                maps=sum(x["extensions"] for x in plans) if k else None,
                example=plan,
            )


def small(cols, b, points):
    groups = defaultdict(list)
    for x in points:
        sig = sum(t.pair(x, v) << i for i, v in enumerate(cols))
        groups[sig, t.pair(x, b)].append(x)
    w = {x: (x,) for x in groups[0, 1]}
    for (sig, r), xs in list(groups.items()):
        if r:
            continue
        for x, y in product(xs, groups.get((sig, 1), ())):
            w.setdefault(x ^ y, (x, y))
    return w


def trial(value):
    old = t.analyse(value)
    _, systems, adj = t.load_fibre(value)
    labels = old["vertices"]
    systems = [systems[labels.index(i)] for i in range(3)]
    cols = [list(map(t.pack, s.columns)) for s in systems]
    spaces = list(map(t.kernel, cols))
    rhs = [t.pack(s.rhs) for s in systems]
    pts = {t.atom_mask(t.SHAPE, u): u for u in product(range(1, 16), repeat=3)}
    masks = [small(c, b, pts) for c, b in zip(cols, rhs)]
    ranks = [{x for x, terms in m.items() if len(terms) == 1} for m in masks]
    if ranks[0] & ranks[1] or ranks[0] | ranks[1] != ranks[2]:
        raise ArithmeticError("union")
    if any({labels[j] for j in row} != {0, 1, 2} for row in adj):
        raise ArithmeticError("neighbours")
    edges = []
    graph = Counter(
        tuple(sorted((labels[i], labels[j]))) for i, row in enumerate(adj) for j in row if i < j
    )
    for i, j in combinations(range(3), 2):
        args = (ranks[i], ranks[j], rhs[i], rhs[j])
        overlap = t.kernel(cols[i] + cols[j])
        marked = optimum(spaces[i], spaces[j], overlap, *args)
        free = optimum(spaces[i], spaces[j], [], *args)
        edges.append(dict(pair=(i, j), edges=graph[i, j], fixed=marked, free=free["size"]))
    frames = old["frames"]
    coords = [t.mapper(f, [1 << i for i in range(16)]) for f in frames]
    reverse = [{f(x): x for x in m} for f, m in zip(coords, masks)]
    matches = set.intersection(*(set(d) for d in reverse))
    if matches:
        raise ArithmeticError("unexpected short section")
    return dict(
        tensor=value,
        sets=[[(x, pts[x]) for x in sorted(r)] for r in ranks],
        edges=edges,
        at_most_two=list(map(len, masks)),
        old_sections_through_two=len(matches),
        old_example=first_section(frames, rhs, pts),
        adapted=adapted(cols, rhs, ranks, masks, pts),
    )


def run(times, inputs):
    return {k: trial(v) for k, v in t.trials()}
