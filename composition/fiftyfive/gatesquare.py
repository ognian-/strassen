"""Realize the arc cut on actual noncrossing-match generators."""

from collections import Counter, defaultdict
from itertools import combinations, product

from ..fiftyfour import slides
from .squares import candidates, classify, double_cuts, legal, parts, route

CHAINS = ((0, 1), (3, 4), (7, 8))
BAN = {"000X", "010Z", "111Z", "221Z"}
TEST = (
    (0, ((2, 3), (6, 7))),
    (7, ((0, 11), (3, 4))),
    (8, ((0, 1), (3, 4))),
    (8, ((1, 2), (4, 5))),
)


def board(moves, src, chains):
    # All legal prefix vertices, rejecting any scalar doubling.
    b = {}
    for p in product(range(3), repeat=3):
        targets = set()
        for i, k in enumerate(p):
            if k:
                last = chains[i][k - 1]
                before = b["".join(str(v - (i == j)) for j, v in enumerate(p))]
                if last not in moves[before]:
                    return None
                targets.add(moves[before][last])
        if targets:
            assert len(targets) == 1
        b["".join(map(str, p))] = next(iter(targets), src)
    return b


def observations(b, m, chains):
    single = defaultdict(set)
    for p, q in b.items():
        for j, g in enumerate("XYZ"):
            if p[j] == "2":
                continue
            gate = chains[j][int(p[j])]
            for a, x in enumerate(m[q]):
                if a < x:
                    single[gate, (a, x)].add(p + g)
    return single


def blocked(S, tests=TEST):
    return set.union(*(set.intersection(*(S[g, p] for p in C)) for g, C in tests))


def cost(menus, X):
    available = [v for v in menus if v <= X]
    if set().union(*available) != X:
        return None
    d = {frozenset(): 0}
    for v in available:
        for t, k in list(d.items()):
            d[t | v] = min(d.get(t | v, len(X)), k + 1)
    return d[frozenset(X)]


def read_prices(S, needed, paths):
    one = set(map(frozenset, S.values()))
    two = one | {a & b for a, b in combinations(one, 2)} - {frozenset()}
    hist = Counter()
    example = {}
    for a, b in product(*needed):
        X = set(a + b)
        v = classify(legal(paths, X))
        if v[0] == v[1]:
            continue
        prices = tuple(cost(M, X) or 0 for M in (one, two))
        hist[prices] += 1
        example.setdefault(prices, sorted(X))
    return {
        "prices": [[a, b, hist[a, b], example[a, b]] for a, b in sorted(hist)],
        "selected": [cost(M, BAN) for M in (one, two)],
    }


def solve(p):
    _, m, index, M, H = slides.graph(p)
    d, _ = slides.peel(M, H)
    return m, index, M, d


def lifted(old, paths):
    m, index, moves, d = solve(7)
    # Pad on the right. Seam 6 is unused.
    src = index[tuple(old) + (13, 12)]
    b = board(moves, src, CHAINS)
    assert b and d[src, b["222"]] == 6
    assert blocked(observations(b, m, CHAINS)) == BAN
    return [src, b["222"], classify(legal(paths, BAN))]


def forced(S, paths):
    # A rectangle relation needs two distinct prefixes AND two distinct
    # suffixes. Veto as much as possible while allowing its four corners.
    sites = sorted({p[3][:3] for p in paths.values()})
    record = []
    checked = 0
    for s in sites:
        local = {w: p for w, p in paths.items() if p[3][:3] == s}
        for u, v in combinations(local, 2):
            if u[:3] >= v[:3] or u[3:] >= v[3:]:
                continue
            checked += 1
            keep = set(local[u] + local[v])
            menus = {frozenset(x) for x in S.values() if not x & keep}
            K = legal(local, set().union(*menus))
            if route({w[:3] for w in K}, u[:3], v[:3]) or route(
                {w[3:] for w in K}, u[3:], v[3:]
            ):
                continue
            Y = s.index("1")
            X = s.index("2")
            Z = s.index("0")
            assert (u[:3], v[:3]) == tuple(
                sorted(("XYZ"[X] * 2 + "XYZ"[Y], "XYZ"[Y] + "XYZ"[X] * 2))
            )
            r = "XYZ"[Y]
            needed = [
                {
                    e
                    for e in set().union(*paths.values())
                    if e[-1] == r and e[Y] == k and e[t] == "1"
                }
                for k, t in zip("01", (X, Z))
            ]
            # At either middle arc, every available veto hits the whole line.
            for line in needed:
                critical = line & set().union(*local.values())
                assert len(critical) == 1
                assert [v for v in menus if v & critical] == [line]
            record.append([s, [u, v], [sorted(line) for line in needed]])
    assert len(record) == 6
    together = []
    for (s, _, lines), (t, (u, v), _) in combinations(record, 2):
        if not set().union(*lines) & set(paths[u] + paths[v]):
            assert s.index("1") == t.index("1")
            together.append([s, t])
    return {"examined": checked, "possible": record, "possible_together": together}


def physical(moves, d, i, b, C, paths):
    spells = {}
    for w in paths:
        spell = tuple(C["XYZ".index(g)][w[:j].count(g)] for j, g in enumerate(w))
        x = i
        for e, a in zip(paths[w], spell):
            assert b[e[:3]] == x
            x = moves[x][a]
        assert x == b["222"]
        spells[w] = spell
    allshort = set(slides.shortest(moves, d, i, b["222"]))
    assert allshort.issuperset(spells.values())
    return len(allshort), spells


def run(times, inputs):
    m, _, moves, d = solve(6)
    b = board(moves, 122, CHAINS)
    assert b["222"] == 68 and len(set(b.values())) == 27
    S = observations(b, m, CHAINS)
    assert blocked(S) == BAN
    paths, _, needed = candidates()
    total, words = physical(moves, d, 122, b, CHAINS, paths)
    fresh = []
    for C in product(*[(x, x[::-1]) for x in CHAINS]):
        for i in range(len(m)):
            table = board(moves, i, C)
            if table and d[i, table["222"]] == 6:
                change = blocked(observations(table, m, C))
                k, _ = physical(moves, d, i, table, C, paths)
                W = legal(paths, change)
                fresh.append(
                    [
                        i,
                        table["222"],
                        C,
                        k,
                        sorted(change),
                        classify(W),
                        sorted(Counter(parts(W).values()).values()),
                    ]
                )
    assert min(x[0] for x in fresh) == 106
    by_address = []
    for pair, _, _, _ in double_cuts((2, 2, 2))["live"]:
        checks = []
        for e in pair:
            checks.append(
                next(
                    (g, (a, h))
                    for (g, a), (k, h) in combinations(sorted(S), 2)
                    if g == k and S[g, a] & S[k, h] == {e}
                )
            )
        assert blocked(S, checks) == set(pair)
        by_address.append([pair, checks])
    return {
        "shortest_count": total,
        "gates": words,
        "prefix": b,
        "four_tests": TEST,
        "single_chord": forced(S, paths),
        "minimal_guards": by_address,
        "central": read_prices(S, needed, paths),
        "all_starts": fresh,
        "padded": lifted(m[122], paths),
    }
