"""One early alert about channel reliability, then the original damaged transmission."""

import argparse
import json
from itertools import product
from math import comb
from pathlib import Path

from .fourteen_bounds import touching
from .fourteen_faces import Generator, syndrome


def affine(n):
    v = 1 << n
    seats = 1 << ((3**n).bit_length() - 1 - n)
    deficit = 3**n - v * seats
    k = max(m for m in range(n + 2) if 3 ** (n - max(0, m - 1)) >= deficit)
    return [
        n,
        deficit,
        k,
        n + 1 - k,
        3 ** (n - max(0, k - 1)),
        3 ** (n - k) if k <= n else None,
    ]


def disjoint():
    # Project onto the four coordinates left after one parity deletion in a
    # five-position slice. Translating one centre to zero forces weight >=3.
    high = [x for x in range(16) if x.bit_count() >= 3]
    assert max((x ^ y).bit_count() for x in high for y in high) <= 2
    # Homogeneous release rule on the four varying physical positions.
    cells = [
        {
            (u, a, b, c)
            for u, a, b, c in product(range(2), repeat=4)
            if a == i and (c if a == 0 else b) == j
        }
        for i, j in product(range(2), repeat=2)
    ]
    cube = set.union(*cells)
    assert len(cube) == 16
    rest = dict.fromkeys(cube, 0)
    named = [0] * 4
    released = 0
    for word in product(range(3), repeat=4):
        S = {
            x
            for x in cube
            if all(w == 2 or w == y for w, y in zip(word, x, strict=True))
        }
        active = [i for i, A in enumerate(cells) if A <= S]
        if active:
            released += 1
            for i in active:
                named[i] += 16 // len(active)
        else:
            for x in S:
                rest[x] += 16 // len(S)
    assert len(set(named)) == len(set(rest.values())) == 1
    assert sum(named) == 16 * released and sum(rest.values()) == 16 * (81 - released)
    assert 588665 <= released * 3**10 <= 4096 * 256
    return {
        "subcube": released,
        "named16": named[0],
        "even16": rest[0, 0, 0, 0],
        "opposite": released * 3**10,
    }


def stars():
    # Low eight positions are indexed 0..7, leaving seven reliable positions.
    prim = []
    second = []
    for y in range(256):
        if not y.bit_count() & 1:
            continue
        r = syndrome(y >> 1)
        if r == 0:
            prim.append(y)
        elif (
            r == 1
            and syndrome(sum(1 << (j - 1) for j in range(1, 4) if y >> (2 * j) & 1))
            == 0
        ):
            second.append(y)
    assert len(prim) == 16 and len(second) == 4
    partners = [[y ^ (3 << (2 * i)) for i in range(4)] for y in second]
    assert sorted(x for g in partners for x in g) == prim
    return second, partners


def corner_set(m, t):
    f = 16383 ^ m
    j = f
    while True:
        yield t + j
        if not j:
            return
        j = (j - 1) & f


def hull(T, B):
    a = 16383
    b = 0
    for x in B:
        a &= T[x]
        b |= T[x]
    return 16383 ^ (a ^ b), a


def install():
    secondary, partners = stars()
    engine = Generator(1)
    blocks = engine.tree(9)
    table = {}
    records = []
    for prefix in range(128):
        translate = (prefix << 8) ^ (prefix.bit_count() & 1)
        for q, G in zip(secondary, partners, strict=True):
            m, t = next(blocks)
            high = sum(engine.draw(m ^ 16383, 3))
            pay = (high ^ 16383, t)
            records.append((translate ^ q, pay))
            Q = set(corner_set(*pay))
            for i, (y, face) in enumerate(
                zip(G, engine.tree(11, m, t, high), strict=True)
            ):
                P = set(corner_set(*face))
                shared = sorted(P & Q)
                assert len(shared) == 2
                rest = sorted(P - Q)
                for j in range(8):
                    table[translate ^ y ^ (1 << j)] = (
                        shared if j // 2 == i else rest
                    ).pop()
                records.append((translate ^ y, face))
    assert next(blocks, None) is None
    assert len(table) == len(set(table.values())) == 1 << 14
    assert all(not x.bit_count() % 2 for x in table)
    for y, face in records:
        assert hull(table, [y ^ (1 << j) for j in range(8)]) == face
    return secondary, records


def greedy(records):
    # A Boolean seen flag suffices. Requests are indexed by two disjoint masks,
    # packed into ternary digits, with 0 for Z, 1 for Q and 2 for H.
    weights = [0]
    for i in range(14):
        weights.extend([a + 3**i for a in weights])
    taken = bytearray(3**14)
    used = [0] * 15
    loads = []
    for _, (m, t) in records:
        count = 0
        u = m
        while True:
            k = u.bit_count()
            if k <= 8:
                r = weights[u] + weights[u & t]
                if not taken[r]:
                    taken[r] = 1
                    used[14 - k] += 1
                    count += 1
            if count == 256 or not u:
                break
            u = (u - 1) & m
        loads.append(count)
    assert sum(loads) == sum(used) == sum(taken) >= 588665
    return {
        "assigned": sum(loads),
        "minimum": min(loads),
        "full": loads.count(256),
        "used": used,
    }


def run():
    y, R = install()
    residual = [
        touching(14, i, 5 if i <= 12 else 14)
        - 256 * (1 << i)
        - (0 if i <= 12 else 588665)
        for i in range(15)
    ]
    # At transition also check the full tally at the shared endpoint.
    assert min(residual) >= 0
    assert touching(14, 12, 14) - (1 << 20) >= 588665
    assert sum(comb(14, i) * 2 ** (14 - i) for i in range(6, 15)) >= 588665
    return {
        "affine": [affine(i) for i in range(1, 23)],
        "disjoint": disjoint(),
        "centres": y,
        "seating": greedy(R),
        "margins": residual,
    }


if __name__ == "__main__":
    cmd = argparse.ArgumentParser()
    cmd.add_argument("--out", type=Path, required=True)
    file = cmd.parse_args().out
    file.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
