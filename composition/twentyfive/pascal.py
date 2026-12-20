"""Individual scalar readings for first-appearance bills on four letters."""

import json
from collections import Counter, deque
from functools import cache
from itertools import combinations, product
from time import perf_counter

from ..campaign24 import ARCHIVE
from ..twentyfour import pascal as old

P = 10007


def scalar_rows(mu):
    n = sum(mu)
    total = [0] * 24
    one = [[[0] * 24 for h in range(4)] for i in range(n)]
    pairs = [[[0] * 24 for h in range(16)] for p in old.PAIRS]
    triple = [[0] * 24 for _ in range(64)]
    for j, w in enumerate(old.ORDERS):

        def choices(used):
            for h in w:
                if used[h] < mu[h]:
                    yield h, tuple(z + int(i == h) for i, z in enumerate(used))
                if not used[h]:
                    break

        @cache
        def tail(u):
            return 1 if sum(u) == n else sum(tail(v) for h, v in choices(u))

        initial = (0,) * 4
        total[j] = tail(initial)
        forward = Counter({initial: 1})
        for i in range(n):
            new = Counter()
            for u, weight in forward.items():
                for h, v in choices(u):
                    new[v] += weight
                    one[i][h][j] += weight * tail(v)
            forward = new

        def prefix(u, values):
            if len(values) == 4:
                for p, (x, y) in enumerate(old.PAIRS):
                    pairs[p][4 * values[x] + values[y]][j] += tail(u)
                triple[16 * values[0] + 4 * values[1] + values[2]][j] += tail(u)
            else:
                for h, v in choices(u):
                    prefix(v, (*values, h))

        prefix(initial, ())
    return total, one, pairs, triple


def basis(rows, subset):
    piv = {}
    for i in subset:
        v = rows[i][1]
        z = {i: 1}
        for j, (r, h) in sorted(piv.items()):
            c = v[j] % P
            if c:
                v = [(a - c * b) % P for a, b in zip(v, r)]
                for k, s in h.items():
                    z[k] = (z.get(k, 0) - c * s) % P
        j = next((k for k, x in enumerate(v) if x % P), None)
        if j is not None:
            c = pow(v[j], -1, P)
            piv[j] = ([x * c % P for x in v], {k: s * c % P for k, s in z.items() if s % P})
    return piv


def replacements(piv, row):
    v = row
    z = Counter()
    for j, (r, h) in sorted(piv.items()):
        c = v[j] % P
        if c:
            v = [(a - c * b) % P for a, b in zip(v, r)]
            for k, s in h.items():
                z[k] = (z[k] + c * s) % P
    if any(x % P for x in v):
        return None
    return {i for i, x in z.items() if x}


def balanced(pairs, limits):
    """Augment a common independent set of scalar rows and pair quotas."""
    rows = [((g, t), v) for g, block in enumerate(pairs) for t, v in enumerate(block)]
    selected = set()
    full = set(range(len(rows)))
    while len(selected) < sum(limits):
        piv = basis(rows, sorted(selected))
        assert len(piv) == len(selected)
        use = Counter(rows[i][0][0] for i in selected)
        exchange = {i: replacements(piv, rows[i][1]) for i in sorted(full - selected)}
        starts = [i for i, z in exchange.items() if z is None]
        paths = {i: [i] for i in starts}
        queue = deque(starts)
        while queue:
            i = queue.popleft()
            if i not in selected:
                g = rows[i][0][0]
                if use[g] < limits[g]:
                    selected.symmetric_difference_update(paths[i])
                    break
                choices = [x for x in sorted(selected) if rows[x][0][0] == g]
            else:
                choices = [x for x, z in exchange.items() if z and i in z]
            for x in choices:
                if x not in paths:
                    paths[x] = paths[i] + [x]
                    queue.append(x)
        else:
            return None
    assert len(basis(rows, sorted(selected))) == sum(limits)
    return [rows[i][0] for i in sorted(selected)]


def minimum(pairs):
    quotas = [(4, 4, 4)] + [(i, j, 12 - i - j) for i in range(13) for j in range(13 - i)]
    for a, b, c in quotas:
        plan = balanced(pairs, (a, b, c, c, b, a))
        if plan:
            groups = [[v for i, v in plan if i == g] for g in range(6)]
            epochs = [
                [(i, t), (5 - i, s)]
                for i in range(3)
                for t, s in zip(groups[i], groups[5 - i], strict=True)
            ]
            assert len(epochs) == 12
            return epochs
    raise AssertionError("no balanced basis")


