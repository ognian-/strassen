"""Two colliding signed blocks with all assignments of the common outputs."""

from collections import Counter, defaultdict
from itertools import combinations, product

from ..twentythree.compiler import (
    UNIT,
    blocks,
    combine,
    compile_slots,
    p,
    standard,
    verify,
)
from ..twentythree.hybrids import charges, expand
from .common import get


def menus():
    sets = defaultdict(list)
    for i, (m, r) in enumerate(blocks()):
        sets[m].append(i)
    for (m, left), (n, right) in combinations(sets.items(), 2):
        if (m & n).bit_count() != 2:
            continue
        axis = "row" if len({x // 3 for x in p.indices(m & n)}) == 1 else "column"
        for k in (0, *(1 << i for i in p.indices(m & n)), m & n):
            yield m | n, axis, m & n, k, left, right


def partial(b, term, mask):
    return combine(
        {},
        [
            (u, v, tuple(x * (mask >> i & 1) for i, x in enumerate(w)))
            for u, v, w in term
            if any(w[i] for i in p.indices(mask))
        ],
    )


def features(slots):
    return {(i, z) for u, v in slots for i, z in enumerate([u, v]) if z not in UNIT}


def compile_pair(a, b, m):
    together = combine(a, [(u, v, w) for (u, v), w in b.items()])
    assert all(any(w) and max(map(abs, w)) == 1 for w in together.values())
    plan = compile_slots(together, m)
    verify(plan)
    return plan, together


def price(plan):
    return 32 * plan["products"] + plan["adds"]


def run(times, inputs):
    # Complete each of the 100 controls, then request the identical six dots.
    controls = [expand(r["program"]) for r in get("compiler")["front"]]
    old = charges(*zip(*controls))
    lib = list(blocks())
    parts = {}

    def sub(i, m):
        if (i, m) not in parts:
            parts[i, m] = partial(i, lib[i][1], m)
        return parts[i, m]

    hist = Counter()
    best = {}
    compact = []
    examples = {}
    for m, axis, over, k, left, right in menus():
        for i, j in product(left, right):
            x, y = sub(i, (m ^ over) | k), sub(j, m ^ k)
            plan, z = compile_pair(x, y, m)
            hit = len(x.keys() & y.keys())
            forms = len(features(x) & features(y))
            cost = price(plan)
            loc = [m, i, j, k]
            record = [
                *loc,
                hit,
                forms,
                plan["products"],
                plan["adds"],
                plan["lower"],
                plan["peak"],
            ]
            compact.append(record)
            assert plan["products"] == len(x) + len(y) - hit
            hist[hit, forms, plan["adds"] - plan["lower"]] += 1
            if (hit, forms) not in examples:
                examples[hit, forms] = record
            key = m, plan["products"]
            if key not in best or [cost, plan["peak"]] < best[key][:2]:
                best[key] = [cost, plan["peak"], loc, plan]
    baselines = []
    for m in sorted(set(k[0] for k in best)):
        t = compile_slots(combine({}, standard(m)), m)
        verify(t)
        scores = [a + 32 * b for a, b in old[m]]
        v = min(r[0] for k, r in best.items() if k[0] == m)
        baselines.append(
            [
                m,
                price(t),
                v,
                min(scores),
                scores.index(min(scores)),
                sum(x > v for x in scores),
                scores,
            ]
        )
    return dict(
        records=compact,
        hist=sorted(hist.items()),
        examples=list(examples.values()),
        controls=baselines,
        front=[r[2:] for k, r in sorted(best.items())],
    )
