"""Independent finite tests for the Fermat detection pilot. Python 3.9+, no dependencies."""

from collections import Counter, defaultdict
from itertools import combinations_with_replacement, permutations
from math import factorial, gcd, prod

A = (19, 7, 13, 10, 28, 22)
U = [t for t in range(1, 33) if gcd(33, t) == 1]
V = {tuple(t * i % 33 for i in A) for t in U}
EXC = {tuple(sorted(v)) for v in V}


def types():
    for first in combinations_with_replacement(range(1, 33), 5):
        last = 99 - sum(first)
        if first[-1] <= last <= 32:
            w = first + (last,)
            if all(sum(t * i % 33 for i in w) == 99 for t in U):
                yield w


def parts(k, n=6):
    if n == 1:
        yield (k,)
    else:
        for i in range(k + 1):
            for t in parts(k - i, n - 1):
                yield (i,) + t


def chi(b):
    return tuple((j - b[-1]) % 3 for j in b[:-1])


def code(v):
    return sum(x << (7 * i) for i, x in enumerate(v))


def eliminate(rows, allowed):
    # All b+v have coordinates <=50. After adding 31 the 64 place in
    # each seven-bit digit flags overflow past 32.
    unit = code((1,) * 6)
    labels = sorted(map(code, V))
    indices = sorted(map(code, rows))
    required = {
        b: [b + t for t in labels if not ((b + t + 31 * unit) & (64 * unit))]
        for b in indices
    }
    # Each surviving row needs at least two decompositions, counting its own.
    # z-c is in allowed iff all six differences equal those of a valid tuple.
    # Indeed |z_i-c_i-w_i| < 128, so successive reduction mod 128 forces equality.
    history = [len(indices)]
    while indices:
        alive = []
        cache = {}
        for b in indices:
            for z in required[b]:
                if z not in cache:
                    cache[z] = any(c != b and z - c in allowed for c in indices)
                # Independent of the mandatory contribution we started at.
                # Does z have at least two decompositions?
                if not cache[z]:
                    break
            else:
                alive.append(b)
        if len(alive) == len(indices):
            break
        indices = alive
        history.append(len(alive))
    return history


def det5(matrix):
    a = [[x % 5 for x in row] for row in matrix]
    d = 1
    for j in range(len(a)):
        r = next(i for i in range(j, len(a)) if a[i][j])
        if r != j:
            a[r], a[j] = a[j], a[r]
            d = -d
        d = d * a[j][j] % 5
        for i in range(j + 1, len(a)):
            q = a[i][j] * pow(a[j][j], -1, 5) % 5
            a[i] = [(x - q * y) % 5 for x, y in zip(a[i], a[j])]
    return d % 5


def main():
    assert len(V) == 20 and len(EXC) == 4
    assert det5([[2 * ((t * i) % 33) - 33 for i in range(1, 11)] for t in U[:10]]) == 4
    eligible = set(types())
    assert len(eligible) == 990
    assert (
        sum(
            factorial(6) // prod(factorial(m) for m in Counter(w).values())
            for w in eligible
        )
        == 557600
    )
    assert {w for w in eligible if sum((x % 3 == 1) - (x % 3 == 2) for x in w)} == EXC
    print("Eligible multisets", len(eligible), "exceptional", sorted(EXC))
    exc = {code(w) for v in EXC for w in permutations(v)}
    assert len(exc) == 2880
    zero = (0,) * 5
    groups = defaultdict(list)
    for b in parts(18):
        groups[chi(b)].append(b)
    assert len(groups) == 81 and sum(map(len, groups.values())) == 33649
    retained = {s: eliminate(rows, exc) for s, rows in groups.items()}
    print(
        "Degree 18 by (initial, final, number of rounds)",
        sorted(Counter((a[0], a[-1], len(a) - 1) for a in retained.values()).items()),
    )
    print("Degree 18 trivial character", retained[zero])
    assert {s: a[-1] for s, a in retained.items() if a[-1]} == {zero: 604}
    # All possible partner characters with one common residue, including zero.
    allowed = {code(w) for v in eligible if chi(v) == zero for w in permutations(v)}
    h = eliminate([b for b in parts(9) if chi(b) == zero], allowed)
    print("Degree 9, trivial character", h, "allowed partners", len(allowed))
    assert h == [62, 27, 0]
    groups.clear()
    for b in parts(9):
        groups[chi(b)].append(b)
    assert len(groups) == 81
    assert all(eliminate(rows, allowed)[-1] == 0 for rows in groups.values())
    print("All 81 degree-9 sectors empty when tested separately.")


if __name__ == "__main__":
    main()
