"""Repair spent-only edits on the first solved exposed address."""

from collections import Counter

from ..fiftyfive.stopaddress import games
from ..fiftysix._datescope import books, instance, replay
from ..fortyseven.common import past
from ._write import emit


def run():
    _, A, V, T = next(games())
    rows, n = instance(V, A)
    X = past(62, "choicesactual")["tree"]
    switches = []

    def spent(R, t):
        if not R:
            return [-1, 0, 0]
        for j in range(n):
            if all(p >> j & 1 for p, x in R):
                return [-1, j, 0]
        if not t:
            return None
        for j in range(28):
            left = [q for q in R if not (q[1] >> j & 1)]
            if 0 < len(left) < len(R):
                right = [q for q in R if (q[1] >> j & 1)]
                a = spent(left, t - 1)
                if a:
                    b = spent(right, t - 1)
                    if b:
                        return [j, a, b]
        return None

    def repair(i, j, t, d, R, S):
        a, b, c = X[i]
        if a < 0:
            return X[i]
        y, e, f = T[j]
        if t <= 2 or y < 0:
            y = a
            e = f = j
        if a != y and not d:
            assert not S and t == 3
            switches.append([i, j, t, a, y, len(R)])
            return [
                y,
                *(
                    spent([q for q in R if (q[1] >> y & 1) == v], t + 2)
                    for v in range(2)
                ),
            ]
        return [
            a,
            *(
                repair(
                    k,
                    l,
                    t - 1,
                    d - (a != y),
                    {q for q in R if (q[1] >> a & 1) == v} | S,
                    {q for q in S if (q[1] >> a & 1) == v},
                )
                for v, k, l in [(0, b, e), (1, c, f)]
            ),
        ]

    nested = repair(0, 0, 9, 5, set(rows), set(rows))
    table = []

    def pack(z):
        i = len(table)
        table.append([])
        a, b, c = z
        table[i] = z if a < 0 else [a, pack(b), pack(c)]
        return i

    pack(nested)

    def edits(i, j, t):
        x, a, b = table[i]
        y, c, d = T[j]
        if x < 0 or y < 0 or t <= 2:
            return 0
        return int(x != y) + max(edits(a, c, t - 1), edits(b, d, t - 1))

    assert edits(0, 0, 9) == 5
    book = books([7] * n, [4] * n, 2)
    result = replay(V, A, table, book, 2)
    assert result[0] == 16
    counts = Counter()
    for _, x in rows:
        k = j = d = 0
        for t in range(7):
            a, u, v = table[k]
            b, y, z = T[j]
            if min(a, b) < 0:
                break
            d += a != b
            k, j = (v, z) if x >> a & 1 else (u, y)
        counts[d] += 1
    print(switches, len(table), counts, result)
    return {
        "fix": switches,
        "size": len(table),
        "truth": sorted(counts.items()),
        "book": book,
        "result": result,
        "tree": table,
    }


if __name__ == "__main__":
    emit(run)
