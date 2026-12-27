"""Positive swap components, additive measurements, and cancellation."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, pairwise, product
from math import comb

from sympy import ZZ, Matrix
from sympy.matrices.normalforms import hermite_normal_form, smith_normal_form


def plus(p, a):
    return "".join(str(int(x) + (c == a)) for x, c in zip(p, "XYZ"))


def walk(word):
    p = "000"
    out = []
    for a in word:
        out.append(p + a)
        p = plus(p, a)
    return tuple(out)


@cache
def words(shape):
    if not sum(shape):
        return ("",)
    return tuple(
        a + v
        for i, a in enumerate("XYZ")
        if shape[i]
        for v in words(tuple(x - (i == j) for j, x in enumerate(shape)))
    )


def neighbours(w):
    for i in range(len(w) - 1):
        if w[i] != w[i + 1]:
            yield w[:i] + w[i + 1] + w[i] + w[i + 2 :], i


def edges(shape):
    return {w: walk(w) for w in words(shape)}


def parts(W):
    cls = {}
    for w in W:
        if w in cls:
            continue
        cls[w] = w
        q = [w]
        for a in q:
            for b, _ in neighbours(a):
                if b in W and b not in cls:
                    q.append(b)
                    cls[b] = w
    return cls


def route(W, u, v):
    steps = {u: [u]}
    q = [u]
    for a in q:
        if a == v:
            return steps[a]
        for b, _ in neighbours(a):
            if b in W and b not in steps:
                steps[b] = [*steps[a], b]
                q.append(b)
    return []


def legal(paths, blocked):
    # Occupancy entries use xyz, arc entries use xyz followed by the action.
    return {
        w: p
        for w, p in paths.items()
        if not any(t in blocked or t[:3] in blocked for t in p)
    }


def rectangles(W, C):
    cuts = defaultdict(list)
    for w, p in W.items():
        for i in range(3, len(p) - 2):
            cuts[p[i][:3]].append((w[:i], w[i:]))
    keys = sorted(set(C.values()))
    rows = set()
    for lists in cuts.values():
        prefixes, suffixes = (sorted(set(z)) for z in zip(*lists))
        # Anchored rectangle relations generate all others by subtraction.
        for u, v in product(prefixes[1:], suffixes[1:]):
            a, b = prefixes[0], suffixes[0]
            cnt = Counter([C[a + b], C[u + v]])
            cnt.subtract([C[a + v], C[u + b]])
            if any(cnt.values()):
                rows.add(tuple(cnt[k] for k in keys))
    return keys, sorted(rows)


def classify(W):
    C = parts(W)
    keys, rows = rectangles(W, C)
    if not rows:
        return len(keys), len(keys), ()
    return len(keys), *lattice(tuple(rows))


@cache
def lattice(rows):
    # Reduce unit vectors modulo the exact column lattice.
    M = Matrix(rows).T
    H = hermite_normal_form(M)

    def normal(v):
        for j in reversed(range(H.cols)):
            col = H[:, j]
            i = max(k for k in range(H.rows) if col[k])
            v = v - col * (v[i] // col[i])
        return tuple(v)

    torsion = tuple(
        abs(int(x)) for x in smith_normal_form(M, domain=ZZ).diagonal() if abs(x) > 1
    )
    return len({normal(v) for v in Matrix.eye(H.rows).columnspace()}), torsion


def arc_boundary(w):
    return Counter(walk(w))


def witness(shape, bans, u, v, other):
    paths = edges(shape)
    W = legal(paths, bans)
    cls = parts(W)
    p, q = other + u[3:], other + v[3:]
    assert u[:3] == v[:3] and cls[u] != cls[v]
    proof = route(W, p, q)
    assert proof
    filling = Counter()
    for a, b in pairwise(proof):
        j = next(i for k, i in neighbours(a) if k == b)
        before = walk(a)[j][:3]
        x, y = a[j : j + 2]
        filling[before + "".join(sorted((x, y)))] += 1 if x < y else -1
    signed = Counter()
    for key, m in filling.items():
        x, y = key[-2:]
        start = key[:3]
        for e in (start + x, plus(start, x) + y):
            signed[e] += m
        for e in (start + y, plus(start, y) + x):
            signed[e] -= m
    signed.update(arc_boundary(v))
    assert signed == arc_boundary(u)
    repairs = []
    for k in range(len(bans) + 1):
        for paid in combinations(bans, k):
            R = legal(paths, set(bans) - set(paid))
            repairs.append(
                {
                    "allowed": paid,
                    "component_sizes": sorted(Counter(parts(R).values()).values()),
                    "route": route(R, u, v),
                }
            )
    return {
        "shape": shape,
        "forbid": bans,
        "words": [u, v],
        "classes": [[w for w in W if cls[w] == i] for i in sorted(set(cls.values()))],
        "class_count_additive_count_torsion": classify(W),
        "integer_filling": dict(sorted(filling.items())),
        "cancellation_route": proof,
        "relaxations": repairs,
    }


def candidates():
    paths = edges((2, 2, 2))
    E = set().union(*paths.values())
    start = sorted(e for e in E if "2" not in e[:3] and e["XYZ".index(e[3])] == "0")
    end = sorted(e for e in E if "0" not in e[:3])
    assert len(start) == len(end) == 12
    needed = []
    for group, i in ((start, 0), (end, 3)):
        lists = []
        for pair in combinations(group, 2):
            V = legal(paths, set(pair))
            if (
                len(
                    set(
                        parts(
                            {w[i : i + 3] for w in V if set(w[i : i + 3]) == set("XYZ")}
                        ).values()
                    )
                )
                > 1
            ):
                lists.append(pair)
        needed.append(lists)
    return paths, E, needed


def double_cuts(shape):
    paths = edges(shape)
    sites = sorted({p[3][:3] for p in paths.values()})
    ans = {}
    for s in sites:
        halves = []
        for i in (0, 3):
            half = {
                w[i : i + 3]: p[i : i + 3] for w, p in paths.items() if p[3][:3] == s
            }
            listing = []
            for e in sorted(set().union(*half.values())):
                if len(set(parts(legal(half, {e})).values())) >= 2:
                    listing.append(e)
            halves.append(listing)
        for a, b in product(*halves):
            W = legal(paths, {a, b})
            ans[a, b] = [s, sorted(Counter(parts(W).values()).values()), classify(W)]
    return {
        "shape": shape,
        "all": comb(len(set().union(*paths.values())), 2),
        "live": [[list(k), *v] for k, v in sorted(ans.items())],
    }


def shortest_cuts():
    paths, E, needed = candidates()
    cnt = Counter()
    for x, y in product(*needed):
        cnt[classify(legal(paths, set(x + y)))] += 1
    return {
        "all": comb(len(E), 4),
        "necessary_cuts_per_half": list(map(len, needed)),
        "tested": [[a, b, list(t), m] for (a, b, t), m in sorted(cnt.items())],
    }


def pair_profile(w):
    names = [a + str(w[:i].count(a)) for i, a in enumerate(w)]
    return frozenset(
        a + b for i, a in enumerate(names) for b in names[i + 1 :] if a[0] < b[0]
    )


def pair_visibility(W):
    """Missing cells are exactly those with no allowed square in any lift."""
    inv = {w: pair_profile(w) for w in W}
    crossed = set()
    for w in W:
        for v, _ in neighbours(w):
            if v in W:
                change = inv[w] ^ inv[v]
                assert len(change) == 1
                crossed.update(change)
    C = parts(W)
    names = sorted(set(C.values()))
    questions = sorted(set().union(*inv.values()) - crossed)
    states = {tuple(z in inv[w] for z in questions) for w in names}
    return len(names), len(states), sorted(crossed)


def vertex_sweep(shape):
    paths = edges(shape)
    sites = sorted({e[:3] for steps in paths.values() for e in steps[1:]})
    words = list(paths)
    codes = [pair_profile(w) for w in words]
    pairs = sorted(set().union(*codes))
    m = [sum(1 << pairs.index(x) for x in c) for c in codes]
    moves = [
        [(words.index(v), 1 << words.index(v)) for v, _ in neighbours(w)] for w in words
    ]
    killed = [
        sum(1 << i for i, w in enumerate(words) if any(e[:3] == s for e in paths[w]))
        for s in sites
    ]
    dead = [0]
    for b in killed:
        dead.extend(t | b for t in dead.copy())
    full = (1 << len(words)) - 1
    tally = Counter()
    for subset, t in enumerate(dead):
        live = full ^ t
        if not live:
            continue
        vis = live
        ids = []
        crossed = 0
        while vis:
            i = (vis & -vis).bit_length() - 1
            q = [i]
            ids.append(m[i])
            vis ^= 1 << i
            for j in q:
                for k, bit in moves[j]:
                    if bit & live:
                        crossed |= m[j] ^ m[k]
                        if bit & vis:
                            vis ^= bit
                            q.append(k)
        assert len({x & ~crossed for x in ids}) == len(ids), (shape, subset)
        tally[len(ids)] += 1
    return {
        "shape": shape,
        "all": len(dead),
        "accepting_components": sorted(tally.items()),
    }


def two_chains(a, b):
    # Every trim graph is an arc union of accepting paths.
    W = edges((a, b, 0))
    sets = {frozenset()}
    for p in W.values():
        sets.update([s.union(p) for s in sets])
    hist = Counter()
    longest = 0
    for union in sets:
        if not union:
            continue
        q = {w: p for w, p in W.items() if union.issuperset(p)}
        n, m, _ = pair_visibility(q)
        assert n == m
        hist[n] += 1
        for u, v in combinations(q, 2):
            r = route(q, u, v)
            if r:
                diff = pair_profile(u) ^ pair_profile(v)
                assert len(r) - 1 == len(diff)
                longest = max(longest, len(diff))
    return {
        "shape": [a, b],
        "nonempty": len(sets) - 1,
        "all_edge_sets": 2 ** (2 * a * b + a + b),
        "components": sorted(hist.items()),
        "max_swaps": longest,
    }


def run(times, inputs):
    # Single forbidden vertex and a cut that requires all three coordinates.
    paths = edges((2, 2, 2))
    allone = sorted({e[:3] for p in paths.values() for e in p[1:]})
    assert all(classify(legal(paths, {b})) == (1, 1, ()) for b in allone)
    tri = legal(paths, {"011", "101"})
    n, m, cross = pair_visibility(tri)
    assert (n, m, len(cross)) == (2, 1, 12)
    C = parts(tri)
    assert len({(i, w[0] == "Z") for w, i in C.items()}) == 2
    cube = witness(
        (2, 2, 2), ("000X", "010Z", "221Z", "111Z"), "YXZXZY", "YXZYZX", "ZXY"
    )
    cap = witness((3, 3, 1), ("100", "011", "221"), "ZXYXXYY", "ZXYYYXX", "YXZ")
    return {
        "two_chain": [two_chains(2, 2), two_chains(3, 2)],
        "smaller_vertex_shapes": [
            vertex_sweep(g) for g in ((1, 1, 1), (2, 1, 1), (2, 2, 1), (3, 1, 1))
        ],
        "three_site": {
            "single_holes": len(allone),
            "joint_component_sizes": sorted(Counter(C.values()).values()),
            "reversible_pairs": cross,
            "classes_by_arc": classify(tri),
        },
        "double_arc_census": [
            double_cuts(s) for s in ((4, 1, 1), (3, 2, 1), (2, 2, 2))
        ],
        "minimal": witness((2, 2, 2), ("100Y", "211Y"), "XXYYZZ", "XXYZZY", "YXX"),
        "central_four_arc_census": shortest_cuts(),
        "arc": cube,
        "capacity": cap,
    }
