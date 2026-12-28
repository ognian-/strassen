"""Installation versus use of cell sensors with a late crossing request."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..fiftyfive import squares, toward


def panel(a, b, live, mask):
    # Possible words and tested coordinates are separate bitsets.
    code = [toward.inversions(w) for w in live]
    rows = tuple(sum(1 << j for j, x in enumerate(code) if x[i]) for i in range(a * b))
    world = (1 << len(live)) - 1
    F = tuple(
        sorted(
            {
                q
                for i, q in enumerate(rows)
                if q not in (0, world) and (rows.count(q) > 1 or mask >> i & 1)
            }
        )
    )
    alltests = tuple(sorted(set(rows) - {0, world}))
    bundles = tuple(
        tuple(sorted(set(rows[j * b : (j + 1) * b]) & set(F))) for j in range(a)
    )
    return world, F, alltests, bundles, rows


@cache
def price(data, tests, targets, early=0):
    """Minimum further probes following up to early paid queries.

    The unknown target bundle is announced after the early transcript.
    """
    if all(not any(0 < data & q < data for q in bundle) for bundle in targets):
        return 0
    if not early and len(targets) > 1:
        return max(price(data, tests, (B,)) for B in targets)
    choices = []
    for q in tests:
        yes = data & q
        if yes and yes != data:
            choices.append(
                int(not early)
                + max(
                    price(s, tests, targets, max(0, early - 1))
                    for s in (yes, data ^ yes)
                )
            )
    return min(choices, default=1000)


def census(a, b):
    W = squares.words((a, b, 0))
    path = {w: frozenset(squares.walk(w)) for w in W}
    graphs = {frozenset()}
    for p in path.values():
        graphs.update([g | p for g in graphs])
    tally = Counter()
    for graph in sorted(graphs - {frozenset()}, key=sorted):
        live = [w for w in W if path[w] <= graph]
        for mask in range(1 << (a * b)):
            whole, F, A, bundles, _ = panel(a, b, live, mask)
            x = price(whole, F, (F,))
            y = price(whole, A, (F,))
            assert y <= x <= len(F)
            z = tuple(price(whole, A, bundles, k) for k in range(3))
            tally[(len(F), x, y, z)] += 1
    marg = Counter()
    for k, c in tally.items():
        marg[k[0]] += c
    assert sum(marg.values()) == (len(graphs) - 1) * 2 ** (a * b)
    return {
        "size": [a, b],
        "live": len(graphs) - 1,
        "counts": [[*k, c] for k, c in sorted(tally.items())],
        "fixed": sorted(marg.items()),
    }


def names(a, b, mask):
    W = squares.words((a, b, 0))
    whole, F, A, bundles, rows = panel(a, b, W, mask)
    targets = tuple((q,) for q in F)
    options = []
    for i, q in enumerate(rows):
        if q in F:
            continue
        T = tuple(sorted((*F, q)))
        options.append(
            [i, price(whole, T, (F,)), [price(whole, T, bundles, t) for t in range(5)]]
        )
    all_prices = []
    for title, T in (("protected", F), ("all", A)):
        all_prices.append(
            [
                title,
                price(whole, T, (F,)),
                [price(whole, T, targets, t) for t in range(5)],
                [price(whole, T, bundles, t) for t in range(5)],
            ]
        )
    fixed = []
    for k in range(5):
        rem = []
        for probes in combinations(A, k):
            groups = [whole]
            for q in probes:
                groups = [z for x in groups for z in (x & q, x & ~q) if z]
            rem.append(max(price(x, A, bundles) for x in groups))
        fixed.append(min(rem))
    return {
        "mask": mask,
        "classes": len({tuple(bool(f >> i & 1) for f in F) for i in range(len(W))}),
        "variable": len(F),
        "one": options,
        "prices": all_prices,
        "fixed_early_row": fixed,
    }


def run(times, inputs):
    live = [census(a, 2) for a in (2, 3)]
    plus = sum(1 << i for i in (1, 3, 5, 7))
    square = names(3, 3, plus)
    one = []
    for b in range(1, 34):
        W = squares.words((1, b, 0))
        whole, F, A, _, _ = panel(1, b, W, (1 << b) - 1)
        n = price(whole, A, (F,))
        assert n == b.bit_length()
        one.append([b, n])
    return {"census": live, "cross": square, "row": one}
