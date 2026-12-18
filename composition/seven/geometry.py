"""Incidence on first steps, ordered rotations, marked fillings and unequal Gamma sharing."""

import json
from collections import Counter, defaultdict, deque
from functools import lru_cache
from itertools import combinations, product

from .. import parsimony as p
from ..route_words import _paths, commutator, magnus, reduce_word
from ..six.geometry import invert, observe
from ..six.steiner import normalize
from .trees import label, shapes


def placements():
    for code, order in p.spaces(8).items():
        for z in range(128):
            ts = tuple(sorted(z ^ x for x in code))
            if ts[0] == z:
                yield ts, tuple(z ^ normalize(8, x) for x in p.rows(8, order))


def incidence(d, targets):
    """Rows are required outputs. Columns are all legal first moves in state order."""
    moves = [j for j, v in enumerate(d[0]) if v == 1]
    rows = tuple(sum((d[j][x] + 1 == d[0][x]) << i for i, j in enumerate(moves)) for x in targets)
    loads = tuple(sum(r >> i & 1 for r in rows) for i in range(len(moves)))
    # Square trace of the row Gram matrix. At fixed margins a larger value
    # means greater concentration of pairwise sharing.
    gram = sum((a & b).bit_count() ** 2 for a in rows for b in rows)
    # Labelled singleton incidences from the subset expansion retain the row id.
    inter = [(1 << len(moves)) - 1]
    for r in rows:
        inter.extend([x & r for x in inter])
    hist = Counter(sum(((r >> j) & 1) << i for i, r in enumerate(rows)) for j in range(len(moves)))
    if invert([x.bit_count() for x in inter]) != [hist[i] for i in range(256)]:
        raise ArithmeticError("incidence inversion")
    return rows, loads, gram


def steering(saved, ps):
    scores = defaultdict(Counter)
    ambiguity = Counter()
    matched = Counter()
    examples = {}
    for s, record in zip(shapes(8), saved, strict=True):
        t = label(s)
        graph = p.graph(8, p.clades(t)[:-1])
        d = [p.distances(graph, x) for x in range(128)]
        groups = defaultdict(list)
        for (ts, ordered), cost in zip(ps, record["placement_prices"], strict=True):
            rows, loads, g = incidence(d, ordered)
            degrees = tuple(map(int.bit_count, rows))
            ds = tuple(d[0][x] for x in ordered)
            near = sum(min(d[0][x], min(d[x][y] for y in ts if y != x)) for x in ts)
            key = tuple(sorted(ds))
            for method, margins in [
                ("distance", key),
                ("both", (tuple(sorted(zip(ds, degrees))), tuple(sorted(loads)))),
                ("labelled", (ds, degrees, loads)),
                ("full", (ds, rows)),
            ]:
                groups[method, margins].append((cost, near, -g, ts))
        for (method, k), values in groups.items():
            matched[method] += len(values) * (len(values) - 1) // 2
            if len(set(v[0] for v in values)) > 1:
                ambiguity[method] += 1
            for a, b in combinations(values, 2):
                if a[0] == b[0]:
                    continue
                for j, name in enumerate(("near", "gram"), 1):
                    sign = (a[0] - b[0]) * (a[j] - b[j])
                    scores[method + "_" + name][
                        "win" if sign > 0 else "loss" if sign < 0 else "tie"
                    ] += 1
                examples.setdefault(method, dict(shape=t, first=a, second=b))
    return dict(scores=scores, pairs=matched, ambiguous=ambiguity, examples=examples)


@lru_cache(None)
def planar(i, j):
    if i + 1 == j:
        return (i,)
    return tuple((a, b) for k in range(i + 1, j) for a, b in product(planar(i, k), planar(k, j)))


def rotations(t):
    if isinstance(t, int):
        return
    a, b = t
    if isinstance(a, tuple):
        yield a[0], (a[1], b)
    if isinstance(b, tuple):
        yield (a, b[0]), b[1]
    for x in rotations(a):
        yield x, b
    for y in rotations(b):
        yield a, y


def canonical(t):
    if isinstance(t, int):
        return 0, (t,)
    (a, x), (b, y) = sorted(map(canonical, t), key=lambda q: (len(q[1]), str(q[0])))
    return (a, b), x + y


def cycles(adj):
    """All simple 4- and 5-cycles. Keep the smaller orientation at the least vertex."""

    def extend(path):
        start = path[0]
        if len(path) > 2 and start in adj[path[-1]]:
            if len(path) < 4:
                raise ArithmeticError("triangle")
            if path[1] < path[-1]:
                yield path
            return
        if len(path) < 5:
            for j in sorted(adj[path[-1]]):
                if j > start and j not in path:
                    yield from extend(path + (j,))

    for i in range(len(adj)):
        yield from extend((i,))


def eliminate(pivots, x):
    while x:
        k = x.bit_length()
        if k not in pivots:
            break
        x ^= pivots[k]
    return x


