"""Allow the second nonlinear gate to reuse the first on the public receipt."""

import json
from collections import Counter
from itertools import combinations

from .receipts import frequencies
from .selector import supports


def space(rows):
    basis = {}
    deps = []

    def rem(v, r=0):
        for j in sorted(basis, reverse=True):
            if v >> j & 1:
                a, h = basis[j]
                v ^= a
                r ^= h
        return v, r

    for v, h in rows:
        a, b = rem(v, h)
        if a:
            basis[a.bit_length() - 1] = a, b
        else:
            deps.append(b)
    return rem, deps


def split(expr):
    # Polar elimination, with diagonal products restored as linear terms.
    gates = []

    def mask(m):
        return sum(
            1 << j for j in range(9) if j != m and expr >> (1 + (1 << j) + (1 << m)) & 1
        )

    while True:
        i = next((k for k in range(9) if mask(k)), None)
        if i is None:
            break
        b = mask(i)
        j = (b & -b).bit_length() - 1
        a = mask(j)
        gates.append([a, b])
        for x in range(9):
            for y in range(9):
                if a >> x & b >> y & 1:
                    expr ^= 1 << (1 + ((1 << x) | (1 << y)))
    return [
        len(gates),
        gates,
        sum(1 << j for j in range(9) if expr >> (1 + (1 << j)) & 1),
        (expr >> 1) & 1,
    ]


def recover(Z, V, F, T):
    # If two consecutive gates work, the last gate may be written
    # (A + L) M. On M=0 the requested function agrees with an affine E.
    A = {v ^ c: (i, b) for i, v in enumerate(V) for b, c in enumerate((0, F))}
    possible = 0
    for M, H in A.items():
        if not M or M == F:
            continue
        D = {v & M: (i, b) for v, (i, b) in A.items()}
        E = [x for x in A if (T ^ x) & (F ^ M) == 0]
        if not E:
            continue
        possible += 1
        # The first product may use linear parts only. Its affine terms
        # are absorbed into the other input L.
        for x in E:
            for v, (i, j) in Z.items():
                y = T ^ x ^ (v & M)
                if y in D:
                    a, b = D[y]
                    assert x ^ (M & (v ^ V[a] ^ (F * b))) == T
                    return [possible, [A[x], H, [i, j], [a, b]]]
    return [possible, None]


def check(S):
    U, V = S
    seq = U + V
    F = (1 << len(seq)) - 1
    T = F ^ ((1 << len(U)) - 1)
    bits = [
        sum(((x & i).bit_count() % 2) << j for j, x in enumerate(seq))
        for i in range(512)
    ]
    E = [(F, 2)] + [(bits[1 << i], 1 << (1 + (1 << i))) for i in range(9)]
    E.extend(
        (bits[1 << i] & bits[1 << j], 1 << (1 + (1 << i) + (1 << j)))
        for i, j in combinations(range(9), 2)
    )
    rem, deps = space(E)
    a, p = rem(T)
    assert a == 0 and len(deps) <= 10
    ranks = Counter()
    witness = None
    for v in range(1 << len(deps)):
        q = p
        for j, h in enumerate(deps):
            if v >> j & 1:
                q ^= h
        w = split(q)
        n, L, k, b = w
        out = bits[k] ^ (b * F)
        for i, j in L:
            out ^= bits[i] & bits[j]
        assert out == T
        ranks[n] += 1
        if witness is None or w < witness:
            witness = w
    Z = {bits[i] & bits[j]: (i, j) for i, j in combinations(range(1, 512), 2)}
    w = recover(Z, bits, F, T)
    return [sorted(ranks.items()), witness, w]


def run(times, inputs):
    log = []
    for seq, i, j, size, solution, *_ in json.loads(
        (inputs / "products.json").read_text()
    ):
        if solution is None:
            S = supports(frequencies(seq), i, j)
            log.append([seq, i, j, *check(S)])
    return log
