"""Exact reloads for a fixed schedule at a hard register limit."""

from collections import Counter, defaultdict

from ..twentyeight.common import XXIV, XXV, get
from ..twentyfive.compiler import reorder
from ..twentyseven.compiler import blocks, live, make, verify
from ..twentysix.compiler import compile_pair, library, p
from ..twentysix.steering import assess, fit


def spill(t, cap, record=False, span=None):
    # Allocate immutable inputs together. Every nonresident live value has
    # a spill copy. Return the outputs in the declared order.
    calls = [(abs(u), abs(v)) for _, u, v in t["ops"]] + [
        (abs(x),) for x in t["outputs"]
    ]
    first = {}
    for j in range(len(calls) - 1, -1, -1):
        for x in calls[j]:
            first.setdefault(x, []).append(j)
    # A shared product with the longest span, earliest source on ties.
    carries = [
        (js[0] - x + 19, -x, js[0])
        for x, js in first.items()
        if x >= 19 and len(js) > 1 and t["ops"][x - 19][0] == "*"
    ]
    if not carries:
        carries = [
            (js[0] - x + 19, -x, js[0])
            for x, js in first.items()
            if x >= 19 and len(js) > 1
        ]
    _, neg, end = max(carries, default=(0, -(len(calls) + 19), -1))
    start = -neg - 19
    if span:
        start, end = span
    limit = cap
    owned = {x for x in first if x < 19}
    trace = []
    evictions = reloads = 0

    def trim(blocked):
        nonlocal evictions
        dropped = []
        while len(owned) > limit:
            x = max(owned - set(blocked), key=lambda j: (first[j][-1], j))
            owned.remove(x)
            evictions += 1
            if record:
                dropped.append(x)
        return dropped

    initial = trim(())
    for i, vals in enumerate(calls):
        limit = cap - int(start < i <= end)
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
        limit = cap - int(start <= i < end)
        after = trim(())
        if record:
            trace.append([add, before, after, sorted(owned)])
    assert not owned and evictions == reloads
    return reloads, [start, end, initial, trace]


def train(cap, prior, other, weight=17):
    panel = get("compiler", XXV)
    from ..twentyeight.common import XXVI

    old = get("compiler", XXVI)
    groups = defaultdict(lambda: defaultdict(list))
    lib = list(blocks())
    examples = {}
    hist = Counter()
    logs = []
    duration = []

    def record(plan, side, n, r, expected, pos):
        candidates = [plan, reorder(plan, False), reorder(plan, True)]
        assert [live(t) for t in candidates] == expected
        traces = [spill(t, cap) for t in candidates]
        costs = [r[0] for r in traces]
        duration.append([max(0, r[1][1] - r[1][0]) for r in traces])
        assert all(v <= cap if c == 0 else v >= cap for c, v in zip(costs, expected))
        price = min(costs)
        hist[side, price] += 1
        logs.append(costs)
        if price and side not in examples:
            w = candidates[costs.index(price)]
            verify(w)
            examples[side] = [pos, w, spill(w, cap, record=True)]
        if other:
            price = min(c + weight * d for c, d in zip(other[len(logs) - 1], costs))
            return (1 + weight) * (32 * n + r) + price
        return 32 * n + r + price

    masks = sorted({r[0] for r in panel["records"]})
    for pos, (row, f) in enumerate(zip(panel["records"], old["features"], strict=True)):
        m, i, j, k, h, a, n, r, _lower, *v = row
        plan, _ = make(lib, row)
        side = "fit" if m in masks[:4] else "late"
        z = [record(plan, side, n, r, v, pos), h, a, -min(v), v[0] - min(v), *f]
        z += duration[-1] + expected_features(v, duration[-1])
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
            z += duration[-1] + expected_features(v, duration[-1])
            groups[side, "all"][h, m].append(z)
            groups[side, "fixed"][h, m, q % 3].append(z)
    from .common import prev

    previous = prev("steering")
    out = {}
    for (side, kind), sub in groups.items():
        train = "fit" if side in ("fit", "late") else "row/old"
        w = fit(groups[train, kind].values())
        frozen = get("steering", XXVI)[f"32/{side}/{kind}"]

        def score(weights):
            return assess(
                (
                    key,
                    [[r[0], sum(a * b for a, b in zip(weights, r[1:]))] for r in rows],
                )
                for key, rows in sub.items()
            )

        ref = []
        for classifier in ("front", "small") if other else ():
            entry = previous[classifier][side + "/" + kind]
            outcome = score(entry["weights"])["counts"]
            assert outcome == entry["trained"]["counts"]
            ref.append(outcome)
        out[side + "/" + kind] = dict(
            controls=ref,
            weights=w,
            trained=score(w),
            old=score(frozen["weights"]),
            baseline=score(prior[side + "/" + kind]["weights"]),
            base=frozen["learned"]["counts"],
            peak=assess(
                (key, [[r[0], r[3], r[1], r[2], r[4]] for r in rows])
                for key, rows in sub.items()
            ),
        )
    return dict(front=out, examples=examples, hist=sorted(hist.items()), prices=logs)


def expected_features(v, d):
    return [*v, *[int(a > 17) * b for a, b in zip(v, d)]]


def run(times, inputs):
    import json

    from ..thirty.common import earlier
    from .common import prev

    panel = earlier("steering")["cold"]
    primary = train(17, panel["front"], None)
    full = train(16, panel["front"], primary["prices"])
    assert len(full["prices"]) == 44424 and full["hist"] == [
        (tuple(k), v) for k, v in prev("steering")["hist"]
    ]
    groups = defaultdict(list)
    for k, pos, f, i, j, h, (a, b), c, d in json.loads(
        (inputs / "schedules.json").read_text()
    )["rows"]:
        groups[k, pos].append([17 * c + d, h, b - a, a, b, f, i, j])
    # Within-program choice, fit on the other carry classes.
    fits = []
    for fold in (0, 1):
        for size in (2, 3, 8):
            w = fit(
                [
                    [x[:size] for x in g]
                    for (k, pos), g in groups.items()
                    if k % 3 != fold
                ]
            )
            report = assess(
                ((k, pos), [[x[0], sum(a * b for a, b in zip(x[1:], w))] for x in g])
                for (k, pos), g in groups.items()
                if k % 3 == fold
            )
            fits.append([fold, size, w, report])
    return dict(front=full["front"], hist=full["hist"], actual=fits)
