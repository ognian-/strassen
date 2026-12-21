"""Order verified adjoints by targeted deadlines and carry lifetimes."""

from collections import Counter
from itertools import combinations

from ..thirtyone.schedules import alternatives, c, interleave, live, reverse, verify
from .common import earlier, prev


def order(plan, cut, wire, early=(), bias=0):
    before = set(range(19, cut + 1))
    after = set(range(cut + 1, len(plan["ops"]) + 19))
    dag = {i: {abs(x), abs(y)} for i, (_, x, y) in enumerate(plan["ops"], 19)}
    active = set.union(*dag.values()) - set(dag)
    lower = len(active)
    end = (
        set().union(*(dag[i] for i in after)) | set(map(abs, plan["outputs"]))
    ) - after
    assert len(end) == 7 and wire in end
    uses = Counter(v for t in dag.values() for v in t)
    uses.update(map(abs, plan["outputs"]))
    ren = {i: i for i in active}
    ops = []
    needed = set(early)
    for i in sorted(before, reverse=True):
        if i in needed:
            needed.update(dag[i])

    def priority(i):
        return (
            i not in needed,
            -sum(uses[j] == 1 for j in dag[i]),
            -uses[i] * (bias == 1),
            i if bias == 0 else -i,
        )

    def signed(i):
        return ren[abs(i)] * (1 if i > 0 else -1)

    for group in (before, after):
        while group:
            i = min((i for i in group if dag[i] <= active), key=priority)
            group.remove(i)
            op, x, y = plan["ops"][i - 19]
            ops.append([op, signed(x), signed(y)])
            ren[i] = 18 + len(ops)
            for x in dag[i]:
                uses[x] -= 1
                if not uses[x]:
                    active.remove(x)
            active.add(i)
        if group is before:
            assert active == end
    obj = dict(plan, ops=ops, outputs=list(map(signed, plan["outputs"])))
    verify(obj)
    stop = max(
        [j for j, t in dag.items() if wire in t]
        + [len(ops) + 19 + j for j, x in enumerate(plan["outputs"]) if abs(x) == wire],
        key=lambda j: ren.get(j, j),
    )
    return obj, ren, [ren[wire] - 19, ren.get(stop, stop) - 19], lower


def labels(plan):
    vals = [()] + [tuple(int(i == j) for j in range(18)) for i in range(18)]

    def val(i):
        return tuple(x if i > 0 else -x for x in vals[abs(i)])

    result = {}
    for i, (op, a, b) in enumerate(plan["ops"], 19):
        u, v = val(a), val(b)
        if op == "*":
            result[u, v] = i
            vals.append(())
        else:
            vals.append(tuple(x + y for x, y in zip(u, v)))
    return result


def run(times, inputs):
    from .steering import spill

    panel = prev("schedules")
    cells = c.get("compiler", c.XXV)["records"]
    lib = list(c.blocks())
    trials = earlier("boundary")["winners"]
    ex = panel["example"]
    prior = prev("joint")
    data = prior["compiler"][-1][1]["times"]
    deadlines = [min(v) + 4 for v in zip(*data)]
    missing = []
    for q in combinations(range(len(deadlines)), 3):

        def fits(h):
            return any(all(r[i] <= deadlines[i] for i in h) for r in data)

        if not fits(q) and all(fits(h) for h in combinations(q, 2)):
            missing.append(q)
    assert len(missing) == 16
    improved = []
    samples = []
    hist = Counter()
    for k, pos, mult, peak, j, f, r in panel["rows"]:
        if peak != 18:
            continue
        rows, inv, b, n, proof = trials[k]
        base, slots = c.make(lib, cells[pos])
        choices = list(alternatives(tuple(map(tuple, rows)), tuple(map(tuple, inv)), b))
        for flip in range(2):
            (wire, cut, *_), plan = reverse(base, slots, choices[j], flip)
            if flip == f:
                dfs = interleave(plan, cut, r)
                assert live(dfs) == 18
                verify(dfs)
            prod = labels(plan)
            ids = sorted(prod)
            for bias in (0, 1, 2):
                for key in [(), (wire,), tuple(prod.values())]:
                    obj, ren, span, lb = order(plan, cut, wire, key, bias)
                    high = live(obj)
                    hist[lb, high] += 1
                    samples.append(
                        [
                            k,
                            pos,
                            flip,
                            bias,
                            len(key),
                            high,
                            span,
                            *[spill(obj, h, span=span)[0] for h in (16, 17)],
                        ]
                    )
            if [k, pos] == ex[1:3]:
                assert [[list(a), list(b)] for a, b in ids] == prior["products"]
                for h in missing:
                    task = [prod[ids[i]] for i in h]
                    obj, ren, _, _ = order(plan, cut, wire, task)
                    stamp = [ren[x] - 18 for x in task]
                    improved.append(
                        [
                            flip,
                            h,
                            stamp,
                            live(obj),
                            all(x <= deadlines[i] for i, x in zip(h, stamp)),
                        ]
                    )
    return dict(
        front=sorted(hist.items()), examples=improved, deadlines=deadlines, rows=samples
    )
