"""Minimum nonlinear gate counts for public binary class selectors."""

from itertools import combinations

from .receipts import frequencies, schedules
from .selector import supports


def circuit(S):
    A, B = S
    target = ((1 << len(B)) - 1) << len(A)
    full = (1 << len(A + B)) - 1
    V = {
        i: sum(((x & i).bit_count() % 2) << j for j, x in enumerate(A + B))
        for i in range(512)
    }
    linear = {v ^ c: (i, int(c != 0)) for i, v in V.items() for c in (0, full)}
    assert target not in linear
    # Residues in the quotient by all affine answers.
    R = {}
    for v in linear:
        k = v
        while k:
            j = k.bit_length() - 1
            if j not in R:
                R[j] = k
                break
            k ^= R[j]
    R = sorted(R.values(), reverse=True)

    def rem(x):
        for v in R:
            x = min(x, x ^ v)
        return x

    Z = {}
    key = rem(target)
    assert key
    for i, j in combinations(range(1, 512), 2):
        v = V[i] & V[j]
        r = rem(v)
        if not r:
            continue
        z = ((i | j).bit_count(), i.bit_count() + j.bit_count(), i, j)
        if r not in Z or z < Z[r]:
            Z[r] = z
    if key in Z:
        cases = [[Z[key]]]
    else:
        cases = [[v, Z[key ^ r]] for r, v in Z.items() if key ^ r in Z]
    if not cases:
        return [len(Z), None]

    def plan(l):
        x = target
        mask = 0
        for _, _, i, j in l:
            x ^= V[i] & V[j]
            mask |= i | j
        a, b = linear[x]
        return [(a | mask).bit_count(), [(i, j) for _, _, i, j in l], a, b]

    best = min(map(plan, cases))
    count = 0
    for _, terms, a, b in [best]:
        for y, U in enumerate(S):
            for x in U:
                assert (
                    b
                    + (x & a).bit_count()
                    + sum((x & i).bit_count() * (x & j).bit_count() for i, j in terms)
                ) % 2 == y
                count += 1
    return [len(Z), best, count]


def run(times, inputs):
    log = []
    for seq in schedules():
        rows = frequencies(seq)
        for i, j in combinations(range(6), 2):
            S = supports(rows, i, j)
            if S:
                log.append([seq, i, j, *circuit(S)])
    return log
