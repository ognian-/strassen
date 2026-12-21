"""Early disclosure of two insertions, static transitions without a reset flag."""

from functools import cache
from itertools import combinations, product

from ..twentyfive.fold import graph
from ..twentyseven.fold import BITS, intersections
from .common import XXIV, get


def partitions(xs):
    if not xs:
        yield []
        return
    for p in partitions(xs[1:]):
        yield [[xs[0]], *p]
        for j, g in enumerate(p):
            yield p[:j] + [[xs[0], *g]] + p[j + 1 :]


def run(times, inputs):
    panel = get("fold")
    cells = get("dispatch", XXIV)["cells"]
    n, fail, groups = graph(cells, 2)
    assert n == 103
    safe = {tuple(sorted(q)) for g in groups for q in combinations(g, 2)}
    assert len(safe) == n

    @cache
    def allowed(g):
        return all(intersections(g, cells))

    @cache
    def two(x, y):
        return x == y or tuple(sorted([x, y])) in safe

    # For just one refill, distinct final masks might still share the
    # last two updates. Cover initial masks by all compatible subsets.
    # This relaxes deterministic transitions and yields a lower bound.
    finals = groups
    from ..twentyfive.fold import cover

    def bounded(b, c):
        final = {}
        for x in range(512):
            final.setdefault(x | b | c, []).append(x)
        pieces = [
            sorted(x for t in group for x in final.get(t, ())) for group in finals
        ]
        # Branch only on failed intersections. Each feasible subset
        # of a failing set omits at least one member.
        seen = set()
        good = set()

        def visit(t):
            if not t or t in seen:
                return
            seen.add(t)
            if allowed(t) and allowed(tuple(x | b for x in t)):
                good.add(t)
                return
            # Shrink the obstruction first. Any solution omits a
            # member of this subset. This avoids a full power set.
            bad = t
            for x in t:
                z = tuple(y for y in bad if x != y)
                if z and not (allowed(z) and allowed(tuple(v | b for v in z))):
                    bad = z
            for x in bad:
                visit(tuple(y for y in t if x != y))

        for block in pieces:
            visit(tuple(block))
        maximal = []
        for t in sorted(good, key=lambda t: (-len(t), t)):
            if not any(
                len(h) > len(t) and t[0] in h and set(t) <= set(h) for h in maximal
            ):
                maximal.append(t)
        selected, extra = cover(sorted(maximal))
        return [len(selected), max(map(len, pieces)), extra[-1]]

    assert not fail
    lower = []
    out = []
    for b, c in product(BITS, repeat=2):
        groups = []
        raw = 0
        for x in range(512):
            if x & (b | c):
                continue
            local = sorted({x, x | b, x | c, x | b | c})
            opt = None
            for part in sorted(partitions(local), key=len):
                if not all(
                    allowed(tuple(g)) and allowed(tuple(v | b for v in g)) for g in part
                ):
                    continue
                if opt is None:
                    opt = len(part)
                # All images under b must be contained in one block.
                if all(any(all((v | b) in h for v in g) for h in part) for g in part):
                    break
            raw += opt
            groups += part
        ids = {x: i for i, g in enumerate(groups) for x in g}
        # Use the fully updated member on all unrestricted later steps.
        rows = []
        for i, g in enumerate(groups):
            v = max(g)
            table = [ids[v | e] for e in BITS]
            table[BITS.index(b)] = ids[g[0] | b]
            row = [intersections(g, cells), table]
            assert all(row[0])
            rows.append(row)
        for x in range(512):
            t = ids[x]
            for e in [b, c]:
                x |= e
                t = rows[t][1][BITS.index(e)]
                assert x in groups[t]
            assert max(groups[t]) == x
        for x in range(512):
            if x & b and x & c:
                assert all(rows[ids[x]][1][j] == ids[x | v] for j, v in enumerate(BITS))
        # If b is known only after its insertion the memory was initialized
        # without the pair. Every pair of initial states has a length <=3 separator.
        extra = sum(
            two(x | b | c, y | b | c)
            and x | b | c != y | b | c
            and allowed((x, y))
            and allowed((x | b, y | b))
            for x in range(512)
            for y in range(x)
        )
        assert raw == len(groups)
        lower.append([b, c, *bounded(b, c)])
        out.append([b, c, raw, len(groups), extra, groups])
    # Lower bound for every alphabet with <9 signals, using only
    # repeated-letter words. Each edge can save at most one state.
    edges = {}
    for b in BITS:
        edges[b] = {
            (x, y)
            for x in range(512)
            for y in range(x)
            if two(x | b, y | b) and allowed((x, y)) and allowed((x | b, y | b))
        }
    collisions = [[b, c, len(edges[b] & edges[c])] for b, c in combinations(BITS, 2)]
    return dict(
        control=panel["control"],
        prior=panel["partitions"],
        pairs=out,
        collisions=collisions,
        one_refill=lower,
    )