def scalar_price(total, one, pairs, triple, equal, rank):
    # First seek an incidence basis using all positions at least once.
    singles = [(((i,), v), one[i][v]) for v in range(4) for i in reversed(range(len(one)))]
    cells = [((p, v), pairs[j][v]) for j, p in enumerate(old.PAIRS) for v in range(16)]
    for i in range(4, len(one)):
        for u, t in product(range(4), repeat=2):
            v = [x if w[0] == u else 0 for x, w in zip(one[i][t], old.ORDERS)]
            cells.append((((0, i), 4 * u + t), v))
    triples = [(((0, 1, 2), v), row) for v, row in enumerate(triple)]
    n = len(one)
    for shift in range(4 * n):
        piv = {}
        addresses = []
        seen = set()

        def choose(item):
            (K, t), v = item
            for h, w in sorted(piv.items()):
                c = v[h] % P
                if c:
                    v = [(a - c * b) % P for a, b in zip(v, w)]
            h = next((k for k, x in enumerate(v) if x % P), None)
            if h is None:
                return False
            c = pow(v[h], -1, P)
            piv[h] = [x * c % P for x in v]
            addresses.append((K, t))
            seen.update(K)
            return True

        for i in reversed(range(n)):
            for v in range(4):
                t = (v + shift * i + shift // 4) % 4
                if choose((((i,), t), one[i][t])):
                    break
        for item in singles:
            choose(item)
        assert len(piv) == rank
        for item in sorted(cells, key=lambda x: -len(set(x[0][0]) - seen)):
            choose(item)
        for item in triples:
            choose(item)
        assert len(addresses) == 24
        cost = sum(len(k) for k, v in addresses)
        assert cost == 48 - rank + int(equal)
        if len(seen) == len(one):
            break
    return dict(
        addresses=addresses,
        attachments=cost,
        revisited=cost - len(seen),
        unseen=sorted(set(range(len(one))) - seen),
    )


def finite(readings, steps):
    # Distinguish all distinct bills before testing optimizer ties.
    signatures = {}
    for i, row in readings:
        t = tuple(sum(x * y for x, y in zip(row, r["delta"])) for r in steps)
        if t not in signatures:
            signatures[t] = i

    def target(r):
        delta = r["delta"]
        best = [i for i, x in enumerate(delta) if x == min(delta)]
        return tuple(best)

    outputs = [target(r) for r in steps]
    full = [tuple(r["delta"]) for r in steps]

    def seek(goal):
        best = None
        for scores, address in signatures.items():
            group = {}
            if all(group.setdefault(v, x) == x for v, x in zip(scores, goal)):
                k = len(address[0])
                amount = max(abs(x).bit_length() + 1 for x in scores)
                choice = (k, amount, address)
                best = min(best or choice, choice)
        if best:
            return [best]
        # Distinct readings, ordered by response cost, for two-probe certificates.
        rows = sorted(
            (len(a[0]), max(abs(x).bit_length() + 1 for x in t), a, t)
            for t, a in signatures.items()
        )
        for a, b in combinations(rows, 2):
            group = {}
            if all(group.setdefault(v, x) == x for v, x in zip(zip(a[3], b[3]), goal)):
                return [a[:3], b[:3]]
        return []

    collisions = Counter()
    examples = {}
    for i, j in combinations(range(len(steps)), 2):
        if full[i] != full[j]:
            continue
        for h in range(2):
            a, b = [steps[t]["bills"][h] for t in (i, j)]
            x, y = [{u for u, v in enumerate(z) if v == min(z)} for z in (a, b)]
            k = "disjoint" if not x & y else "different" if x != y else "same"
            collisions[k] += 1
            examples.setdefault(k, [i, j, h, sorted(x), sorted(y)])
    return dict(vectors=seek(full), ties=seek(outputs), collisions=collisions, examples=examples)


def panel(ref, cases):
    mu = ref["content"]
    total, one, pairs, triple = scalar_rows(mu)
    assert total == ref["classes"]
    same = len(set(mu)) == 1
    epochs = minimum(pairs) if not same else []
    if same:
        epochs = [[(0, 16 * a + 4 * b + c)] for a, b, c, d in old.ORDERS]
        system = [triple[t] for epoch in epochs for g, t in epoch]
        assert all(sum(x * y for x, y in zip(v, old.SIGNS)) == 0 for p in pairs for v in p)
    else:
        system = [pairs[g][t] for epoch in epochs for g, t in epoch]
    pivots = old.reduction(system)
    assert len(pivots) == 24
    widths = []
    for values in cases:
        scores = [sum(x * y for x, y in zip(row, values)) for row in system]
        assert old.recover(pivots, scores) == values
        widths.append(max(abs(v).bit_length() + 1 for v in scores))
    rank = ref["one"]
    costs = scalar_price(total, one, pairs, triple, same, rank)
    assert not costs["unseen"], (mu, costs)
    mixed = []
    for k, t in costs["addresses"]:
        if len(k) == 1:
            v = one[k[0]][t]
        elif len(k) == 3:
            v = triple[t]
        elif k in old.PAIRS:
            v = pairs[old.PAIRS.index(k)][t]
        else:
            assert k[0] == 0
            v = [x if w[0] == t // 4 else 0 for x, w in zip(one[k[1]][t % 4], old.ORDERS)]
        mixed.append(v)
    dual = old.reduction(mixed)
    assert len(dual) == 24
    for values in cases:
        scores = [sum(x * y for x, y in zip(row, values)) for row in mixed]
        assert old.recover(dual, scores) == values
    return dict(content=mu, order=2 + int(same), epochs=epochs, bits=widths, weighted=costs)


def run(times, inputs):
    begin = perf_counter()
    data = json.loads((ARCHIVE / "pascal.json").read_text())
    cases, steps, examples = old.rays()
    assert json.loads(json.dumps(steps)) == data["steps"] and len(cases) == 38
    times["rays"] = perf_counter() - begin
    begin = perf_counter()
    checks = [panel(ref, cases) for ref in [*data["checks"], data["sharp"]]]
    times["bases"] = perf_counter() - begin
    begin = perf_counter()
    summaries = []
    for mu in ((1, 1, 1, 2), (2, 2, 2, 2)):
        total, one, pairs, triple = scalar_rows(mu)
        readings = [(((i,), v), row) for i, B in enumerate(one) for v, row in enumerate(B)]
        readings.extend(((p, v), row) for p, B in zip(old.PAIRS, pairs) for v, row in enumerate(B))
        readings.extend((((0, 1, 2), v), row) for v, row in enumerate(triple))
        summaries.append([mu, finite(readings, steps)])
    times["decisions"] = perf_counter() - begin
    return dict(checks=checks, finite=summaries, controls=steps)
