"""One extra column at the menu deadline, two independent chart bits."""

from itertools import combinations, combinations_with_replacement

from .horizons import emit


def representatives(n):
    for w in combinations_with_replacement(range(8), n):
        yield (0, *[sum((v >> j & 1) << i for i, v in enumerate(w)) for j in range(3)])


def bits(v):
    while v:
        t = v & -v
        yield t.bit_length() - 1
        v -= t


def exact(d, s):
    n = (3 * d + 1) // 2 + 1
    assert 0 <= s < d <= 4
    q = 1 << n
    allowed = [
        sum(1 << j for j in range(q) if (i ^ j).bit_count() >= d) for i in range(q)
    ]

    def filter_(V, P):
        for i in P:
            V &= allowed[i]
        return V

    suffixes = list(representatives(s))
    dist = [[(u ^ v).bit_count() for u, v in combinations(row, 2)] for row in suffixes]
    slot = [
        [sum(1 << i for i, r in enumerate(dist) if r[k] + x >= d) for x in range(n + 1)]
        for k in range(6)
    ]

    def completion(P):
        b = (1 << len(suffixes)) - 1
        for k, (i, j) in enumerate(combinations(P, 2)):
            b &= slot[k][(i ^ j).bit_count()]
            if not b:
                return None
        return suffixes[(b & -b).bit_length() - 1]

    count = [0, 0, 0]
    for A in representatives(n):
        X = completion(A)
        if X is None:
            continue
        count[0] += 1
        m = filter_((1 << q) - 1, A)
        if m.bit_count() < 8:
            continue
        for B in combinations(bits(m), 4):
            h = filter_(m, B)
            if h.bit_count() < 4:
                continue
            Y = completion(B)
            if Y is None:
                continue
            count[1] += 1
            for C in combinations(bits(h), 4):
                count[2] += 1
                Z = completion(C)
                if Z is not None:
                    return [d, s, count, [[A, X], [B, Y], [C, Z]]]
    return [d, s, count, None]


def run():
    return [exact(d, s) for d, s in ((2, 1), (3, 1), (3, 2), (4, 2), (4, 3))]


if __name__ == "__main__":
    emit(run)
