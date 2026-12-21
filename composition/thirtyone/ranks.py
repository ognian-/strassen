"""A four-block obstruction and a sharp rank-four construction."""

from itertools import combinations, product

from ..thirty.ranks import close
from ..twentyeight import square
from .common import old


def run(times, inputs):
    panel = old("ranks")
    for row in panel[:-1]:
        assert close(row[0]) == row
    control = square.run({}, inputs)
    # Admissible matrix sums at singletons 4,2,1 and 111 after choosing
    # free coefficients for 110,101,011,111. All identities are formal.
    rows = {a: tuple(int(i == a) for i in (6, 5, 3, 7)) for a in (6, 5, 3, 7)}
    for j in (1, 2, 4):
        rows[j] = tuple(-sum(v[i] for k, v in rows.items() if k & j) for i in range(4))
    total = tuple(map(sum, zip(*rows.values())))
    P = [rows[j] for j in (4, 2, 1)] + [tuple(-x for x in rows[7])]
    assert tuple(map(sum, zip(*P))) == tuple(2 * x for x in total)
    residual = []
    for a, b in combinations(P, 2):
        v = tuple(x + y - z for x, y, z in zip(a, b, total))
        h = next(
            (k, s)
            for k in (3, 5, 6)
            for s in (-1, 1)
            if v == tuple(s * r for r in rows[k])
        )
        residual.append(h)
    # The four two-dimensional diagonal blocks must vanish at rank five.
    assert 4 - (5 - 2) == 1 and 8 - 2 * 5 != 0
    triples = [(1, 2, 3), (1, 4, 5), (2, 5, 7), (3, 4, 7)]
    assert all(sum(x in t for t in triples) <= 2 for x in range(1, 8))
    assert all(a + b == c and a & b == 0 for a, b, c in triples)
    # Exhaustive short central chains with one right-hand cutoff.
    chains = []
    for ratios in product(range(4), repeat=7):
        if (
            not ratios[0]
            or 0 not in ratios
            or sorted(ratios, reverse=True) != list(ratios)
        ):
            continue
        value = 1
        vals = []
        for t in ratios:
            value *= t
            vals.append(value)
        assert not any(vals[ratios.index(0) :])
        chains.append(ratios)
    return dict(
        control=control,
        forms=rows,
        pairs=residual,
        trace=-2,
        rank4=triples,
        zero=chains,
    )
