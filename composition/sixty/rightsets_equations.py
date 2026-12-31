"""Price transplanting all 81 physical commitments, without a palette restriction."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations

from ..fiftyfive import fourthlight as lv
from ..fiftyseven.rightsets import read
from ..fiftyseven.rightsets_eml import close
from .rightsets_common import emit
from .rightsets_eml import Graph


def bits(x):
    while x:
        v = x & -x
        yield v
        x ^= v


def positions(x):
    return [v.bit_length() - 1 for v in bits(x)]


def mask(S):
    return sum(1 << i for i in S)


def minimum():
    @cache
    def solve(F):
        if not F:
            return 0
        row = min(F, key=lambda r: (r.bit_count(), r))
        if row.bit_count() == 1:
            return row | solve(frozenset(r for r in F if not r & row))
        c = Counter(w for r in F for w in bits(r))
        v = max(bits(row), key=lambda w: c[w])
        one = v | solve(frozenset(r for r in F if not r & v))
        two = solve(frozenset(r & ~v for r in F))
        return min(one, two, key=lambda x: (x.bit_count(), x))

    return solve


def inspect(g, W, row):
    A = Graph(g, W, row["codes"])
    T = row["transfer"]["certificate"]
    nodes = sorted(g.nodes)
    R = [(A.root(nodes[i]), j) for i, j in T["offers"]]
    all_ = (1 << len(R)) - 1

    @cache
    def ok(S):
        by_color = defaultdict(list)
        for i in positions(S):
            x, j = R[i]
            by_color[j].append(x)
        constraints = []
        new = []
        for j, L in by_color.items():
            if j in A.reverse:
                constraints.append([A.reverse[j], *L])
            else:
                new.append(L[0])
                constraints.append(L)
        f, _ = close(A.G, constraints)
        return len({f(x) for x in (*A.pins, *new)}) == len(A.pins) + len(new)

    single = sum(b for b in bits(all_) if not ok(b))
    assert positions(single) == T["blocked"]
    X = all_ ^ single
    best = mask(T["remove"]) ^ single
    assert ok(X ^ best)
    pairs = {x | y for x, y in combinations(bits(X), 2) if not ok(x | y)}
    solve = minimum()
    lower = solve(frozenset(pairs))
    C = pairs | {mask(t) for t in T["cores"]}
    steps = []
    for _ in range(160):
        delta = solve(frozenset(C))
        U = X ^ delta
        steps.append([delta.bit_count(), len(C)])
        if delta.bit_count() == best.bit_count():
            break
        assert delta.bit_count() < best.bit_count()
        if ok(U):
            best = delta
            break
        for direction in (False, True):
            Z = U
            for b in sorted(bits(U), reverse=direction):
                if not ok(Z ^ b):
                    Z ^= b
            C.add(Z)
        if solve.cache_info().currsize > 40000:
            break
    assert all(not ok(q) and all(ok(q ^ t) for t in bits(q)) for q in C)
    return {
        "aliases": row["links"],
        "alone": positions(single),
        "pair_price": positions(lower | single),
        "cores": [positions(t) for t in sorted(C)],
        "cover": positions(delta | single),
        "drops": positions(best | single),
        "steps": steps,
        "queries": ok.cache_info().currsize,
    }


def run():
    g = lv.extend()
    W = {x: lv.name(g, x) for x in g.nodes}
    return [inspect(g, W, row) for row in read("rightsets_eml", 60)["options"][:3]]


if __name__ == "__main__":
    emit(run)
