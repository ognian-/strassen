"""Exact reloads for a fixed schedule at a hard register limit."""

from collections import defaultdict, Counter
from ..twentyfive.compiler import reorder
from ..twentysix.compiler import library, p, compile_pair
from ..twentysix.steering import assess, fit
from .common import get, XXIV, XXV
from .compiler import blocks, make, live, verify


def spill(t, cap=17, record=False):
    # Allocate immutable inputs together. Every nonresident live value has
    # a spill copy. Return the outputs in the declared order.
    calls = [(abs(u), abs(v)) for _, u, v in t["ops"]] + [
        (abs(x),) for x in t["outputs"]
    ]
    first = {}
    for j in range(len(calls) - 1, -1, -1):
        for x in calls[j]:
            first.setdefault(x, []).append(j)
    owned = {x for x in first if x < 19}
    trace = []
    evictions = reloads = 0

    def trim(blocked):
        nonlocal evictions
        dropped = []
        while len(owned) > cap:
            x = max(owned - set(blocked), key=lambda j: (first[j][-1], j))
            owned.remove(x)
            evictions += 1
            if record:
                dropped.append(x)
        return dropped

    initial = trim(())
    for i, vals in enumerate(calls):
        add = [x for x in vals if x not in owned]
        reloads += len(add)
        owned.update(vals)
        before = trim(vals)
        assert all(x in owned for x in vals)
        for x in vals:
            assert first[x].pop() == i
            if not first[x]:
                owned.remove(x)
        if i < len(t["ops"]):
            owned.add(i + 19)
        after = trim(())
        if record:
            trace.append([add, before, after, sorted(owned)])
    assert not owned and evictions == reloads
    return reloads, [initial, trace]


def run(times, inputs):
    panel = get("compiler", XXV)
    old = get("compiler")
    groups = defaultdict(lambda: defaultdict(list))
    lib = list(blocks())
    examples = {}
    hist = Counter()
    logs = []

    def record(plan, side, n, r, expected, pos):
        candidates = [plan, reorder(plan, False), reorder(plan, True)]
        assert [live(t) for t in candidates] == expected
        costs = [spill(t)[0] for t in candidates]
        assert all((c == 0) == (v <= 17) for c, v in zip(costs, expected))
        price = min(costs)
        hist[side, price] += 1
        logs.append(costs)
        if price and side not in examples:
            w = candidates[costs.index(price)]
            verify(w)
            examples[side] = [pos, w, spill(w, record=True)]
        return 32 * n + r + price

    masks = sorted({r[0] for r in panel["records"]})
    for pos, (row, f) in enumerate(zip(panel["records"], old["features"], strict=True)):
        m, i, j, k, h, a, n, r, _lower, *v = row
        plan, _ = make(lib, row)
        side = "fit" if m in masks[:4] else "late"
        z = [record(plan, side, n, r, v, pos), h, a, -min(v), v[0] - min(v), *f]
        groups[side, "all"][m].append(z)
        groups[side, "fixed"][m, i, j].append(z)
    hosts, _ = library()
    menu = get("steering", XXIV)["menu"]
    for pos, ((h, m, idx, axis, rows), obs) in enumerate(
        zip(panel["hosts"], old["hosts"], strict=True)
    ):
        core = p.targets(hosts[h], 1 << idx, [], [])[0]
        side = axis + ("/new" if h >= 27 else "/old")
        for q, ((i, j, k), (_, u, a, n, r, _lower, *v), t) in enumerate(
            zip(menu[str(m)], rows, obs, strict=True)
        ):
            _, slots = make(lib, [m, i, j, k])
            plan, _ = compile_pair(core, slots, m | 1 << idx)
            z = [
                record(plan, side, n, r, v, [pos, q]),
                u,
                a,
                -min(v),
                v[0] - min(v),
                *t,
            ]
            groups[side, "all"][h, m].append(z)
            groups[side, "fixed"][h, m, q % 3].append(z)
    out = {}
    for (side, kind), sub in groups.items():
        train = "fit" if side in ("fit", "late") else "row/old"
        w = fit(groups[train, kind].values())
        frozen = get("steering")[f"32/{side}/{kind}"]

        def score(weights):
            return assess(
                (
                    key,
                    [[r[0], sum(a * b for a, b in zip(weights, r[1:]))] for r in rows],
                )
                for key, rows in sub.items()
            )

        out[side + "/" + kind] = dict(
            weights=w,
            trained=score(w),
            old=score(frozen["weights"]),
            base=frozen["learned"]["counts"],
            peak=assess(
                (key, [[r[0], r[3], r[1], r[2], r[4]] for r in rows])
                for key, rows in sub.items()
            ),
        )
    return dict(front=out, examples=examples, hist=sorted(hist.items()), prices=logs)
