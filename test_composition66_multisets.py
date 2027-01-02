"""Reconstruct the Boolean chains, replay both independent trees and challenge 310."""

from collections import Counter
from itertools import combinations as choose
from string import ascii_lowercase as alphabet

from composition.fiftyseven.choicesbase import past


def chains():
    # Build recursively from the standard two-chain division of a chain times a bit.
    C = [(0,)]
    for j in range(16):
        L = []
        for c in C:
            L.append((*c, c[-1] | 1 << j))
            if len(c) > 1:
                L.append(tuple(x | 1 << j for x in c[:-1]))
        C = L
    assert len(set().union(*C)) == sum(map(len, C)) == 2**16
    assert all(c[0].bit_count() + c[-1].bit_count() == 16 for c in C)
    return [
        "".join(alphabet[j] for j in range(16) if c[0] >> j & 1)
        for c in C
        if c[0].bit_count() < 2
        or (c[0].bit_count() <= 5 and c[0].bit_length() <= 20 - 2 * c[0].bit_count())
    ]


def replay(F, Q, q):
    tests = iter(Q["records"])
    counts = Counter()

    def visit(E):
        bound = len(E)
        if q == 9:
            bound = min(bound, 296 + sum("l" in w for w in E))
        if bound < 300:
            counts[bound] += 1
            return
        size, T = next(tests)
        assert size == len(E)
        L = T.split()
        assert len("".join(L)) == len(set("".join(L))) == q + len(L)
        if q == 9:
            assert sorted("".join(L)) == list(alphabet[:12]) and set(map(len, L)) == {4}
        for z in L:
            visit(
                [
                    w
                    for w in E
                    if len(w) < len(z)
                    or any(w[-i] < z[-i] for i in range(1, len(z) + 1))
                ]
            )

    visit(F)
    assert next(tests, None) is None
    assert counts == dict(Q["bounds"])
    return max(counts)


def test_angles():
    assert past(66, "multisets")["small"]["bounds"][-1][0] == 296
    A = past(66, "multisets")
    assert replay(chains(), A["eight"], 8) == 287
    assert replay(["".join(L) for L in choose(alphabet[:12], 4)], A["pure"], 9) <= 299
    assert A["reverse"] == [[9, 372, 70, 126], [10, 627, 135, 252]]
    assert len(set(A["surviving"])) == 300
    masks = [1 + sum(2 << (ord(x) - 97) for x in t) for t in A["surviving"]]
    assert all(t.bit_count() == 6 for t in masks)
    for x, y in choose(masks, 2):
        assert x & y and x & ~y and y & ~x and (4095 ^ x) & (4095 ^ y)