def relations(adj, footprint, evidence):
    paths = {0: ()}
    q = deque([0])
    tree = set()
    while q:
        i = q.popleft()
        for j in sorted(adj[i]):
            if j not in paths:
                q.append(j)
                tree.add(tuple(sorted((i, j))))
                paths[j] = paths[i] + ((i, j),)
    if len(paths) != len(adj):
        raise ArithmeticError("connected")
    chords = sorted(footprint.keys() - tree)
    ids = {e: k + 1 for k, e in enumerate(chords)}

    def word(path):
        return tuple(
            ids[e] * (1 if i < j else -1) for i, j in path if (e := tuple(sorted((i, j)))) in ids
        )

    faces = []
    for f in cycles(adj):
        path = list(zip(f, f[1:] + f[:1]))
        mask = 0
        for e in path:
            mask |= footprint[tuple(sorted(e))]
        width = mask.bit_length() - (mask & -mask).bit_length() + 1
        w = word(path)
        v = sum(1 << (abs(j) - 1) for j in w)
        faces.append((width, f, w, v))
    faces.sort()
    marks = []
    # Spread the fourteen ordered marks over face sizes and interval widths.
    for width in range(4, 9):
        for size in (4, 5):
            subset = [f for f in faces if f[0] == width and len(f[1]) == size]
            if subset:
                marks.extend(subset[:2])
    marks = marks[:12] + [f for f in faces if f[0] == 8 and len(f[1]) == 5][-2:]
    if len(set(marks)) != 14:
        raise ArithmeticError("marks")
    data = []
    for a, (width, f, w, v) in zip(_paths(evidence), marks, strict=True):
        data.append(
            dict(
                generator=a["generator"],
                transport=a["transport"],
                width=width,
                stem=paths[f[0]],
                loop=f,
                word=w,
            )
        )
    results = {}
    for k in (3, 4, 5, 6, 7, 8):
        pivots = {}
        count = 0
        for width, f, w, v in faces:
            if width <= k:
                count += 1
                u = eliminate(pivots, v)
                if u:
                    pivots[u.bit_length()] = u
        live = [i + 1 for i, m in enumerate(marks) if eliminate(pivots, m[-1])]
        # Kill all chords occurring in attached faces. This gives a free
        # quotient, so any nontrivial word here also survives the attachments.
        killed = {abs(j) for width, f, w, v in faces if width <= k for j in w}
        images = [reduce_word(j for j in m[2] if abs(j) not in killed) for m in marks]
        witness = None
        for i, j in combinations(range(len(marks)), 2):
            c = commutator(images[i], images[j])
            degree = [(w, n) for w, n in magnus(c, 2).items() if len(w) == 2]
            if degree:
                witness = dict(pair=(i + 1, j + 1), images=(images[i], images[j]), terms=degree)
                break
        results[k] = dict(
            filled=count,
            rank=len(chords) - len(pivots),
            surviving=live,
            free_projection=len(chords) - len(killed),
            commutator=witness,
        )
    if results[8]["rank"]:
        raise ArithmeticError("full attachment")
    return dict(
        marked=data,
        verified=evidence is not None,
        faces=Counter(len(f) for _, f, _, _ in faces),
        tiles=results,
        chords=chords,
    )


def exchanges(saved, ps, evidence):
    vertices = planar(0, 8)
    ids = {t: i for i, t in enumerate(vertices)}
    adj = [{ids[x] for x in rotations(t)} for t in vertices]
    where = {ts: j for j, (ts, _) in enumerate(ps)}
    costs = []
    optima = []
    clades = []
    for t in vertices:
        s, order = canonical(t)
        r = saved[shapes(8).index(s)]
        targets = tuple(sorted(normalize(8, x) for x in p.rows(8, order)))
        costs.append(r["placement_prices"][where[targets]])
        optima.append(r["minimum"])
        clades.append(set(p.clades(t)))
    edges = {}
    classes = Counter()
    equal_example = None
    angles = Counter()
    examples = {}
    z = {(0, 1): 1, (1, 2): 1, (0, 2): -1}
    w = {(0, 1): 1, (1, 3): 1, (0, 3): -1}
    for i, ns in enumerate(adj):
        for j in sorted(ns):
            if j < i:
                continue
            u, v = clades[i], clades[j]
            a, b = sorted(u ^ v)
            edges[i, j] = a | b
            same_split = Counter(normalize(8, x) for x in u) == Counter(normalize(8, x) for x in v)
            # Equality of labelled legal one-step relations iff all distances agree.
            same_d = all(
                {normalize(8, x ^ m) for m in u if m != 255 and m & x in (0, m)}
                == {normalize(8, x ^ m) for m in v if m != 255 and m & x in (0, m)}
                for x in range(128)
            )
            key = (costs[i] == costs[j], optima[i] == optima[j], same_split, same_d)
            classes[key] += 1
            if same_d and equal_example is None:
                equal_example = dict(
                    indices=(i, j), trees=(vertices[i], vertices[j]), splits=(a, b), cost=costs[i]
                )

            def shapes_for(c):
                return [sum(m >> k & 1 for m in c) for k in range(8)]

            r = observe(shapes_for(u), shapes_for(v), shapes_for(u & v), z, w)
            c = r["squared"]
            change = (
                len(set(r["common"])) > 1,
                c[8][2] is not None,
                c[8][2] != c[8][8],
                c[8][8] != c[17][8],
                c[8][8] != r["independent"][8],
            )
            angles[change] += 1
            examples.setdefault(change, dict(edge=(i, j), trees=(vertices[i], vertices[j]), **r))

    def histogram(c):
        return [(*k, v) for k, v in sorted(c.items())]

    return dict(
        vertices=len(vertices),
        edges=len(edges),
        fixed=costs,
        best=optima,
        equal_example=equal_example,
        outcomes=histogram(classes),
        angles=histogram(angles),
        examples=list(examples.values()),
        relations=relations(adj, edges, evidence),
    )


def run(inputs, evidence):
    saved = json.loads((inputs / "trees.json").read_text())
    ps = list(placements())
    return dict(rotations=exchanges(saved, ps, evidence), steering=steering(saved, ps))
