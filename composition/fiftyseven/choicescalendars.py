"""Exact finite-budget expiry calendars and punctured colorings."""

from functools import cache
from itertools import combinations, product

from ..fiftyfive.splitcores import OLD, colors
from ..fiftyfour._renewal import step
from .choicesbase import archive, normalized, past


def switches(c, Q, budgets):
    """Integer intercepts of all slopes, and first time each upper slope retires."""
    prior = [0]
    for b in range(1, budgets + 1):
        a = [0] * (c + 1)
        a[c] = b * c * Q
        t = [0] * (c + 1)
        for j in reversed(range(c)):
            t[j] = max(
                t[j + 1],
                min(
                    -((v + j * Q - a[j + 1]) // (j + 1 - h))
                    for h, v in enumerate(prior[: j + 1])
                ),
            )
            a[j] = a[j + 1] - t[j]
        assert a[0] == 0
        yield a, t
        prior = a


def direct(c, Q, B):
    moments = list(switches(c, Q, B))
    y = (0,) + (11 * Q,) * B
    for n in range(1 + moments[-1][1][0]):
        for i, (a, t) in enumerate(moments, 1):
            d = (11 * min(i, n + 1) + c * i) * Q - y[i]
            assert d == max(v - j * n for j, v in enumerate(a))
            assert (d == 0) == (n >= t[0])
        y = step(y, 1, Q, c)
    return [t[0] + 1 for a, t in moments]


def shared(cost, r, q, fee, Q):
    """Expiring one family loses the mandatory block and its own versions."""
    occupancies = list(product(range(q + 1), repeat=r))
    return (
        0,
        *[
            min(
                (r * q - sum(t)) * fee + max(x, y + (11 + max(t)) * Q)
                for t in occupancies
            )
            for x, y in zip(cost[1:], cost)
        ],
    )


def rotations():
    cells = [
        [c, Q, direct(c, Q, 6)]
        for c, Q in product(range(1, 10), (1, 2, 3, 5, 8, 11, 15, 16))
    ]
    large = [
        [
            c,
            Q,
            [
                (t[0] + 1, t[0] - b * Q)
                for b, (a, t) in enumerate(switches(c, Q, 18), 1)
            ],
        ]
        for c in (3, 4, 5, 8, 16, 64)
        for Q in (37, 10**18 + 3)
    ]
    counts = []
    for r, q in ((2, 2), (2, 3), (3, 2)):
        Q = 6
        states = {(0,) + (11 * Q,) * 5}
        n = 0
        for _ in range(5):
            out = set()
            for a, x in product(range(Q + 1), states):
                actual = shared(x, r, q, a, Q)
                assert actual == step(x, min(Q, r * a), Q, q)
                out.add(actual)
                n += 1
            states = out
        counts.append([r, q, n, len(states)])
    return {"grid": cells, "long": large, "groups": counts}


def graphs():
    """Put the winning plants back in representative order."""
    found = {}
    for _, rows in past(56, "oldtriangle")["planted"]:
        for g, i, p in rows:
            mapped = tuple(sorted(tuple(sorted((p[x], p[y]))) for x, y in g))
            assert found.setdefault(i, mapped) == mapped
    return tuple(found[i] for i in range(3))


def covers(rows, demand):
    """Minimum cardinality and a matching test on the retained rows."""
    source = {}
    for c, r in rows.items():
        source.setdefault(r & demand, c)
    masks = sorted(source, key=lambda x: (-x.bit_count(), x))
    keep = []
    for x in masks:
        if x and all(x & y != x for y in keep):
            keep.append(x)
    choices = {
        i: [x for x in keep if x >> i & 1]
        for i in range(demand.bit_length())
        if demand >> i & 1
    }
    order = sorted(choices, key=lambda i: len(choices[i]))

    @cache
    def search(d):
        if not d:
            return ()
        i = next(i for i in order if d >> i & 1)
        return min(((x,) + search(d & ~x) for x in choices[i]), key=len)

    used = tuple(source[x] for x in search(demand))
    for c in used:
        demand &= ~rows[c]
    assert not demand
    return used


def color_masks(P, v):
    """One coloring retains its assignments under all four completion requests."""
    neighbors = sorted(i + j - v for i, j in P if v in (i, j))
    asks = []
    for f, edges in enumerate((OLD, *((e,) for e in OLD))):
        for s in range(1, 1 << len(neighbors)):
            if s + 1 == 1 << len(neighbors) and (not f or v not in edges[0]):
                continue
            asks.append((f, edges, s))
    rows = {}
    for c in colors(14, P, skip=v):
        if tuple(dict.fromkeys(t for t in c if t >= 0)) not in (
            (0, 1, 2),
            (0, 1),
            (0,),
        ):
            continue
        effects = 0
        for bit, (_, edges, s) in enumerate(asks):
            if any(c[x] == c[y] for x, y in edges):
                continue
            tip = {c[i] for k, i in enumerate(neighbors) if s >> k & 1}
            root = {c[i] for k, i in enumerate(neighbors) if not s >> k & 1}
            root.update(c[x + y - v] for x, y in edges if v in (x, y))
            if len(root) < 3 and len(tip) < 3:
                effects |= 1 << bit
        if effects:
            rows[c] = effects
    req = [sum(1 << j for j, (f, _, _) in enumerate(asks) if f == i) for i in range(4)]
    return rows, req


def infer(punctures):
    """Pairs never observed equal, ignoring a punctured coordinate."""
    return {
        (i, j)
        for i, j in combinations(range(14), 2)
        if i >= 3 or j >= 3
        if all(not (c[i] == c[j] >= 0) for c in punctures)
    }


def dictionary(P):
    used = []
    price = []
    complete = []
    for v in range(14):
        rows, req = color_masks(P, v)
        complete.extend(rows)
        best = covers(rows, sum(req))
        used.extend(best)
        price.append([len(rows), *[len(covers(rows, q)) for q in req], len(best)])
    # A paid deletion can use the dictionary at either endpoint.
    for i, j in P:
        for F in (OLD, *((e,) for e in OLD)):
            for v, w in ((i, j), (j, i)):
                assert any(
                    c[v] == -1
                    and all(
                        (c[w] if x == v else c[x]) != (c[w] if y == v else c[y])
                        for x, y in P + F
                        if (x, y) != (i, j)
                    )
                    for c in used
                )
    lengths = list(map(sum, zip(*price)))
    for C in (complete, used):
        assert set(P).issubset(infer(C))
    return {
        "rows": price,
        "total": lengths,
        "library": used,
        "extra_all": sorted(infer(complete) - set(P)),
        "extra_min": sorted(infer(used) - set(P)),
    }


def _report():
    return {"expiry": rotations(), "punctures": [dictionary(P) for P in graphs()]}


def run(times=None, inputs=None):
    return normalized(_report())


if __name__ == "__main__":
    archive("calendars", run)
