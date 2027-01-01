"""LXV. All odd residue characteristics for the two finite stocks."""

from heapq import heappop, heappush
from itertools import permutations

from ..sixtyfour.quartic import GAUSSIAN, REAL, sector
from ._write import emit


def trial(stock, t):

    words = sector(t)
    units = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    G = []
    C = [set() for _ in words]
    H = []
    for code in stock:
        i, j, k, p, q = map(int, code)
        for w in words:
            if (w[i], w[j], w[k]) != (-1, 0, 1):
                continue
            row = {}
            for a, b, c in permutations([-1, 0, 1]):
                v = list(w)
                v[i], v[j], v[k] = a, b, c
                col = words[tuple(v)]
                entry = (p * b + q * c + 2 * ((a - b) * (b - c) * (c - a) < 0)) % 4
                row[col] = units[entry]
                C[col].add(len(G))
            heappush(H, (len(row), len(G)))
            G.append(row)
    rank = 0
    high = 0
    while H:
        qty, r = heappop(H)
        if len(G[r]) != qty:
            continue
        p = G[r]
        j = min(
            (k for k, (a, b) in p.items() if not (a * a + b * b) & (a * a + b * b - 1)),
            key=lambda x: len(C[x]),
            default=-1,
        )
        if j < 0:
            continue
        rank += 1
        for k in p:
            C[k].remove(r)
        G[r] = {}
        a, b = p[j]
        for u in list(C[j]):
            row = G[u]
            x, y = row[j]
            if (a, b) != (1, 0):
                row = {k: (a * s - b * t, b * s + a * t) for k, (s, t) in row.items()}
            for k, (m, n) in p.items():
                if k not in row:
                    row[k] = (0, 0)
                    C[k].add(u)
                g, h = row[k]
                z = (g - m * x + n * y, h - m * y - n * x)
                if z == (0, 0):
                    del row[k]
                    C[k].discard(u)
                else:
                    row[k] = z
            if row:
                w = 0
                for m, n in row.values():
                    w |= m | n
                t0 = (w & -w).bit_length() - 1
                if t0:
                    row = {k: (m >> t0, n >> t0) for k, (m, n) in row.items()}
                high = max(high, len(row))
                heappush(H, (len(row), u))
            G[u] = row
    tail = finish([r for r in G if r])
    return [rank, high, tail]


def determinant(matrix):
    previous = 1
    for j, row in enumerate(matrix):
        pivot = row[j]
        assert pivot
        for y in matrix[j + 1 :]:
            a = y[j]
            for k in range(j + 1, len(y)):
                y[k], r = divmod(y[k] * pivot - row[k] * a, previous)
                assert not r
        previous = pivot
    return abs(previous)


def certificate(rows, p):
    basis = {}
    choose = []
    for r in rows:
        for i in [0, 1]:
            vec = {
                2 * k + u: y
                for k, (a, b) in r.items()
                for u, y in enumerate((a, b) if i == 0 else (-b, a))
                if y
            }
            v = {k: x % p for k, x in vec.items() if x % p}
            while v:
                j = min(v)
                a = v.pop(j)
                if j not in basis:
                    inv = pow(a, -1, p)
                    basis[j] = {k: x * inv % p for k, x in v.items()}
                    choose.append(vec)
                    if len(basis) == 24:
                        return determinant(
                            [[r.get(k, 0) for k in basis] for r in choose]
                        )
                    break
                for k, x in basis[j].items():
                    y = (v.get(k, 0) - a * x) % p
                    if y:
                        v[k] = y
                    else:
                        v.pop(k, None)
    return 0


def finish(rows):
    if not rows:
        return []
    from math import gcd

    g = 0
    witnesses = []
    for i, p in enumerate((3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41)):
        b = 37 * i % len(rows)
        witness = certificate(rows[b:] + rows[:b], p)
        witnesses.append(witness)
        g = gcd(g, witness)
        if g and g & (g - 1) == 0:
            break
    return witnesses


def run():
    return {
        "real": [trial(REAL, j) for j in (1, 2, 3)],
        "gaussian": [trial(GAUSSIAN, j) for j in (1, 2, 3)],
    }


if __name__ == "__main__":
    emit(run)
