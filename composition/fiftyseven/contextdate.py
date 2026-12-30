"""Announcing vulnerable sites in a fixed rotation gadget."""

from collections import Counter
from itertools import combinations

from ..context.driver.pilot import bits, labels, mask, rank, samples

U = 511
SETS = [mask(z) for k in range(10) for z in combinations(range(9), k)]
LINES = ["abc", "def", "ghi", "aei", "afh", "bdi", "bfg", "cdh", "ceg"]
BAD = {mask(ord(c) - 97 for c in x) for x in LINES}


def spans(h):
    return h.bit_count() >= 6 and (U ^ h) not in BAD


def protected(h):
    return sum(i for i in bits(h) if spans(h ^ i))


def price(s, p=0):
    """Minimum helper count with commitments p. The unused labels form T."""
    c = U ^ (s | p)
    if not s and any(t & c == t and t.bit_count() == 3 and t not in BAD for t in SETS):
        return 6
    for i, j in combinations(bits(c), 2):
        if all((i | j | k) not in BAD for k in bits(s)):
            return 7
    return 8 if c else 9


def costs(s):
    # Every feasible helper set serves all its prefixes. Compute prices
    # directly, independently of the incidence formula for omissions.
    ans = [10] * (U + 1)
    for h in SETS:
        if spans(h) and not s & ~protected(h):
            ans[h] = h.bit_count()
    for i in bits(U):
        for p in range(U + 1):
            if not p & i:
                ans[p] = min(ans[p], ans[p | i])
    assert ans[0] == price(s)
    return ans


def windows(cases):
    profiles = []
    for k in range(10):
        ps = [p for p in SETS if p.bit_count() == k]
        scores = {p: max(a[p] - a[0] for a in cases.values()) for p in ps}
        best = min(scores.values())
        opts = [p for p in ps if scores[p] == best]
        profiles.append([best, len(opts), labels(opts[0])])
    return profiles


def physical():
    # Compute ranks in the original 36 monomials. The 27 entries span a
    # 24-space containing all the requested outputs, by the D,E proof.
    e, raw, _ = samples()
    for h in SETS:
        assert (rank([e[i] for i in range(9) if h >> i & 1]) == 6) == spans(h)
    out = {}
    for turn in (2, 3):
        hist = Counter()
        for h in SETS:
            if h.bit_count() != 7:
                continue
            slots = [
                (j, k, row[k])
                for j, row in enumerate(raw)
                for k in ((0, 1, turn) if h >> j & 1 else (0, 1))
            ]
            for i, (j, k, _) in enumerate(slots):
                r = rank([row for a, (_, _, row) in enumerate(slots) if a != i])
                ok = bool(protected(h) >> j & 1) and not (turn == 2 and k == 1)
                assert (r == 24) == ok
                hist[r] += 1
        out["antipodal" if turn == 2 else "oblique"] = sorted(hist.items())
    return out


def run(times, inputs):
    outcomes = {}
    table = {s: costs(s) for s in SETS}
    for size in range(10):
        cases = {s: a for s, a in table.items() if s.bit_count() == size}
        profiles = windows(cases)
        outcomes[str(size)] = {
            "clairvoyant": sorted(Counter(a[0] for a in cases.values()).items()),
            "last_free": max(k for k, row in enumerate(profiles) if not row[0]),
            "premium_count_example": profiles,
        }

    # Adjacent transposition of two purchases inside the same ordinary
    # basis. The prior nestohedron retains the rejected order, not this one.
    def worst(p, j):
        return max(a[p] - a[0] for s, a in table.items() if s.bit_count() == j)

    pairs = []
    for j in range(1, 7):
        k = outcomes[str(j)]["last_free"]
        for p in SETS:
            if p.bit_count() != k or worst(p, j):
                continue
            for b in SETS:
                if b.bit_count() == 6 and spans(b) and b & p == p:
                    for x in bits(p):
                        for y in bits(b ^ p):
                            q = p ^ x ^ y
                            if worst(q, j):
                                s = next(
                                    s
                                    for s in SETS
                                    if s.bit_count() == j and table[s][q] > table[s][0]
                                )
                                pairs.append(
                                    [
                                        j,
                                        labels(b),
                                        labels(p),
                                        labels(q),
                                        labels(s),
                                        table[s][0],
                                        table[s][q],
                                    ]
                                )
            if pairs and pairs[-1][0] == j:
                break
    return {"by_size": outcomes, "adjacent": pairs[:1], "products": physical()}
