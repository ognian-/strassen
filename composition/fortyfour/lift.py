"""Minimize the rank of the killed slice over all binary lifts of a shortened quotient."""

from ..twentyeight import double as d
from .common import get


def reduce_matrix(rows):
    piv = {}
    for x in rows:
        while x:
            k = x.bit_length() - 1
            if k not in piv:
                piv[k] = x
                break
            x ^= piv[k]
    coeff = {k: 0 for k in piv}
    for j, x in enumerate(rows):
        while x:
            k = x.bit_length() - 1
            coeff[k] |= 1 << j
            x ^= piv[k]
    return [[coeff[k], v] for k, v in piv.items()]


def recover(terms, axis, v, move):
    q = []
    for term in terms:
        t = term[:]
        if t[axis] & (v & -v):
            t[axis] ^= v
        if t[axis]:
            q.append(t)
    q = d.completion(q, [])
    if move:
        q = d.completion(next(z for m, z in d.exchange(q) if list(m) == move), [])
    assert len(q) == 14

    def orient(t):
        return t[axis:] + t[:axis]

    def matrix(row):
        return [row[2] if row[1] >> i & 1 else 0 for i in range(9)]

    w = [0] * 9
    for t in terms:
        if t[axis] & (v & -v):
            w = [a ^ b for a, b in zip(w, matrix(orient(t)))]
    delta = [matrix(orient(list(t))) for t in q]
    hist = [0] * 10
    best = (10,)
    for i in range(1 << len(q)):
        if i:
            w = [a ^ b for a, b in zip(w, delta[(i & -i).bit_length() - 1])]
        R = reduce_matrix(w)
        hist[len(R)] += 1
        best = min(best, (len(R), i ^ (i >> 1), R))
    rank, mask, R = best
    lifted = [list(t) for t in q]
    for j, t in enumerate(lifted):
        if mask >> j & 1:
            t[axis] ^= v
    for x, y in R:
        t = [v, x, y]
        lifted.append(t[-axis:] + t[:-axis])
    assert d.tensor(lifted) == d.tensor(terms)
    return [hist, mask, lifted]


def run(times, inputs):
    old = get("eleventh")
    return [
        [i, a, v, move, recover(old["walks"][i][2], a, v, move)]
        for i, g in enumerate(old["quotients"])
        for a, _, _, v, n, h, (z, move) in g
        if z == 14
    ]
