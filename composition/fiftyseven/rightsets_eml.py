"""Minimum-width third dates, conditional on the old placements at dates one and two."""

from collections import Counter, defaultdict
from functools import cache
from itertools import pairwise, product

from ..fiftyfive.seedlookup import swap
from ..fiftysix.idleclocks import ideals
from .rightsets import read


def calendar(common):
    T = read("seedlookup", 55)["shared" if common else "persistent"]
    labels = dict(
        zip(
            "abcdefghijklmno",
            [20, 21, 23, 25, 27, 30, 32, 35, 38, 42, 44, 45, 49, 53, 55],
            strict=True,
        )
    )
    table = {(v, i): w for v, i, w in T["table"]}
    H = ideals()[0]
    D = {}
    count = [Counter() for _ in range(5)]
    for h in range(5):
        for seed, word in product(range(1 + common), H[h]):
            path = ["a" if seed else "c"]
            c = T["start"][seed]
            D[path[0]] = c
            for j in word:
                ch = swap(j) if seed else j
                path.append("".join(sorted(path[-1] + ch)))
                c = table[c, labels[ch]]
                assert D.setdefault(path[-1], c) == c
            count[h][tuple(path)] += 1
    return D, count, T["width"]


def setup(common):
    D, H, w = calendar(common)

    def billed(P):
        return sum((D[i] ^ D[j]).bit_count() for i, j in pairwise(P))

    before = sum(n * billed(P) for V in H[:3] for P, n in V.items())
    steps = {
        (D[p[-2]], (set(p[-1]) - set(p[-2])).pop()): D[p[-1]] for V in H[1:3] for p in V
    }
    A = defaultdict(set)
    last = defaultdict(Counter)
    for p, n in H[3].items():
        src = D[p[2]]
        k = (src, (set(p[3]) - set(p[2])).pop())
        A[p[3]].add((src, billed(p[:3]), k))
    for p, n in H[4].items():
        last[p[-1]][p[3], (set(p[4]) - set(p[3])).pop(), D[p[2]], billed(p[:3])] += n
    domains = {}
    for i, parents in A.items():
        domains[i] = {
            v
            for v in range(1 << w)
            if all(
                (src ^ v).bit_count() + b <= 3 and steps.get(k, v) == v
                for src, b, k in parents
            )
        }
        assert D[i] in domains[i]
    return D, H, w, before, steps, A, last, domains


def narrow(common, g):
    import numpy as np
    from scipy.optimize import linear_sum_assignment

    D, H, w, before, steps, A, last, domains = setup(common)
    infinity = 1000000

    @cache
    def domain(v, b):
        return frozenset(x for x in range(1 << w) if (x ^ v).bit_count() <= 4 - b)

    active = sorted(last)
    matrix = np.zeros((len(active), 1 << w), dtype=np.int32) + infinity
    count = Counter()

    def solve(prefix, record=False):
        fixed = dict(steps)
        for word, L in A.items():
            for _, _, k in L:
                assert fixed.setdefault(k, prefix[word]) == prefix[word]
        base = before + sum(
            n * sum((prefix[i] ^ prefix[j]).bit_count() for i, j in pairwise(path))
            for path, n in H[3].items()
        )
        matrix.fill(infinity)
        for row, t in enumerate(active):
            allowed = None
            weights = Counter()
            for (p, l, x, b), n in last[t].items():
                v = prefix[p]
                z = domain(v, b + (x ^ v).bit_count())
                if (v, l) in fixed:
                    z = z & {fixed[v, l]}
                allowed = z if allowed is None else allowed & z
                if not allowed:
                    count["empty"] += 1
                    return
                base += n * (b + (x ^ v).bit_count())
                weights[v] += n
            for y in allowed:
                matrix[row, y] = sum(
                    z * (y ^ v).bit_count() for v, z in weights.items()
                )
        I, J = linear_sum_assignment(matrix)
        price = base + int(matrix[I, J].sum())
        if price >= infinity:
            count["hall"] += 1
            return
        count["feasible"] += 1
        return price, dict(zip(active, map(int, J), strict=True))

    start = solve(D)

    assert start[0] == (12322 if common else 6144)
    used = {v: k for k, v in D.items() if k in domains}
    assert len(used) == len(domains)
    scores = Counter()
    bestprice = 10**9
    best = None
    late = []
    for i, arr in sorted(domains.items()):
        for value in sorted(arr - {D[i]}):
            P = {i: value}
            if value in used:
                j = used[value]
                if i >= j or D[i] not in domains[j]:
                    continue
                P[j] = D[i]
            z = solve(D | P)
            if z and z[0] < start[0]:
                fixed = defaultdict(list)

                def point(name):
                    return g.base ^ sum(1 << g.letter[a] for a in name)

                for t, v in (D | P).items():
                    if len(t) < 5:
                        fixed[v].append(point(t))
                result = reduce_matrix(
                    g, fixed, [[point(t)] for t in active], matrix.copy(), range(1 << w)
                )
                base = z[0] - sum(
                    int(matrix[row, z[1][name]]) for row, name in enumerate(active)
                )
                late.append([P, base, result])
            if z:
                scores[z[0]] += 1
                if z[0] < bestprice:
                    bestprice = z[0]
                    best = [P, {x: v for x, v in z[1].items() if v != D[x]}]
    return {
        "control": start[0],
        "late": late,
        "counts": dict(count),
        "scores": sorted(scores.items()),
        "best": best,
    }


