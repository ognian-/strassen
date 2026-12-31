"""All scalar marks as monomials, checked against the real cyclotomic basis."""

from ..fiftyeight.weightname import E, U, base, mul, population
from .punctures import read


def units():
    p = population()
    X = sorted({x for row in p for x in row})
    T = [
        (2, 0, 0),
        (1, 0, 0),
        (1, 1, 0),
        (1, -1, 0),
        (0, 2, 0),
        (0, 0, 0),
        (0, 1, 0),
        (0, 0, 1),
        (0, -1, 0),
        (0, 0, -1),
        (-1, 0, 0),
        (-1, -1, 0),
        (-1, 1, 0),
        (0, 0, 2),
        (0, -2, 0),
        (0, 0, -2),
        (0, 0, 0),
        (-2, 0, 0),
        (0, 0, 0),
    ]
    R = [(*r, int(j == 16), int(j == 18)) for j, r in enumerate(T)]
    W = [X[j] for j in (1, 6, 7, 16, 18)]
    assert W[-2:] == [(49, 0, 0, 0), (121, 0, 0, 0)]
    for x, v in zip(X, R, strict=True):
        assert read(W, [max(0, k) for k in v]) == mul(
            x, read(W, [max(0, -k) for k in v])
        )
    assert W[:3] == [base()[21][j] for j in (4, 8, 12)]
    assert [base()[21][j] for j in (2, 4, 6)] == [X[i] for i in (8, 1, 9)]
    assert all(v != E for v in W)
    return dict(zip(X, R, strict=True))


def pack(t=257):
    assert t > 256
    return {x: sum(z * t**i for i, z in enumerate(v)) for x, v in units().items()}


def sample(t=257):
    p = population()
    X = pack(t)
    shifts = [[U.index(a * t % 30) for a in U] for t in U]
    assert any(len({tuple(row[i] for i in g) for g in shifts}) == 8 for row in p)
    rows = [*shifts, *[[X[x] for x in row] for row in p]]
    return str(len(p)) + "\n" + "\n".join(" ".join(map(str, v)) for v in rows) + "\n"
