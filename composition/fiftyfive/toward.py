"""Minimum cell readings and a dual graph test for positive exchanges on walks."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, pairwise, product

from ..liv_pilot.punctures import cells, conjugacy, ray_reader, spatial
from ..route_words import reduce_word
from .squares import walk, words


def inversions(w):
    return tuple(
        int(i < j)
        for i, x in enumerate(w)
        if x == "X"
        for j, y in enumerate(w)
        if y == "Y"
    )


def strips(a, b):
    W = words((a, b, 0))
    path = {w: frozenset(walk(w)) for w in W}
    code = {w: inversions(w) for w in W}
    graphs = {frozenset()}
    for p in path.values():
        graphs.update([g | p for g in graphs])
    graphs.remove(frozenset())
    counts = Counter()
    for g in sorted(graphs, key=sorted):
        live = [w for w in W if path[w] <= g]
        orders = list(zip(*(code[w] for w in live)))
        distinct = Counter(orders)
        for mask in range(1 << (a * b)):
            chosen = {
                s
                for i, s in enumerate(orders)
                if len(set(s)) > 1 and (distinct[s] > 1 or mask >> i & 1)
            }
            labels = (
                [tuple(row) for row in zip(*sorted(chosen))]
                if chosen
                else [()] * len(live)
            )
            adj = [[] for w in live]
            for i, j in combinations(range(len(live)), 2):
                if (
                    labels[i] == labels[j]
                    and sum(x != y for x, y in zip(code[live[i]], code[live[j]])) == 1
                ):
                    adj[i].append(j)
                    adj[j].append(i)
            # Direct physical edge checks, including vetoes.
            for i, w in enumerate(live):
                got = set()
                for h in range(a + b - 1):
                    if w[h] == w[h + 1]:
                        continue
                    p = w[:h]
                    if (mask >> (b * p.count("X") + p.count("Y"))) & 1:
                        continue
                    v = p + w[h + 1] + w[h] + w[h + 2 :]
                    if v in live:
                        got.add(live.index(v))
                assert set(adj[i]) == got
            essential = set()
            for i in range(len(live)):
                d = {i: 0}
                q = [i]
                for h in q:
                    for j in adj[h]:
                        if j not in d:
                            d[j] = d[h] + 1
                            q.append(j)
                for j in range(len(live)):
                    if j in d:
                        assert labels[i] == labels[j] and d[j] == sum(
                            x != y for x, y in zip(code[live[i]], code[live[j]])
                        )
                    else:
                        diff = [
                            k
                            for k, (x, y) in enumerate(zip(labels[i], labels[j]))
                            if x != y
                        ]
                        assert diff
                        if len(diff) == 1:
                            essential.update(diff)
            assert len(essential) == len(chosen)
            counts[len(chosen)] += 1
    return [a, b, len(graphs), sorted(counts.items())]


# Oriented normal k, cyclic order i,j. Dual edges lead from the smaller cube
# to the larger one. All exterior cubes are identified with one vertex.
def rhombus(p, k):
    i, j = (k + 1) % 3, (k + 2) % 3
    a, b = [3 * x for x in p], [3 * x for x in p]
    a[i] += 2
    a[j] += 1
    b[i] += 1
    b[j] += 2
    return ((a[0] - a[2], a[1] - a[2]), (b[0] - b[2], b[1] - b[2]))


def ends(n, p, k):
    r = list(p)
    r[k] -= 1
    return tuple(r) if p[k] else (), p if p[k] < n else ()


def cycles(n, bad):
    # Forbid an integral square chain on the bad faces. Its coordinates on
    # a dual forest vanish after adding a unique gradient per rooted tree.
    graph = defaultdict(list)
    for h, (p, k) in enumerate(bad):
        x, y = ends(n, p, k)
        graph[x].append((y, h, 1))
        graph[y].append((x, h, -1))
    base = {}
    tree = set()
    for t in graph:
        if t in base:
            continue
        base[t] = ()
        q = [t]
        for x in q:
            for y, h, sign in graph[x]:
                if y not in base:
                    tree.add(h)
                    base[y] = base[x] + ((h, sign),)
                    q.append(y)
    basis = [[] for _ in bad]
    rank = 0
    for h, (p, k) in enumerate(bad):
        if h in tree:
            continue
        x, y = ends(n, p, k)
        basis[h].append((rank, 1))
        for u, sign in ((x, 1), (y, -1)):
            for j, s in base[u]:
                basis[j].append((rank, s * sign))
        rank += 1
    return rank, dict(zip(bad, basis))


@cache
def board(n):
    pts = tuple(sorted(p for p, *_ in cells(n)))
    reader = ray_reader(n, pts)
    W = words((n, n, n))
    number = {w: i for i, w in enumerate(W)}
    readings = []
    swaps = [[] for w in W]
    areas = []
    for h, w in enumerate(W):
        e = spatial(tuple({"X": 1, "Y": 3, "Z": 6}[s] for s in w))
        areas.append(sum(x * v - y * u for (x, y), (u, v) in e))
        readings.append(reader(e))
        cnt = [0] * 3
        for l, (a, b) in enumerate(pairwise(w)):
            i = ord(a) - 88
            if a != b:
                j = ord(b) - 88
                k = 3 - i - j
                sign = 1 if (j - i) % 3 == 1 else -1
                v = w[:l] + b + a + w[l + 2 :]
                swaps[h].append((number[v], (tuple(cnt), k), sign))
            cnt[i] += 1
    faces = sorted({f for row in swaps for j, f, s in row})
    touch = {p: set() for p in pts}
    for f in faces:
        for p in rhombus(*f):
            touch[p].add(f)
    return W, pts, readings, swaps, touch, areas


def examine(n, marks):
    W, pts, readings, swaps, touch, areas = board(n)
    selected = {pts.index(p) + 1 for p in marks}
    bad = sorted(set().union(*(touch[p] for p in marks)))
    rank, charges = cycles(n, bad)
    based = [reduce_word(x for x in w if abs(x) in selected) for w in readings]
    wind = [tuple(w.count(i) - w.count(-i) for i in sorted(selected)) for w in based]
    free = [conjugacy(w) for w in based]
    potential = {0: (0,) * rank}
    labels = {}
    q = [0]
    for h in q:
        for j, f, s in swaps[h]:
            if j not in potential:
                t = list(potential[h])
                for i, e in charges.get(f, ()):
                    t[i] += s * e
                potential[j] = tuple(t)
                q.append(j)
            assert (f in charges) == (wind[h] != wind[j])
            if f not in charges:
                assert potential[h] == potential[j] and based[h] == based[j]
    assert len(potential) == len(W)
    for h in range(len(W)):
        if h in labels:
            continue
        q = [h]
        labels[h] = h
        for v in q:
            for j, f, s in swaps[v]:
                if f not in charges and j not in labels:
                    labels[j] = h
                    q.append(j)

    def bins(*cols):
        return len({tuple(c[j] for c in cols) for j in labels})

    def first(*cols):
        seen = {}
        for i, root in labels.items():
            j = seen.setdefault(tuple(c[i] for c in cols), i)
            if labels[j] != root:
                return [W[j], W[i], W[labels[j]], W[root]]
        return []

    assert bins(wind, potential) == bins(potential)
    return {
        "n": n,
        "marks": marks,
        "walks": len(W),
        "squares": len(bad),
        "dual_rank": rank,
        "area": bins(areas),
        "area_constant": bins(areas, labels) == bins(labels),
        "winding": bins(wind),
        "free": bins(free),
        "based": bins(based),
        "integral": bins(potential),
        "both": bins(potential, based),
        "positive": bins(labels),
        "miss_after_area": first(areas, potential, based),
        "miss_based": first(based),
        "miss_integral": first(potential),
        "miss_both": first(based, potential),
    }


def sweep(n, r):
    pts = board(n)[1]
    groups = Counter()
    extremes = {}
    for M in combinations(pts, r):
        z = examine(n, M)
        info = tuple(
            z[k] < z["positive"]
            for k in ["winding", "free", "based", "integral", "both"]
        ) + (bool(z["miss_after_area"]),)
        groups[info] += 1
        if info not in extremes or z["positive"] > extremes[info]["positive"]:
            extremes[info] = z
    return [n, r, [[l, groups[l], extremes[l]] for l in sorted(groups)]]


def lift(n, face_set):
    # The line through the centroid in direction (1,1,1) projects to a point.
    # It crosses one connected interval of the cube. All crossings are in
    # positive normal direction, starting and ending at the exterior vertex.
    x = ()
    chain = []
    for f in sorted(face_set, key=lambda t: sum(t[0])):
        a, b = ends(n, *f)
        assert x == a
        chain.append((f, b))
        x = b
    assert not x and len({y for _, y in chain}) == len(chain)
    return chain


def maximal(P, N):
    def rec(selected, P, X):
        if not (P | X):
            yield selected
            return
        pivot = max(P | X, key=lambda j: len(P & N[j]))
        for v in sorted(P - N[pivot]):
            yield from rec(selected | {v}, P & N[v], X & N[v])
            P = P - {v}
            X = X | {v}

    yield from rec(set(), P, set())


def path_integrals(n):
    W, _pts, _R, S, _F, _areas = board(n)
    out = {0: Counter()}
    q = [0]
    for i in q:
        for j, f, s in S[i]:
            if j not in out:
                z = out[i].copy()
                z[f] += s
                out[j] = z
                q.append(j)
    return [out[i] for i in range(len(W))]


def all_masks(n):
    W, pts, R, S, F, _areas = board(n)
    lifts = [lift(n, F[p]) for p in pts]
    rows = path_integrals(n)
    pre = []
    for row in rows:
        a = []
        for chain in lifts:
            t = 0
            d = {}
            for f, c in chain:
                t += row[f]
                d[c] = t
            a.append(d)
        pre.append(a)
    totals = Counter()
    first = None

    def clash(i, j, selected):
        def read(i):
            return reduce_word(x for x in R[i] if abs(x) - 1 in selected)

        a, b = read(i), read(j)
        return reduce_word((*a, *[-s for s in reversed(b)]))

    for i, j in combinations(range(len(W)), 2):
        t = {
            p: {x: u - pre[j][p][x] for x, u in d.items()}
            for p, d in enumerate(pre[i])
            if d[()] == pre[j][p][()]
        }
        N = {p: set() for p in t}
        for p, q in combinations(t, 2):
            if all(t[p][x] == t[q][x] for x in t[p].keys() & t[q].keys()):
                N[p].add(q)
                N[q].add(p)
        seen = set()

        def visit(selected, seen=seen, i=i, j=j):
            nonlocal first
            if selected in seen:
                return
            seen.add(selected)
            totals["tested"] += 1
            r = clash(i, j, selected)
            if r:
                totals["split"] += 1
                for p in sorted({abs(k) - 1 for k in r}):
                    visit(selected - {p})
                return
            banned = set().union(*(F[pts[p]] for p in selected))
            reached = {i}
            queue = [i]
            for a in queue:
                if j in reached:
                    break
                for b, f, s in S[a]:
                    if b not in reached and f not in banned:
                        reached.add(b)
                        queue.append(b)
            if j not in reached:
                totals["failed"] += 1
                if first is None or len(selected) < len(first[2]):
                    first = [W[i], W[j], [pts[p] for p in sorted(selected)]]
            else:
                totals["joined"] += 1

        for opt in maximal(set(t), N):
            totals["maximal"] += 1
            visit(frozenset(opt))
    return dict(totals), first


MARKS = ((-7, -5), (-2, -1), (-7, -2))
PAIR = ("YZZZYXXYX", "ZYZZYXXXY")


def detour(n, marks, pair, extra):
    _W, _pts, _R, _S, F, _areas = board(n)
    bad = set().union(*(F[p] for p in marks))
    a, b = pair

    def changes(w):
        p = [0] * 3
        for l, v in enumerate(w):
            h = ord(v.upper()) - 88
            if len(w) < len(a) + 2 * extra:
                for i, x in enumerate("XYZ"):
                    if p[i] < n:
                        yield w[:l] + x + x.lower() + w[l:]
                    if p[i] > 0:
                        yield w[:l] + x.lower() + x + w[l:]
            d = 1 if v.isupper() else -1
            if l + 1 < len(w):
                y = w[l + 1]
                j = ord(y.upper()) - 88
                if h == j:
                    if v != y:
                        yield w[:l] + w[l + 2 :]
                else:
                    t = p.copy()
                    t[h] -= int(d < 0)
                    t[j] -= int(y.islower())
                    if (tuple(t), 3 - h - j) not in bad:
                        yield w[:l] + y + v + w[l + 2 :]
            p[h] += d
        if len(w) < len(a) + 2 * extra:
            for x in "XYZ":
                yield w + x.lower() + x

    q = [a]
    tree = {a: None}
    for w in q:
        if w == b:
            break
        for x in changes(w):
            if x not in tree:
                tree[x] = w
                q.append(x)
    path = []
    if b in tree:
        while b is not None:
            path.append(b)
            b = tree[b]
    return len(q), path[::-1]


def inverse(w):
    return tuple(-s for s in reversed(w))


def free_labels(n, marks):
    def edge(p, k):
        return "".join(map(str, p)) + chr(88 + k)

    def step(p, k):
        return tuple(x + (j == k) for j, x in enumerate(p))

    bad = set().union(*(board(n)[4][p] for p in marks))
    gen = {}
    squares = []
    for p in product(range(n + 1), repeat=3):
        for k in range(3):
            if p[k] < n:
                gen[edge(p, k)] = () if not any(p[k + 1 :]) else (len(gen) + 1,)
            i, j = (k + 1) % 3, (k + 2) % 3
            if (p, k) not in bad and max(p[i], p[j]) < n:
                squares.append(
                    (edge(p, i), edge(step(p, i), j), edge(step(p, j), i), edge(p, j))
                )

    def rel(s):
        a, b, c, d = s
        return reduce_word(gen[a] + gen[b] + inverse(gen[c]) + inverse(gen[d]))

    while True:
        todo = sorted((r for s in squares if (r := rel(s))), key=len)
        if not todo:
            break
        pair = next(
            (
                (r, i)
                for r in todo
                for i, x in enumerate(r)
                if r.count(x) + r.count(-x) == 1
            ),
            None,
        )
        if pair is None:
            break
        r, i = pair
        key = r[i]
        rhs = inverse(r[i + 1 :] + r[:i])
        subs = {key: rhs, -key: inverse(rhs)}
        gen = {
            a: reduce_word(y for x in w for y in subs.get(x, (x,)))
            for a, w in gen.items()
        }
    return todo, {a: w for a, w in gen.items() if w}


def read_free(gen, w):
    return reduce_word(x for a in walk(w) for x in gen.get(a, ()))


def spelling(n, marks, pair):
    W, _pts, _R, _S, F, _areas = board(n)
    rows = path_integrals(n)
    a, b = pair
    z = rows[W.index(a)].copy()
    z.subtract(rows[W.index(b)])
    field = {(): 0}
    for v in marks:
        s = 0
        for f, c in lift(n, F[v]):
            s += z[f]
            assert field.setdefault(c, s) == s
    # z represents the path from b to a. Subtract the prescribed gradients.
    h = {}
    for f in set().union(*F.values()):
        u, v = ends(n, *f)
        r = z[f] + field.get(u, 0) - field.get(v, 0)
        if r:
            assert f not in set().union(*(F[p] for p in marks))
            h[f] = r
    return [[*p, k, s] for (p, k), s in sorted(h.items())]


def certificate():
    W, _pts, _R, S, F, _areas = board(3)
    r, gen = free_labels(3, MARKS)
    assert not r
    perms = {113: (1, 0, 2), 22: (0, 2, 1)}

    def act(w):
        p = (0, 1, 2)
        for t in w:
            if abs(t) in perms:
                p = tuple(perms[abs(t)][j] for j in p)
        return p

    values = [read_free(gen, w) for w in W]
    answers = list(map(act, values))
    bad = set().union(*(F[p] for p in MARKS))
    for k, row in enumerate(S):
        for j, f, s in row:
            if f not in bad:
                assert values[k] == values[j] and answers[k] == answers[j]
    table = examine(3, MARKS)
    assert table["positive"] == len(set(values))
    trial = {
        11: (3, 0, 2, 1, 4),
        22: (1, 0, 2, 4, 3),
        32: (0, 3, 4, 2, 1),
        113: (1, 2, 3, 4, 0),
    }

    def five(w):
        p = tuple(range(5))
        for t in w:
            x = trial[abs(t)]
            p = tuple(x[j] if t > 0 else x.index(j) for j in p)
        return p

    assert len(set(map(five, values))) == 22
    assert {(), (-113,), (113,), (113, 113), (113, 113, 113)} <= set(values)
    table["five"] = {str(k): x for k, x in trial.items()}
    pair = table["miss_after_area"][:2]
    assert pair == list(PAIR)
    assert len({answers[W.index(w)] for w in PAIR}) == 2
    table.update(
        {
            "free_charges": gen,
            "filling": spelling(3, MARKS, PAIR),
            "permutations": [answers[W.index(w)] for w in PAIR],
            "priced": len(set(answers)),
            "free_group_classes": len(set(values)),
            "one_backtrack": detour(3, MARKS, PAIR, 1),
        }
    )
    return table


def run(times, inputs):
    census = [sweep(n, r) for n, m in ((1, 6), (2, 3), (3, 2)) for r in range(1, m + 1)]
    counts = [all_masks(n) for n in (1, 2)]
    assert all(x is None for d, x in counts)
    return {
        "grid_masks": [strips(2, 2), strips(3, 2)],
        "census": census,
        "all_masks": counts,
        "opposites": [examine(n, ((-2, -1), (2, 1))) for n in (2, 3)],
        "failure": certificate(),
    }
