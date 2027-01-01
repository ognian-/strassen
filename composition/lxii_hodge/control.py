"""Finite controls for the quartic pilot."""

from itertools import combinations, product
from math import comb


def rank_proof(layout):
    # zeta=2 mod 17 has order 8; reduction of a full-rank minor suffices.
    piv = {}
    for i, k, count in layout:
        for t in (2, 8, 15)[:count]:
            assert pow(t, 4, 17) == 16
            for w in product((-1, 0, 1), repeat=6):
                if sum(w):
                    continue
                row = {}
                for r in range(3):
                    x = list(w)
                    x.insert(i, 1 - r)
                    x.insert(k, r - 1)
                    row[tuple(x)] = pow(t, r, 17)
                while row:
                    j = min(row)
                    a = row[j]
                    if j not in piv:
                        piv[j] = {k: v * pow(a, -1, 17) % 17 for k, v in row.items()}
                        break
                    for y, v in piv[j].items():
                        new = (row.get(y, 0) - a * v) % 17
                        if new:
                            row[y] = new
                        else:
                            row.pop(y, None)
    return len(piv)


def main():
    star = [(0, j, 3 if j == 1 else 2) for j in range(1, 8)]
    cross = [(0, j, n) for j, n in enumerate([3, 2, 2, 2, 1, 1, 1], 1)] + [(1, 2, 1)]
    for tests in [star, cross]:
        d = rank_proof(tests)
        print(sum(n for i, k, n in tests), "linear sections give rank", d, "modulo 17")
        assert d == 1107
    a = [1]
    central = [1]
    bounds = []
    for n in range(1, 9):
        old = [0, 0] + a + [0, 0]
        a = [sum(old[j : j + 3]) for j in range(2 * n + 1)]
        central.append(a[n])
        bounds.append(a[n] - a[n + 1])
    dims = [n * central[7 - j] for j, n in enumerate(bounds)]
    assert dims == [0, 141, 51, 57, 42, 45, 36, 91]
    print("Hyperplane dimension bounds", dims)
    signs = list(product([-1, 1], repeat=7))
    assert len(signs) == 128 and sum(sum(s) == 5 for s in signs) == 7

    def coeff(pairs, J):
        out = 1
        for a, b in pairs:
            out *= int(a in J) - int(b in J)
        return out

    for j in range(3):
        pairings = [
            [
                (),
            ],
            [((0, 1),)],
            [((0, 1), (2, 3)), ((0, 3), (1, 2))],
        ][j]
        subsets = list(combinations(range(2 * j), j))
        gram = [
            [
                -(64 >> j) * sum(coeff(p, J) * coeff(q, J) for J in subsets)
                for q in pairings
            ]
            for p in pairings
        ]
        assert gram == ([[-64, 32], [32, -64]] if j == 2 else [[-64]])
        print("Branch", j, "has", comb(6, 2 * j), "blocks", gram)


if __name__ == "__main__":
    main()
