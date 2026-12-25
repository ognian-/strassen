"""Frequency shifts and reversal costs relative to the old negative sector."""

from collections import Counter

from ..fortyseven.common import get
from ._signs import invoice, observations, sets, train
from .common import old


def collect(L):
    tot = [sum(a) for a in zip(*(x[:-1] for x in L))]
    return [
        tot,
        [sum(a) for a in zip(*(x[-1] for x in L))],
        sorted(Counter(x[8] for x in L).items()),
    ]


def run(times, inputs):
    cross = {(j, i, t): (a, b, v) for j, i, t, a, b, v in get("sectorcheck", inputs)}
    views = {}
    for group, j, T in observations(inputs):
        for (i, p, q, L, H), id, k, z, x, v, a, b in T:
            test = (j, i, L[-1])
            if test in cross:
                assert cross.pop(test) == (a, b, v)
            if id in views:
                assert views[id] == v
            views[id] = v
    assert not cross
    population = list(sets(inputs))
    events = []
    scores = []
    for price in (1, 2):
        history = invoice(train(), price)
        pages = {j: invoice(M[0], price) for _, j, M in population}
        for a, b, c, d, T, R in old("support"):
            if a == price:
                for q, Y in zip(R[:2], [history, pages[T[-1][0]]]):
                    assert [q[0], q[1] * 5, q[2] * 5, q[3]] == Y[:4]
        for group in ("controls", "exchange", "ordered"):
            Y = [M for g, j, M in population if g == group]
            events.append(
                [
                    price,
                    group,
                    [collect([invoice(m[k], price) for m in Y]) for k in range(3)],
                ]
            )
        scores.append([history, sorted(pages.items())])
    return {
        "actual": len(views),
        "replayed": len(get("sectorcheck", inputs)),
        "summary": events,
        "charges": scores,
    }
