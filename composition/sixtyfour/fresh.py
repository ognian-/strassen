"""From a role-free 78-support template to actual full-length parity trades."""

from functools import reduce
from operator import xor
from random import Random

import numpy as np

from ..sixtythree.fresh import matching
from ..sixtythree.integral import triples
from ..sixtytwo.jones import WORDS, mask
from ..sixtytwo.retire import read
from ._write import emit


def solve(rows, z=0):
    piv = {}
    null = []
    for j, w in enumerate(rows):
        v = 1 << j
        while w:
            b = w.bit_length()
            if b not in piv:
                piv[b] = w, v
                break
            u, t = piv[b]
            w ^= u
            v ^= t
        if not w:
            null.append(v)
    y = 0
    while z:
        if z.bit_length() not in piv:
            return None
        w, v = piv[z.bit_length()]
        z ^= w
        y ^= v
    return y, null


def span(null):
    a = [0]
    for v in null:
        a.extend([x ^ v for x in a])
    return a


def gates(S):
    cuts = [
        sum(
            1 << j for j, t in enumerate(S) if all(len(set(q) & set(t)) == 1 for q in p)
        )
        for p in matching("01234567")
    ]
    basis = []
    for w in cuts:
        if solve(basis, w) is None:
            basis.append(w)
    weights = [x.bit_count() for x in span(basis)[1:]]
    return len(basis), min(weights), sum(w % 2 for w in weights)


def check_prime(W, p):
    A = np.array(list(map(read, W)), dtype=int)
    a = np.c_[A, np.eye(len(A), dtype=int)] % p
    k = 0
    for i in range(70):
        t = np.flatnonzero(a[k:, i])
        if not len(t):
            continue
        j = k + t[0]
        a[[j, k]] = a[[k, j]]
        v = a[k] * pow(int(a[k, i]), -1, p) % p
        a = (a - a[:, i, None] * v) % p
        a[k] = v
        k += 1
    return [k, triples(a[k:, 70:].T.tolist(), p) if k == 70 else None]


def experiment(seed, bits):
    rng = Random(seed)
    roles = {t[1:]: [t] for t in WORDS[:70]}
    for w in WORDS[70:]:
        roles["".join(sorted(w))].append(w)
    S = list(roles) + [q for q in ["0123", "0145", "2367", "4567"] for _ in range(2)]
    assert gates(S)[0] == 14
    group = {s: rng.sample(v, 2 * S.count(s)) for s, v in roles.items()}
    options = [(group[s].pop(), group[s].pop()) for s in S]
    F = [(mask(a), mask(b)) for a, b in options]
    result = solve([a ^ b for a, b in F], reduce(xor, [a for a, _ in F]))
    if result is None:
        return None
    y, null = result
    best = 79
    valid = full = 0
    winner = None
    for choice in range(1 << bits):
        z = y ^ reduce(xor, [v for i, v in enumerate(null) if choice >> i & 1], 0)
        rows = [f[z >> i & 1] for i, f in enumerate(F)]
        _, ker = solve(rows)
        if len(ker) != 8:
            continue
        full += 1
        shortest = min(q.bit_count() for q in span(ker)[1:])
        if shortest < 14:
            continue
        W = [v[z >> i & 1] for i, v in enumerate(options)]
        dims = sum(t[0] == "o" for t in W)
        if not 4 <= dims <= 54:
            continue
        assert dims % 2 == 1 and not reduce(xor, rows)
        valid += 1
        cols = [sum((q >> j & 1) << i for i, q in enumerate(ker)) for j in range(78)]
        miss = 78 - len(set(cols))
        if miss >= best:
            continue
        best = miss
        winner = {
            "choice": choice,
            "words": W,
            "ones": dims,
            "shortest": shortest,
            "defect": miss,
            "columns": cols,
        }
    if winner is None:
        return None
    return {
        "seed": seed,
        "bits": bits,
        "passed": valid,
        "full": full,
        "free": len(null),
        "tests": gates(S),
        "winner": winner,
    }


def run():
    data = experiment(1, 11)
    assert data and data["tests"] == (14, 16, 0)
    data["winner"]["additional"] = {
        str(p): check_prime(data["winner"]["words"], p) for p in (3, 5, 7)
    }
    return data


if __name__ == "__main__":
    emit(run)
