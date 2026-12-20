"""Paired compatibility on the forced queue and a third same-leg quotient."""

from .common import get, batch, XXIII, XXIV, group


def forced():
    tab = {
        (k, r[0]): [r[2], r[3], len(r) - 9, *r[9:]]
        for k, rows in get("continue_span", XXIII)["rows"].items()
        for r in rows
        if not r[1]
    }
    for k, rows in get("matrix", XXIV).items():
        for r in rows:
            if not r[1]:
                assert (k, r[0]) in tab
    for r in group("another_direction"):
        k, m = r["host"], r["mask"]
        yield k, [m, *tab[k, m]]


def run(times, inputs):
    result = batch("cross", list(forced()), times, 3)
    assert sum(map(len, result.values())) == 121
    return result
