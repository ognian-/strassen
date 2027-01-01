"""Marked knot schedules with counted calibrated exposures under the same lie cap."""

from itertools import product

from ..sixtyone import movement_nineteen as p
from ._write import emit

BLOCK = (0, 1, 2, 4, 11)


def expenses(word, j):
    # Minimum mismatches for a fixed pair with ten aggregated gain changes.
    table = {(None, 0): 0}
    for d in word:
        col = p.C[d][j]
        nxt = {}
        for (u, r), loss in table.items():
            for a, b, y in [
                (u, r, loss + 1),
                (col, r + int(u is not None and col != u), loss),
            ]:
                if b <= 10:
                    nxt[a, b] = min(y, nxt.get((a, b), 100))
        table = nxt
    return min(table.values())


def run():
    assert len(set(p.Q[4])) == 4
    assert all(len({p.C[d][j] for d in BLOCK}) == 5 for j in range(6))
    rows = []
    for q in range(10):
        total = 22 if not q else 21 if q <= 4 else 20 if q <= 8 else 9
        word = (BLOCK * 5)[: total - q]
        use = [expenses(word, j) for j in range(6)]
        assert all(v + q > 8 for v in use)
        if q < 9:
            assert min(expenses(word[:-1], j) + q for j in range(6)) <= 8
        rows.append([q, total, use])
    rates = [
        [a, b, min((b * n + a * q, q) for q, n, _ in rows)]
        for a, b in product(range(14), range(1, 10))
    ]
    return {"rows": rows, "probe": p.Q[4], "prices": rates}


if __name__ == "__main__":
    emit(run)
