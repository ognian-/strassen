"""Public supports with two independent comparisons and cumulative bills."""

from functools import cache
from itertools import combinations, permutations, product

from ..fiftynine.gocstepbills import rules
from ..fiftyseven.choicesbase import past
from .choicesbase import emit


def bits(z):
    while z:
        yield (z & -z).bit_length() - 1
        z &= z - 1


def trials():
    ledger = past(55, "windoworder")
    cells = []
    for code, ids, _, R, *_ in ledger["triples"]:
        columns = [tuple((v >> j) & 1 for v, *_ in R) for j in range(3)]
        assert all(
            (ids[i] == ids[j]) == (columns[i] == columns[j])
            for i, j in combinations(range(3), 2)
        )
        cells.append(
            [code, *ids, *[sum(b << i for i, b in enumerate(g)) for g in columns]]
        )
    old = past(58, "choiceswindows")["three"]
    code, ids, _, R, *_ = ledger["triples"][162]
    D = rules(ids, ledger["decisions"])
    words = old["words"]
    resp = [next(t for t, x in D.items() if x >> u & 1) for u in words]
    assert [list(t) for t in resp] == old["response"]
    # Pair names and pair rules use the same lexicographic coordinates.
    names = list(product(range(3), repeat=2))
    raw = {}
    lit = {}
    decisions = []
    for side in range(2):
        for p, q in combinations(range(15), 2):
            values = [
                (words[x[side]] & ((1 << q) - (1 << p))).bit_count() for x in names
            ]
            assert len(set(values)) <= 2
            mask = sum(1 << j for j, t in enumerate(values) if t != values[0])
            if mask:
                raw.setdefault(mask, [side, p, q])
        for i, (v, *_) in enumerate(R):
            mask = sum(1 << j for j, x in enumerate(names) if (v >> x[side]) & 1)
            if mask and mask != 511:
                lit.setdefault(mask, [side, i, v])
    for a, b in names:
        decisions.append([(resp[i][a], resp[j][b]) for i, j in names])
    change = [
        sum(1 << k for k, t in enumerate(decisions) if len({t[i] for i in bits(m)}) > 1)
        for m in range(512)
    ]

    # Independent lower test with both rules known. Each terminal is a
    # whole 16-by-16 table, represented by two 16-bit marginals.
    @cache
    def solve(m, S, n):
        if not change[m] & S:
            return (0, None)
        best = (6, None)
        for mask, key in raw.items():
            a = m & mask
            if a and a != m:
                v = 1 + max(solve(a, S, n)[0], solve(m ^ a, S, n)[0])
                if v < best[0]:
                    best = v, ["count", key, mask]
        if n:
            for mask, key in lit.items():
                a = S & mask
                if a and a != S:
                    v = max(solve(m, a, n - 1)[0], solve(m, a ^ S, n - 1)[0])
                    if v < best[0]:
                        best = v, ["compare", key, mask]
        return best

    def tree(m, S, n):
        score, p = solve(m, S, n)
        if p is None:
            return [m, S]
        kind, _, z = p
        if kind == "count":
            nodes = [tree(m & z, S, n), tree(m & ~z, S, n)]
        else:
            nodes = [tree(m, S & z, n - 1), tree(m, S & ~z, n - 1)]
        return [score, p, nodes]

    classes = [
        sum(1 << j for j, (x, y) in enumerate(names) if (x == 2, y == 2) == k)
        for k in product([False, True], repeat=2)
    ]
    assert sum(classes) == 511
    prices = []
    for m in range(1, 512):
        oracle = max(solve(m, 1 << k, 0)[0] for k in range(9))
        assert oracle == max(solve(m, r, 0)[0] for r in classes)
        prices.append([m, oracle, solve(m, 511, 2)[0]])
    gaps = [z for z in prices if z[1] < z[2]]
    best = min(gaps, key=lambda z: (z[0].bit_count(), z[0]))[0]
    return {
        "codes": cells,
        "responses": resp,
        "words": words,
        "counts": sorted(raw.items()),
        "literal": sorted(lit.items()),
        "prices": prices,
        "first": best,
        "actual": tree(best, 511, 2),
        "control": [tree(best, q, 0) for q in classes],
    }


def bills():
    orders = list(permutations(range(3)))
    good = sum(1 << i for i, p in enumerate(orders) if p[0] == 0)
    windows = [
        (a, b, d) for a, b in combinations(range(3), 2) for d in range(1, b - a + 1)
    ]

    def step(p, q, w):
        a, b, d = w
        return all(
            abs(x - y) <= d and (x == y or a <= min(x, y) <= max(x, y) <= b)
            for x, y in zip(p, q, strict=True)
        )

    rel = [
        tuple(
            sum(1 << i for i, q in enumerate(orders) if step(p, q, w)) for p in orders
        )
        for w in windows
    ]

    @cache
    def advance(r, x):
        dest = 0
        for i in bits(x):
            dest |= r[i]
        return dest

    def states(more):
        initial = [1 << i for i in bits(good)]
        stack = [(x, x, 0) for x in initial]
        trace = {key: [x, []] for x, y, j in stack for key in [(x, y, j)]}
        for v in stack:
            a, b, j = v
            start, h = trace[v]
            for i, r in enumerate(rel):
                for flag in range(2 if j < len(more) else 1):
                    mask = more[j] if flag else 63
                    t = advance(r, a) & mask, advance(r, b) & mask & good, j + flag
                    if t[0] and t not in trace:
                        trace[t] = [start, [*h, [i, flag]]]
                        stack.append(t)
                        if t[2] == len(more) and not flag and t[0] & good & ~t[1]:
                            target = min(bits(t[0] & good & ~t[1]))
                            return actual(start, trace[t][1], target, more)
        return None

    def actual(start, h, target, cuts):
        left = 0
        paths = {min(bits(start)): []}
        legal = start
        for j, (i, f) in enumerate(h):
            mask = cuts[left] if f else 63
            left += f
            paths = {
                y: [*path, x]
                for x, path in paths.items()
                for y in bits(rel[i][x] & mask)
            }
            legal = advance(rel[i], legal) & good & mask
        assert target in paths and not legal >> target & 1
        return [h, [*paths[target], target], legal]

    safe = [u for u in range(64) if states([u]) is None]
    failed = []
    for u, v in product(safe, repeat=2):
        test = states([u, v])
        if test:
            failed.append([u, v, test])
    projection = []
    for c in range(2):
        f = [0, 1, 0, 1, c, c]
        assert all(
            r[f[i]] >> f[j] & 1 for r in rel for i in range(6) for j in bits(r[i])
        )
        projection.append([m for m in range(64) if all(m >> f[i] & 1 for i in bits(m))])
    assert sorted(set.union(*map(set, projection))) == safe
    assert [(u, v) for u, v, w in failed] == [
        (u, v)
        for u, v in product(safe, repeat=2)
        if not any(u in a and v in a for a in projection)
    ]
    return {
        "maps": projection,
        "orders": orders,
        "windows": windows,
        "single": safe,
        "joint": failed,
    }


def run():
    return {"rules": trials(), "cuts": bills()}


if __name__ == "__main__":
    emit(run)
