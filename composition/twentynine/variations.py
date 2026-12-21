"""Simultaneous exchanges in both eight-dimensional quotients."""

from ..twentyeight.variations import systems_for_exchange
from ..twentytwo.variations import reduce_row
from .common import old


def insert(tab, v):
    t = reduce_row(tab, v)
    if not t:
        return False
    j = min(t)
    tab[j] = {i: x / t[j] for i, x in t.items()}
    return True


def rank(rows):
    t = {}
    for v in rows:
        insert(t, v)
    return len(t)


def run(times, inputs):
    pool, systems, low, exponent, *_ = systems_for_exchange(times)
    prev = old("variations")
    fixed = prev["flags"][1][1]
    core, top = fixed[:-8], fixed[-8:]
    assert len(core) == 352 and len(pool) == 8002 and len(low) == 7418
    rest = range(len(low), len(pool))
    reduced = []
    for sys in systems:
        tab = {}
        for i in core:
            assert insert(tab, sys[i])
        reduced.append({i: reduce_row(tab, sys[i]) for i in rest})

    def ranks(ids):
        return [rank([sys[i] for i in ids]) for sys in reduced]

    assert ranks(top) == [8, 8]
    # All rows are given their own address even if the image is proportional.
    live = [i for i in rest if all(r[i] for r in reduced)]
    basis = []
    for i in sorted(live, key=lambda i: (i in top, i)):
        m = len(basis) + 1
        if ranks([*basis, i]) == [m, m]:
            basis.append(i)
        if m == 8 and len(basis) == 8:
            break
    exchanges = []
    for k, j in enumerate(top):
        choice = [
            i
            for i in live
            if i not in top and ranks([*top[:k], i, *top[k + 1 :]]) == [8, 8]
        ]
        alternative = [i for i in rest if i != j]
        reduced_rank = rank([reduced[1][i] for i in alternative])
        exchanges.append([j, choice, reduced_rank])
    return dict(
        prefix=core,
        top=top,
        live=live,
        alternative=basis,
        ranks=ranks(basis),
        exchanges=exchanges,
        images=[rank(list(s.values())) for s in reduced],
    )