def unseeded(g):
    from ..fiftyfive import fourthlight as lv

    E = lv.Extension(g)
    D = read("cycleprice")["proof"]["codes"]
    frame = {x: D[lv.name(g, x)] for B in g.dates for x in B}
    visible = {lv.name(g, x) for x in g.dates[-1]}
    invisible = set(E.old) - visible
    import numpy as np
    from scipy.optimize import linear_sum_assignment

    # Admit every old code absent at date four. First forget ALL mixed
    # prefix collisions, then impose update consistency on physical masks.
    H, Q, N = E.rows[-1]
    T = np.array([D[x] for x in E.old])
    slots = np.array(sorted(set(range(128)) - {D[x] for x in visible & set(E.old)}))
    i = H[:, -1] >= 63
    H, Q, N = H[i], Q[i], N[i]
    p = T[H[:, :-1]]
    F = E.dist[p[:, 1:], p[:, :-1]].sum(1)
    d = E.dist[p[:, -1, None], slots]
    A = np.zeros((63, len(slots)), dtype=np.int64)
    C = d * N[:, None]
    C[d + F[:, None] + Q[:, None] > 12] = 1000000
    np.add.at(A, H[:, -1] - 63, C)
    r, j = linear_sum_assignment(A)
    constant = 11949
    legal = constant + int(A[r, j].sum())
    assert legal <= 14105

    shared = {E.new[k]: int(slots[a]) for k, a in enumerate(j)}
    fixed = defaultdict(list)
    arr = defaultdict(list)
    for x in frame:
        name = lv.name(g, x)
        if name in E.old:
            fixed[D[name]].append(x)
        else:
            arr[name].append(x)
    late = reduce_matrix(g, fixed, [arr[name] for name in E.new], A, slots)

    U = {E.new[k]: int(slots[a]) for k, a in enumerate(late[-1])}

    # Respect the LV fallback at every physical mask. A simultaneous
    # letter at two equal codes forces equality of the successors.
    def key(x):
        word = lv.name(g, x)
        if word in D:
            return word
        short = word.replace("k", "")
        return short if short in D else "*"

    delta = {x: {} for x in [*D, "*"]}
    for x, k, y in g.edges:
        assert delta[key(x)].setdefault(k, key(y)) == key(y)
    old = {D[x]: x for x in invisible}
    aliases = {
        (x, old[v]): (i, j)
        for i, x in enumerate(E.new)
        for j, v in enumerate(slots)
        if v in old and A[i, j] < 1000000
    }
    rules = {}
    for pair, (i, j) in aliases.items():
        seen = set()
        todo = [pair]
        while todo:
            x, y = todo.pop()
            if x == y:
                continue
            if (x, y) not in aliases:
                x, y = y, x
            if (x, y) not in aliases:
                break
            if (x, y) in seen:
                continue
            seen.add((x, y))
            todo.extend((v, delta[y][k]) for k, v in delta[x].items() if k in delta[y])
        else:
            rules[i, j] = sorted(aliases[p] for p in seen)
            continue
        A[i, j] = 1000000
    visited = Counter()

    def opt(M):
        r, j = linear_sum_assignment(M)
        fee = constant + int(M[r, j].sum())
        visited["calls"] += 1
        if fee >= 1000000:
            return (fee, [])
        for i, col in enumerate(j):
            L = rules.get((i, col), ())
            if any(j[p] != q for p, q in L):
                no = M.copy()
                no[i, col] = 1000000
                yes = M.copy()
                for p, q in L:
                    yes[p, :q] = 1000000
                    yes[p, q + 1 :] = 1000000
                return min(opt(no), opt(yes))
        return fee, [int(slots[a]) for a in j]

    price, word = opt(A)
    W = D | dict(zip(E.new, word, strict=True))
    winner = lv.certify(g, {"codes": W, "total": price}, 19)
    pairs = [[x, old[W[x]], W[x]] for x in E.new if W[x] in old]
    return {
        "final": winner,
        "pairs": pairs,
        "visited": dict(visited),
        "allowed": len(rules),
        "invisible": sorted(invisible),
        "bound": legal,
        "late": late,
        "suggested": U,
        "changes": {x: s for x, s in shared.items() if D[x] != s},
    }


