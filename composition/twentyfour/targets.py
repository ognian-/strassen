"""Two local octet permutations suffice for the nonlinear target code."""

from functools import cache
from itertools import combinations, permutations
from math import factorial
from time import perf_counter

from ..twentythree.targets import (
    address_order,
    linear,
    permute,
    rank,
    recode,
    relabel,
    transfer,
)
from .common import get


def factor(p):
    a = list(range(8))
    n = 0
    for v in p:
        n = n * len(a) + a.index(v)
        a.remove(v)
    return n


def expand(n):
    a = list(range(8))
    p = []
    while a:
        i, n = divmod(n, factorial(len(a) - 1))
        p.append(a.pop(i))
    return p


def halves(d):
    return [[x for x in range(16) if d >> x & 1 == j] for j in range(2)]


def code(d, p):
    dest = halves(permute(p, d))
    flip = relabel(p, d) >> 15
    a, b = [
        factor([dest[j ^ flip].index(p[x]) for x in g]) for j, g in enumerate(halves(d))
    ]
    return (flip * 40320 + a) * 40320 + b


WORDS = [sum(1 << i for i in v) for v in combinations(range(8), 4)]
INDEX = {x: i for i, x in enumerate(WORDS)}


@cache
def decode(n):
    fa, b = divmod(n, 40320)
    flip, a = divmod(fa, 40320)
    # First octet omits its final point. The complement acts simultaneously.
    tab = [
        [relabel(expand(x), v) for v in WORDS if i or v < 128]
        for i, x in enumerate([a, b])
    ]
    return tab[::-1] if flip else tab


LEFT = {v: i for i, v in enumerate(w for w in WORDS if w < 128)}


def apply(n, m):
    i, j = divmod(m, 70)
    x, y = decode(n)
    a, b = (x[i], y[j]) if len(x) == 35 else (x[j], y[i])
    if a >= 128:
        a ^= 255
        b ^= 255
    return LEFT[a] * 70 + INDEX[b]


def run(times, inputs):
    begin = perf_counter()
    keys = {}
    paths = []
    for f in get("rotations"):
        places = [address_order(g) for g in f["graphs"]]
        for order in permutations((f["p"], f["q"], f["z"])):
            start = tuple(permute(places[0], x) for x in order)
            current = start
            chain = []
            for left, r in zip(places, places[1:] + places[:1]):
                p = tuple(r[left.index(i)] for i in range(16))
                a, b, c = current
                keys.setdefault((a, b, p), len(keys))
                current = tuple(permute(p, x) for x in current)
                n = code(a ^ b, p)
                assert apply(n, rank.encode(a, b, c)) == rank.encode(*current)
                chain.append(n)
            assert current == start
            paths.append(chain)
    times["prepare"] = perf_counter() - begin
    start = perf_counter()
    results = []
    for a, b, p in keys:
        d = code(a ^ b, p)
        u, v = permute(p, a), permute(p, b)
        inv = code(u ^ v, tuple(p.index(i) for i in range(16)))
        cols = transfer(a ^ b, p)
        signs = 0
        xors = 0
        addresses = set()
        for h in range(2450):
            z = rank.decode(a, b, h)
            expected = permute(p, z)
            j = apply(d, h)
            addresses.add(j)
            assert rank.decode(u, v, j) == expected and apply(inv, j) == h
            msg = linear.encode(a, b, z)
            assert linear.decode(u, v, recode(cols, msg)) == expected
            xors += max(0, msg.bit_count() - 1)
            signs += relabel(p, z) >> 15
        assert len(addresses) == 2450
        results.append([a, b, p, d, inv, xors, signs])
    times["checks"] = perf_counter() - start
    start = perf_counter()
    unique = sorted({r[3] for r in results})
    perms = {tuple(apply(d, i) for i in range(2450)) for d in unique}
    assert len(perms) == len(unique)
    for chain in paths:
        a = list(range(2450))
        for d in chain:
            a = [apply(d, i) for i in a]
        assert a == list(range(2450))
    times["walk"] = perf_counter() - start
    return dict(
        records=results,
        paths=paths,
        dictionary=unique,
        bit_sizes=[29400, 169, 32, (len(unique) - 1).bit_length()],
        lookup_bits=105 * 8,
    )
