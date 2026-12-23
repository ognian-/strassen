"""Minimum adjacent transpositions across fixed priority slots, by induced order."""

from itertools import combinations, permutations

from ..fortyeight.links import links, relax, word


def analyze(G, perms):
    start = next(v for v in G if word(v) == (26, 0, 19, 20, 24) and v[0] == 1)
    alphabet = set(word(start))
    orders = sorted({tuple(x for x in p if x in alphabet) for p in perms})
    active = [p for j, p in enumerate(orders) if not 508 >> j & 1]
    variable = alphabet - {0, 20}
    classes = sorted(permutations(variable))

    def code(p):
        return 1 << classes.index(tuple(x for x in p if x in variable))

    dp = {0: (0, ())}
    for p in active:
        nxt = {}
        for q in permutations(p):
            d = sum(q.index(a) > q.index(b) for a, b in combinations(p, 2))
            for m, (v, L) in dp.items():
                k = m | code(q)
                row = (v + d, L + (q,))
                if k not in nxt or row < nxt[k]:
                    nxt[k] = row
        dp = nxt
    base, n = relax(G, orders, physical=True)
    assert n == len(orders)
    assert len(set(base)) == len(base) == 181
    results = []
    best = None
    for m, (cost, L) in sorted(dp.items()):
        edits = []
        it = iter(L)
        for j, p in enumerate(orders):
            if 508 >> j & 1:
                continue
            u = list(p)
            for i, v in enumerate(next(it)):
                k = u.index(v)
                while k > i:
                    edits.append((j, k - 1))
                    u[k], u[k - 1] = u[k - 1], u[k]
                    k -= 1
        assert cost == len(edits)
        changed, _ = relax(G, orders, edits, physical=True)
        delta = len(set(base) ^ set(changed))
        results.append([m, cost, delta, len(changed)])
        if delta:
            row = [cost, delta, edits, len(changed)]
            if best is None or row < best:
                best = row
    # Contrast the two observers on exactly the same edit.
    if best:
        before = relax(G, orders)[0]
        after = relax(G, orders, best[2])[0]
        assert set(before) == set(after) and len(after) != len(before)
    prices = []
    if best:
        p, q = len(base), best[-1]
        for cap in (16, 32, 64, 128, 181, 362):
            for setup in (0, 3, 20):

                def fee(a):
                    b = p + q - a
                    return [
                        (a + cap - 1) // cap
                        + (b + cap - 1) // cap
                        + setup * ((a > 0) + (b > 0))
                        + abs(p - a),
                        a,
                        b,
                    ]

                prices.append([cap, setup, min(fee(a) for a in range(p + q + 1))])
    return [active, classes, results, best, prices]


def run(times, inputs):
    graphs = []
    out = []

    def visit(orig, seed, G, mode):
        if orig is None:
            out.extend(analyze(g, mode) for g in graphs[:2])
        elif orig != seed and mode:
            graphs.append(G)

    links.run(times, inputs, visit)
    return out
