"""Transpose the retained-scalar plans on the actual product order."""

from collections import Counter, defaultdict

from ..twentyeight.steering import live, spill, verify
from ..twentynine.boundary import c, schedule
from .common import earlier, old


def reverse(base, slots, proof, flip=False):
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
        if flip:
            q.reverse()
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


def alternatives(rows, inv, b):
    # Every demand is charged once. Enumerate which additional row crosses.
    for carry in sorted((set(rows) | c.units) - set(inv)):
        keep = tuple(sorted(set(inv) | {carry}))
        cap = b - len(set(rows) - set(keep))
        if cap < len(set(keep) - c.units):
            continue
        a = schedule(tuple(sorted(c.units)), keep, cap)
        if a is None:
            continue
        z = schedule(keep, rows, b - len(a))
        if z is not None:
            assert len(a) + len(z) == b
            yield [carry, a, z]


def interleave(plan, cut, rev):
    # All reductions through the seven adjoints precede the remaining block.
    mapping = {i: i for i in range(19)}
    ops = []

    def visit(i):
        j = abs(i)
        if j not in mapping:
            op, a, b = plan["ops"][j - 19]
            if rev:
                y = visit(b)
                x = visit(a)
            else:
                x = visit(a)
                y = visit(b)
            ops.append([op, x, y])
            mapping[j] = len(ops) + 18
        return mapping[j] if i > 0 else -mapping[j]

    end = {
        abs(x) for op, u, v in plan["ops"][cut - 18 :] for x in (u, v) if abs(x) <= cut
    }
    end.update(abs(x) for x in plan["outputs"] if abs(x) <= cut)
    assert len(end) == 7
    for i in sorted(end, reverse=rev):
        visit(i)
    assert len(ops) == cut - 18
    out = list(map(visit, plan["outputs"]))
    assert len(ops) == len(plan["ops"])
    return dict(plan, ops=ops, outputs=out)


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

    panel = old("schedules")
    earlier_rows = {(i, j): (mult, x) for i, j, mult, *x in panel["rows"]}
    choices = {}
    for k, (rows, inv, b, n, q) in enumerate(earlier("boundary")["winners"]):
        rows, inv = tuple(map(tuple, rows)), tuple(map(tuple, inv))
        g = groups[rows, b]
        candidates = list(alternatives(rows, inv, b))
        assert candidates and any(list(w[0]) == q[0] for w in candidates)
        choices[k] = [w[0] for w in candidates]
        for pos, base, slots in g:
            mult, prev = earlier_rows.pop((k, pos))
            assert mult == n // len(g)
            best = None
            for j, w in enumerate(candidates):
                for flip in range(2):
                    marks, plan = reverse(base, slots, w, flip)
                    if list(w[0]) == q[0] and not flip:
                        assert prev == marks
                    assert marks[3] >= len(slots)
                    for rev in range(2):
                        v = interleave(plan, marks[1], rev)
                        bound = live(v)
                        trial = [bound, j, flip, rev]
                        if best is None or trial < best:
                            best = trial
                            save = v
                        if bound == len(v["outputs"]):
                            break
            verify(save)
            hist[prev[-2], best[0]] += mult
            cases.append([k, pos, mult, *best])
            if example is None or best[0] < example[0]:
                example = [best[0], k, pos, save]
    assert not earlier_rows and sum(hist.values()) == 52992
    return dict(rows=cases, hist=sorted(hist.items()), example=example, carries=choices)
