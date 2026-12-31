"""Six actual lists obstruct every pair of connected ten-row patches."""

import argparse
import json
from collections import Counter
from itertools import combinations, product
from pathlib import Path

from ..fortyseven.common import past


def choices():
    for A in combinations(range(9, 16), 4):
        a = sum(1 << j for j in A)
        b = a ^ sum(1 << j for j in range(9, 16))
        for x in range(16, 25):
            yield a | (a << 16), b | (b << 16) | (1 << x)


def passes(pair, V, D):
    for y in pair:
        c = y
        for j in V:
            r = D[j] & y
            if r.bit_count() > 5:
                return False
            if r.bit_count() == 5:
                c &= r
                if c.bit_count() < 4:
                    return False
    return True


def local():
    # Coordinates on the first six-set. The other check has four more entries.
    Q = (1, -1, 0, 0, 0, 0)
    patterns = []
    for T in combinations(range(6), 3):
        if 0 not in T:
            continue
        r = [int(i in T) for i in range(6)]
        for a, b in product(range(3), repeat=2):
            s = [(q + a + b * z) % 3 for q, z in zip(Q, r, strict=True)]
            if sum(map(bool, s)) <= 2 and (a or b):
                assert T[:2] == (0, 1) and a == 0 and b
                assert s[T[-1]] and sum(s) % 3 == 0
                patterns.append([T, a, b, s])
    triples = [{0, *x} for x in combinations(range(1, 6), 2)]
    checked = 0
    for A, B in combinations(triples, 2):
        for c in (1, 2):
            assert {(int(i in A) + c * int(i in B)) % 3 for i in range(6)} == {0, 1, 2}
            checked += 1
    return patterns, checked


def run():
    D = past(60, "calibrationsoverlap")["supersets"]
    for k in range(9, 17):
        required = 65535 << k
        assert any(required & W == required for W in D)
    for k in range(9, 16):
        required = 65537 << k
        assert any(required & W == required for W in D)
    G = list(choices())
    active = [
        j
        for j, d in enumerate(D)
        if any((z & d).bit_count() >= 5 for p in G for z in p)
    ]
    assert len(active) == 14

    def survivors(V):
        return [p for p in G if passes(p, V, D)]

    assert all(any(passes(p, V, D) for p in G) for V in combinations(active, 5))
    V = [12, 15, 16, 19, 27, 28]
    assert not survivors(V)
    deleted = []
    for j in V:
        K = survivors(set(V) - {j})
        deleted.append([j, len(K), K[0]])
    hist = Counter()
    for pair in G:
        hist[max((u & d).bit_count() for u in pair for d in D)] += 1
    return {
        "core": V,
        "one_less": deleted,
        "width": dict(hist),
        "candidates": len(G),
        "active": active,
        "signs": local(),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
