"""Price equal-work reschedules and hold out the credit and orientation."""

from .common import get
from .compiler import replay, schedules
from ..thirtytwo.steering import spill, live
from itertools import product


def run(times, inputs):
    logs = []
    for (tag, cut, plan), base, row in zip(
        schedules(), get("peak"), get("compiler", inputs)["rows"], strict=True
    ):
        candidates = []
        paths = []
        for path in [base[-1], row[-2][-1], row[-1][-1]]:
            if path in paths:
                continue
            paths.append(path)
            for i in range(0, len(path) - 1, 4):
                a, b = path[i : i + 2]
                if a not in map(abs, plan["ops"][b - 19][1:]):
                    h = path[:i] + [b, a] + path[i + 2 :]
                    if h not in paths:
                        paths.append(h)
        for h in paths:
            prog, _ = replay(plan, h)
            cost, (a, b, _, _) = spill(prog, 17)
            candidates.append([cost, live(prog), b - a, spill(prog, 16)[0], h])
        logs.append([tag, candidates])

    def score(ws, rows):
        dif = []
        for tag, g in rows:
            x = min(g, key=lambda z: ws[0] * z[1] + ws[1] * z[2])
            dif.append(x[0] - min(r[0] for r in g))
        return [sum(dif), sum(bool(v) for v in dif), len(rows)]

    tests = []
    for axis in (0, 3, 4):
        for value in sorted({k[axis] for k, r in logs}):
            fit = [r for r in logs if r[0][axis] != value]
            if not fit:
                continue
            test = [r for r in logs if r[0][axis] == value]
            _, w = min(
                (score(w, fit), w) for w in product((1, 4, 16, 64), range(-2, 3))
            )
            tests.append([axis, value, w, score((1, 0), test), score(w, test)])
    fresh = hosts()
    results = []
    for axis in sorted({k[3] for k, r in fresh}):
        fit = [r for r in fresh if r[0][3] != axis]
        test = [r for r in fresh if r[0][3] == axis]
        _, w = min((score(w, fit), w) for w in product((1, 4, 16, 64), range(-2, 3)))
        results.append([axis, w, score((1, 0), test), score(w, test)])
    return dict(logs=logs, tests=tests, hosts=fresh, axes=results)


def hosts():
    from ..thirtytwo.steering import (
        XXIV,
        XXV,
        blocks,
        make,
        library,
        p,
        compile_pair,
        reorder,
        verify,
    )
    from ..thirtytwo.steering import get as archive

    grid = archive("compiler", XXV)
    stock, _ = library()
    lib = list(blocks())
    menu = archive("steering", XXIV)["menu"]
    out = []
    for pos, (h, m, idx, axis, rows) in enumerate(grid["hosts"]):
        if h < 27:
            continue
        core = p.targets(stock[h], 1 << idx, [], [])[0]
        # One physical menu member per address. The treatment reorders
        # this very same DAG, preserving the number of additions and products.
        j = pos % len(rows)
        _, slots = make(lib, [m, *menu[str(m)][j]])
        plan, _ = compile_pair(core, slots, m | 1 << idx)
        v = []
        for candidate in [plan, reorder(plan, False), reorder(plan, True)]:
            verify(candidate)
            cost, (a, b, _, _) = spill(candidate, 17)
            v.append([cost, live(candidate), b - a, spill(candidate, 16)[0]])
        out.append([[m, h, idx, axis, j], v])
    return out
