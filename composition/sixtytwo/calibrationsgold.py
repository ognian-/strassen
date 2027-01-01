from itertools import product

from ..sixtyone.calibrations import old
from ._write import emit


def det(m):
    return (m & (m >> 3) ^ (m >> 1) & (m >> 2)) & 1


def nondeg(x, y):
    return det(x ^ y) ^ det(x) ^ det(y)


def chart(x):
    a, b, c, d = ((x >> j) & 15 for j in (0, 4, 8, 12))
    for p, s in product(range(1, 16), range(2)):
        if det(p) or not (nondeg(p, c) and nondeg(p, d)):
            continue
        r = c ^ det(c) * p
        t = d ^ det(d) * p
        if nondeg(r, a ^ s * c) and nondeg(t, b ^ s * d):
            return p, s


def gens():
    for j in (1, 2, 4, 8):
        low = sum(1 << i for i in range(16) if not i & j)
        yield lambda x, l=low, j=j: x ^ ((x & l) << j)
        yield lambda x, l=low, j=j: ((x & l) << j) | ((x >> j) & l)
    for j in (1, 2, 4):
        m = sum(1 << i for i in range(16) if i & j and not i & (2 * j))
        yield lambda x, j=j, m=m: (x & ~(m | m << j)) | ((x & m) << j) | ((x >> j) & m)


def run():
    g = list(gens())
    rem = set(range(65536))
    idx = {}
    orbits = []
    while rem:
        x = min(rem)
        Y = [x]
        rem.remove(x)
        for t in Y:
            for op in g:
                z = op(t)
                if z in rem:
                    rem.remove(z)
                    Y.append(z)
        w = next((v for v in Y if chart(v)), None)
        for t in Y:
            idx[t] = x if w is None else -1
        orbits.append([x, len(Y), w, None if w is None else chart(w)])
    a, b = old(61, "calibrationswords")["binary"][-2:]
    misses = [
        [x, x ^ b, idx[x], idx[x ^ b]]
        for x in range(65536)
        if x < (x ^ b) and min(idx[x], idx[x ^ b]) >= 0
    ]
    assert len(misses) == 20 and all(1632 in r[2:] or r[0] in (0, a) for r in misses)
    failed = []
    for q in range(512):

        def possible(flip, q=q):
            T = [
                [q >> (3 * i + j if not flip else 3 * j + i) & 1 for j in range(3)]
                for i in range(3)
            ]
            l = [sum(X) % 2 for X in zip(*T, strict=True)]
            return sum(l) >= 2 or any(
                sum(a ^ b for a, b in zip(C, l, strict=True)) >= 2 for C in T
            )

        if not (possible(0) or possible(1)):
            failed.append(q)
    assert failed == [0] + [1 << i for i in range(9)]
    return {"orbits": orbits, "missed_pairs": misses, "slopes": failed}


if __name__ == "__main__":
    emit(run)