def close(right, groups):
    parent = {}
    own = {}
    todo = []
    for group in groups:
        todo.extend((group[0], x) for x in group[1:])

    def root(q):
        while q in parent:
            q = parent[q]
        return q

    while todo:
        a, b = todo.pop()
        x, y = root(a), root(b)
        if x == y:
            continue
        L = own.setdefault(x, dict(right[x]))
        R = own.pop(y, right[y])
        parent[y] = x
        for j, t in R.items():
            if j in L:
                todo.append((L[j], t))
            else:
                L[j] = t
    return root, own


def reduce_matrix(g, fixed, rows, matrix, slots):
    # The same prefix value and the same terminal row may occur on
    # several physical masks. Force complete closure of these first.
    import numpy as np
    from scipy.optimize import linear_sum_assignment

    edges = {x: g.next[x] for x in g.nodes}
    root, own = close(edges, list(fixed.values()) + rows)
    Q = {
        x: {k: root(y) for k, y in own.get(x, edges[x]).items()}
        for x in edges
        if root(x) == x
    }
    inv = {root(nodes[0]): int(v) for v, nodes in fixed.items()}
    J = [root(nodes[0]) for nodes in rows]
    if len(inv) != len(fixed) or len(set(J)) != len(J):
        return None
    W = {int(v): i for i, v in enumerate(slots)}

    def valid(merge):
        r, _ = close(Q, merge)
        codes = {r(x): v for x, v in inv.items()}
        if len(codes) != len(inv):
            return False
        names = [r(x) for x in J]
        if len(set(names)) != len(J):
            return False
        return all(
            x not in codes or (codes[x] in W and matrix[i, W[codes[x]]] < 1000000)
            for i, x in enumerate(names)
        )

    tests = 0
    bad = 0
    for x, v in inv.items():
        if v not in W:
            continue
        col = W[v]
        for i in np.flatnonzero(matrix[:, col] < 1000000):
            tests += 1
            if not valid([(x, J[i])]):
                matrix[i, col] = 1000000
                bad += 1
    r, s = linear_sum_assignment(matrix)
    best = int(matrix[r, s].sum())
    alias = {v: x for x, v in inv.items()}
    final = [
        (J[i], alias[int(slots[j])]) for i, j in enumerate(s) if int(slots[j]) in alias
    ]
    return [tests, bad, best, valid(final), list(map(int, s))]


def run():
    from ..fiftyfive import fourthlight as lv

    g = lv.extend()
    return {
        "persistent": narrow(False, g),
        "shared": narrow(True, g),
        "unseeded": unseeded(g),
    }
