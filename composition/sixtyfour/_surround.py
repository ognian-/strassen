"""Whole comparisons before and after the two braid words."""

from itertools import combinations


def color(vertices, edges):
    ids = sorted(set(vertices))

    def attempt(k, i, groups):
        if i == len(ids):
            return groups
        u = ids[i]
        for j in range(min(k, len(groups) + 1)):
            if j == len(groups):
                r = attempt(k, i + 1, groups + [[u]])
            elif not any((v, u) in edges for v in groups[j]):
                r = attempt(
                    k, i + 1, [g + [u] if l == j else g for l, g in enumerate(groups)]
                )
            else:
                continue
            if r:
                return r

    return next(c for k in range(1, len(ids) + 1) if (c := attempt(k, 0, [])))


def whole(X, walk, finish, code):
    # First minimize individual physical prices with stopping as the baseline.
    c = dict.fromkeys(X, 0)
    while True:
        d = {}

        def item(q, a, c=c):
            y, u = walk(q, a)
            return c[y], u + finish(*y) - finish(*q)

        v = {x: d.setdefault(tuple(item(x, a) for a in "st"), len(d)) for x in X}
        if c == v:
            break
        c = v
    n = len(d)
    terms = sorted(d, key=d.get)

    def before(cost, a):
        i = "st".index(a)
        return tuple(cost[t[i][0]] + t[i][1] for t in terms)

    def closure(values, front):
        todo = list(values)
        for t in todo:
            for a in "st":
                s = front(t, a)
                if s not in values:
                    values[s] = a + values[t]
                    todo.append(s)
        return values

    suffixes = closure({(0,) * n: ""}, before)
    pairs = {}
    for costs, w in suffixes.items():
        u, v = [before(before(before(costs, a), b), a) for a, b in ("st", "ts")]
        z = tuple(a - b for a, b in zip(u, v, strict=True))
        pairs.setdefault(z, ("", w))
    todo = list(pairs)
    for t in todo:
        for i, k in enumerate("st"):
            s = tuple(t[y[i][0]] for y in terms)
            if s not in pairs:
                p, w = pairs[t]
                pairs[s] = (k + p, w)
                todo.append(s)
    edges = {}
    for i, j in combinations(range(n), 2):
        bad = [w for w in pairs if w[i] * w[j] < 0]
        if bad:
            sep = min(bad, key=lambda w: sum(map(len, pairs[w])))
            edges[i, j] = [pairs[sep], sep[i], sep[j]]
    by = {}
    for (e, m, j), l in c.items():
        by.setdefault(code(e, m), {}).setdefault(l, [e, X[e, m, j], j])
    spans = list(by.values())
    costs = [color(g, edges) for g in spans]
    return {
        "states": n,
        "transitions": terms,
        "suffix_functions": len(suffixes),
        "comparisons": len(pairs),
        "price_classes": len(set(zip(*pairs, strict=True))),
        "conflicts": [[i, j, w] for (i, j), w in edges.items()],
        "exact_order": color(range(n), edges),
        "classes_at_span": [[[i, v] for i, v in row.items()] for row in spans],
        "span_choices": costs,
    }
