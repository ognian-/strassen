"""The fixed two-factor plane at word 48. All signed path states and their pair circulation lattice."""

from collections import Counter, defaultdict
from itertools import combinations, pairwise, product

from .stock import Language, physical, step, stock, target


def analyze(lang, T, k, j, pair, v, h, bank=None, selector=None):
    assert (k, j) == (5, 8)
    tags = tuple(range(-9, 10))
    names = [x for x in tags if abs(x) not in (4, 7)]

    def term(*keys):
        return v[:2] + (tuple(keys.count(i) - keys.count(-i) for i in range(1, 10)),)

    def path(a, b):
        return term(4, -a), term(a, -b), term(b, 7)

    root = (3, -1)
    triples = {
        (a, b): path(a, b) for a, b in product(names, repeat=2) if abs(a) != abs(b)
    }
    bytriple = {frozenset(Z): u for u, Z in triples.items()}
    assert len(triples) == len(bytriple) == 196
    fixed = h.difference(triples[root])
    assert v == term(-4, -7) and v in fixed and not h.issuperset(T[j][0])
    face = lambda x: stock.s.column(x)[:2] == stock.s.column(v)[:2]
    assert not any(face(x) for x in (fixed - {v}) | lang.protected | set(T[j][0]))

    def add(a, b):
        return tuple(x + y for x, y in zip(a, b, strict=True))

    rhs = term(4, 7)[2]
    # Independent exhaustion over raw signed values without assuming paths.
    inventory = {x: v[:2] + (x,) for x in lang.near}
    totals = set()
    for x, y in combinations(inventory, 2):
        z = tuple(w - i - k for w, i, k in zip(rhs, x, y, strict=True))
        if z not in inventory:
            continue
        row = frozenset(inventory[i] for i in (x, y, z))
        if len(set(map(stock.s.column, row | fixed))) == len(fixed) + 3:
            totals.add(row)
    assert totals == set(bytriple)
    P = {}
    ids = {}
    for u, Z in triples.items():
        for axis in (0, 1):
            take = tuple(sorted(Z[axis : axis + 2]))
            assert take not in ids
            P[u, axis] = take
            ids[take] = u, axis

    def axis(p, q):
        assert (p[0] == q[0]) ^ (p[1] == q[1])
        return int(p[0] == q[0])

    table = {}
    loops = 0
    for u, Z in triples.items():
        live = fixed | set(Z)
        for x, y in combinations(Z, 2):
            for take, out in stock.s.joins(x, y):
                mid = step(live, (take, out))
                if not mid:
                    continue
                (z,) = out
                assert z[2] == add(x[2], y[2]) and take in ids
                for ret in lang.returns(z):
                    if any(t[:2] != v[:2] for t in ret):
                        continue
                    nxt = step(mid, (out, ret))
                    if not nxt:
                        continue
                    a = bytriple[nxt - fixed]
                    if u == a:
                        assert ret == take
                        loops += 1
                        continue
                    d = axis(u, a)
                    assert (take, ret) == (P[u, d], P[a, d])
                    assert (u, a) not in table
                    table[u, a] = [(j, take, out), (j, out, ret)]
    assert set(table) == {
        (u, a)
        for u, a in product(triples, repeat=2)
        if sum(x == y for x, y in zip(u, a, strict=True)) == 1
    }
    degree = Counter(x for x, y in table)
    classes = Counter()
    witness = []
    pivots = set()
    routes = defaultdict(dict)
    endpoint = target(lang.live, T)

    def test(seq):
        code = Counter()
        ops = [(k, pair, (v,))]
        for u, w in pairwise(seq):
            d = axis(u, w)
            code[u] += 1 - d
            code[w] -= 1 - d
            ops.extend(table[u, w])
        ops.append((j, (v,), pair))
        word, goal, peak, perm, _ = lang.replay(T, k, ops)
        assert not perm and peak == 31 and goal == endpoint
        delta = Counter(a for _, a, b in ops if len(a) == 2)
        delta.subtract(b for _, a, b in ops if len(b) == 2)
        assert all(
            delta[P[u, d]] == (-1) ** d * code[u] for u in triples for d in (0, 1)
        )
        assert not any(c for t, c in delta.items() if t not in ids)
        assert word not in routes[goal]
        routes[goal][word] = (len(seq), j)
        return code

    def submit(seq, pivot):
        assert seq[0] == seq[-1] == root
        h = len(seq) - 1
        a = test(seq)
        b = test(seq[::-1])
        assert all(a[u] == -b[u] for u in triples)
        assert abs(a[pivot]) == 1
        for seq1, p1, z in witness:
            assert not dict(z).get(pivot)
        assert pivot not in pivots
        pivots.add(pivot)
        for i in names:
            assert sum(t for (a0, b0), t in a.items() if a0 == i) == 0
            assert sum(t for (a0, b0), t in a.items() if b0 == i) == 0
        witness.append((seq, pivot, sorted((u, v) for u, v in a.items() if v)))
        classes[h] += 1

    a, b = root
    for h0 in (4, 5, 6):
        for x, y in triples:
            if x == a or y == b:
                continue
            if (x, b) in triples and (a, y) in triples:
                if h0 == 4:
                    submit([root, (x, b), (x, y), (a, y), root], (x, y))
            elif (a, y) in triples:
                if h0 == 5 and y:
                    submit([root, (a, 0), (x, 0), (x, y), (a, y), root], (x, y))
            elif (x, b) in triples:
                if h0 == 5 and x:
                    submit([root, (0, b), (0, y), (x, y), (x, b), root], (x, y))
            else:
                if h0 == 6:
                    submit([root, (a, 0), (x, 0), (x, y), (0, y), (0, b), root], (x, y))
    left = set(triples) - pivots
    assert len(left) == 29
    # Leaf peeling is an integral injectivity proof on the complementary tree.
    peel = []
    while left:
        u, d = next(
            (u, d)
            for u in sorted(left)
            for d in (0, 1)
            if sum(v[d] == u[d] for v in left) == 1
        )
        peel.append((u, d))
        left.remove(u)
    combined = [root] + [p for seq, pivot, z in witness for p in seq[1:]]
    test(combined)
    checks = physical(bank, selector, routes)[0] if bank else {}
    return {
        "start": root,
        "words": len(routes[endpoint]),
        "unchanged": loops,
        "arcs": len(table),
        "degrees": sorted(Counter(degree.values()).items()),
        "pivots": sorted(classes.items()),
        "basis": witness,
        "tree": peel,
        "replay": {
            k: x for k, x in checks.items() if k in ("local", "bags", "histogram")
        },
    }


def run(times, inputs):
    result = {}
    words = []

    def visit(T, k, bank, near):
        words.append((tuple(T), k))

    def audit(bank, near, selector):
        T, k = words[48]
        lang = Language(bank.live, bank.sealed | {bank.G, bank.Z}, near)
        (q,) = lang.openings(T, k)
        result.update(analyze(lang, T, k, *q, bank, selector))

    stock.run(times, inputs, visit, normalize=True, audit=audit)
    return result
