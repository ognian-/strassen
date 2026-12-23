"""Verify every signed edit and replay its best physical order on every chart."""

from .compiler import alternatives, c
from ..fortyone.isotypes import canonical
from .common import get
from ..thirtyeight.compiler import model


def peak(plan):
    ops, full, _, uses = model(plan, 0)
    layer = {full}
    log = []
    for depth in range(48):
        layer = {
            u
            for m in layer
            for i in ops
            if m >> i & 1 and not m & ops[i]
            for u in [m ^ (1 << i)]
            if sum(1 for v, h in uses.items() if not v & u and h & (u | 1)) <= 16
        }
        log.append(len(layer))
        if not layer:
            return log
    raise AssertionError("peak 16")


def run(times, inputs):
    panel = get("compiler", inputs)
    base = next(iter(c.schedules()))[2]
    cases = list(alternatives(base))
    peaks = [peak(t) for _, t in cases]
    sig, cols = canonical(base)
    result = []
    for tag, _, graph in c.schedules():
        sig2, col = canonical(graph)
        assert sig == sig2 and len(set(col.values())) == len(col)
        back = {v: i for i, v in col.items()}
        ren = {i: back[v] for i, v in cols.items()}
        choices = {tuple(edit): t for edit, t in alternatives(graph)}
        assert len(choices) == len(cases)
        checks = 0
        for (edit, tests), (key, plan) in zip(panel, cases, strict=True):
            assert edit == key
            t = choices[tuple(ren[i] for i in key)]
            assert set(map(abs, t["outputs"])) == {ren[abs(i)] for i in plan["outputs"]}
            for i, (op, a, b) in enumerate(plan["ops"], 19):
                other, x, y = t["ops"][ren[i] - 19]
                assert other == op and {abs(x), abs(y)} == {ren[abs(a)], ren[abs(b)]}
            orders = [
                [ren[i] for i, m in z[-1][2]]
                for cap, log, bans in tests
                for z in log
                if z[-1]
            ]
            if not orders:
                order = []
                while len(order) < 48:
                    order.append(
                        next(
                            i
                            for i, (_, a, b) in enumerate(t["ops"], 19)
                            if i not in order
                            and all(abs(x) < 19 or abs(x) in order for x in (a, b))
                        )
                    )
                orders = [order]
            for order in orders:
                c.replay(t, order)
                checks += 1
        result.append([tag, checks, sorted(ren.items())])
    return dict(peaks=peaks, maps=result)
