"""Exhaustive sets of locations that can beat each disclosure bound."""

from ..fiftythree._phase import control, generate
from ..fiftythree.initialphase import cheaper, prices, verify
from ._phasebox import S, find, triggers
from .common import old


def run(times, inputs):
    units, rows = generate()
    assert S == units
    controls = control(rows)
    bills = prices(S)
    source = old("initialphase")
    candidates = verify(S, rows, bills)
    assert [list(t)[:1] + [list(t[1]), *t[2:]] for t in candidates] == source["cases"]
    assert not list(cheaper(S, rows, bills))
    tests = triggers()
    a = [[[], []] for i in range(12)]
    for mark, p, q in rows:
        accepted = find(p, q, tests)
        for i, k in accepted:
            a[i][k].append(mark)
    for i, (b, c) in enumerate(a):
        assert b and c and set(b).isdisjoint(c), (i, len(b), len(c), set(b) & set(c))
    return {
        "triples": len(rows),
        "policies": sum(len(p) + len(q) for g, p, q in rows),
        "faces": controls,
        "bounds": a[:6],
        "optima": a[6:],
    }
