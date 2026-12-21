"""Transpose the retained-scalar plans on the actual product order."""

from collections import Counter, defaultdict

from ..twentyeight.steering import live, spill, verify
from ..twentynine.boundary import c
from .common import old


def reverse(base, slots, proof):
    carry, front, back = proof
    ids = list(c.p.indices(base["mask"]))
    rows = [tuple(w[i] for i in ids) for w in slots.values()]
    ops = base["ops"][
        : next(i for i, t in enumerate(base["ops"]) if t[0] == "*") + len(rows)
    ]
    start = 19 + len(ops) - len(rows)
    terms = defaultdict(list)

    def feed(y, k):
        v = c.p.orient(y)
        terms[v].append(k if v == y else -k)

    for i, r in enumerate(rows):
        feed(r, start + i)

    def total(r):
        q = terms.pop(r)
        a = q[0]
        for b in q[1:]:
            ops.append(["+", a, b])
            a = len(ops) + 18
        return a

    def transpose(plan):
        for r, u, v, s in reversed(plan):
            r, u, v = map(tuple, (r, u, v))
            y = total(r)
            if r != tuple(a + s * b for a, b in zip(u, v)):
                y = -y
            feed(u, y)
            feed(v, s * y)

    transpose(back)
    # Materialize all seven adjoints before reversing the first block.
    assert len(terms) == 7
    for r in sorted(terms):
        terms[r] = [total(r)]
    wire = abs(terms[tuple(carry)][0])
    cut = len(ops) + 18
    transpose(front)
    outputs = [total(r) for r in sorted(c.units, reverse=True)]
    assert not terms
    plan = dict(base, ops=ops, outputs=outputs, adds=len(ops) - len(rows))
    assert plan["adds"] == base["adds"]
    verify(plan)
    uses = [19 + i for i, (_, a, b) in enumerate(ops) if wire in (abs(a), abs(b))] + [
        19 + len(ops) + j for j, t in enumerate(outputs) if abs(t) == wire
    ]
    assert wire <= cut < max(uses)
    return [wire, cut, max(uses), live(plan), spill(plan, 16)[0]], plan


def run(times, inputs):
    panel = c.get("compiler", c.XXV)
    lib = list(c.blocks())
    groups = defaultdict(list)
    for pos, *_ in c.get("order", c.XXVI):
        row = panel["records"][pos]
        base, slots = c.make(lib, row)
        ids = list(c.p.indices(row[0]))
        rows = tuple(
            sorted({c.p.orient(tuple(w[i] for i in ids)) for w in slots.values()})
        )
        s = next(i for i, t in enumerate(base["ops"]) if t[0] == "*")
        groups[rows, row[7] - s - len(slots) + 6].append((pos, base, slots))
    cases = []
    hist = Counter()
    example = None
    for k, (rows, inv, b, n, q) in enumerate(old("boundary")["winners"]):
        g = groups[tuple(map(tuple, rows)), b]
        assert n % len(g) == 0
        for pos, base, slots in g:
            witness, plan = reverse(base, slots, q)
            hist[tuple(witness[-2:])] += n // len(g)
            cases.append([k, pos, n // len(g), *witness])
            if example is None:
                example = plan
    assert sum(hist.values()) == 52992
    return dict(rows=cases, hist=sorted(hist.items()), example=example)
