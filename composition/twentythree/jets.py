"""Record jumps of marked extension thresholds and replay at higher precision."""

from collections import Counter
from itertools import product
from math import comb
from random import Random

from .. import jets as prior
from ..twentytwo import jets as old


def levels(d):
    """Emit the exact jump from truncation j to j+1."""
    seen, logs = 0, []
    vals = []
    for j in range(d):
        v = prior._valuation(comb(d + j - 1, j))
        vals.append(v)
        q = d + j - v
        jump = max(q - seen, 0)
        if j:
            # At distances >v+1 the score lost from the index alone is at
            # least two. Only the last v+1 factors can prevent a skip.
            local = all(h + vals[j - h] - v >= 2 for h in range(1, min(j, v + 1) + 1))
            assert local == (jump >= 2)
            assert jump <= 1 + prior._valuation(j)
            if jump >= 2:
                logs.append((j, seen, q))
        seen += jump
    return seen, logs


def tower(d):
    e = levels(d)[0]
    maps = prior.marked_map(0, 3**e, d)
    assert maps and prior.marked_map(0, 3 ** (e - 1), d) is None
    a, b = maps
    assert all(x.denominator == 1 for x in a + b)
    g = prior._g(d)
    identity = prior._convolve(b, g)
    for i, v in enumerate(a):
        identity[d + i] += v
    assert identity == [3**e] + [0] * (2 * d - 1)
    profiles = []
    for r in range(1, d + 1):
        exponents = old.smith(d, r, 0)
        assert max(exponents) == old.threshold(d, r)
        capped = old.smith(d, r, 3 ** (e - 1))
        assert capped == [min(e - 1, x) for x in exponents]
        profiles.append([exponents, capped])
    checks = Counter()
    for r, h, k in product(range(1, 2 * d + 1), (1, 3, 9), sorted({1, 2, d, e - 1, e, e + 1})):
        assert prior.check_map(0, 3**e, maps, d, r, h, k)
        assert not prior.check_map(1, 2, ([0], [0]), d, r, h, k, 2, True)
        checks["map"] += 1
        if r < 2 or h == 1 or k == 1:
            continue
        for i, j, poly in product(range(r - 1), range(h // 3), maps):
            low = {
                (i + t) * (h // 3) + j: int(v) % 3 ** (k - 1)
                for t, v in enumerate(poly)
                if i + t < r - 1
            }
            high = {(i + t) * h + 3 * j: int(v) % 3**k for t, v in enumerate(poly) if i + t < r}
            assert {3 * m: v for m, v in low.items()} == {
                m: v % 3 ** (k - 1) for m, v in high.items() if m < (r - 1) * h
            }
            checks["bond"] += 1
    return dict(
        power=d, exponents=profiles, a=list(map(int, a)), b=list(map(int, b)), checks=checks
    )


def run(times, inputs):
    tested, jumps, hist = [], [], Counter()
    for d in range(2, 257):
        end, skipped = levels(d)
        tested.append([d, end, len(skipped)])
        jumps.extend((d, *case) for case in skipped)
        hist.update(q - p - 1 for _, p, q in skipped)
    for s in range(1, 5):
        d, j = 2 * 3**s, 3**s
        assert (d, j, d + j - 1 - s, d + j) in jumps
    rng = Random(23003)
    witt = []
    for s in (7, 8):
        modulus = 3**s
        variants = [old.balanced(x, s) for x in range(modulus)]
        changes = Counter()
        for x in range(modulus):
            for y in rng.sample(range(modulus), 4):
                z = old.ghost_result(variants[x], variants[y], False)
                same = old.ghost_result(variants[z], variants[x], True)
                assert same == (x * x + x * y) % modulus
                for t in (1, 2):
                    shift = t * 3 ** (s - 1)
                    fresh = old.ghost_result(variants[z], variants[(x + shift) % modulus], True)
                    assert (fresh - same) % modulus == (x + y) * shift % modulus
                    changes[(fresh - same) % modulus // 3 ** (s - 1)] += 1
        witt.append([s, sorted(changes.items())])
    return dict(
        powers=tested,
        jumps=jumps,
        missed=sorted(hist.items()),
        towers=[tower(d) for d in (6, 7)],
        witt=witt,
    )
