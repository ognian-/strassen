"""A conserved last date for every connected component of affordable requests."""

from collections import Counter
from itertools import combinations

from ..fiftyfour._borrow import Routes
from ..fiftythree.owners import sources
from ..fortyseven.common import past
from .gateproof import names


def component_dates(masks, initial):
    allm = 0
    for m in initial:
        allm |= m
    regions = []
    for m in masks:
        if m & ~allm:
            continue
        for g in regions[:]:
            if g & m:
                regions.remove(g)
                m |= g
        regions.append(m)
    result = []
    end = {}
    for g in regions:
        places = [i for i, q in enumerate(initial) if g & q]
        result.append([places[-1], places, names(g)])
        for m in masks:
            if not m & ~allm and m & g:
                assert not m & ~g and m not in end
                end[m] = places[-1]
    return sorted(result), end


def endpoints(B):
    P = [B.H[v] for v in B.P]
    groups, end = component_dates(set(B.H.values()), P)
    fresh = {m: len(s) for m, s in B.unused.items() if not m & ~B.initial}
    choices = list(fresh)
    cover = {}

    def possible(need):
        if need not in cover:
            cover[need] = [m for m in choices if not need & ~m]
        return cover[need]

    parts = {m: [1 << x for x in names(m)] for m in set(P) | set(choices)}
    cuts = Counter()
    sample = {}
    for i, j in combinations(range(83), 2):
        X, Y = P[i], P[j]
        seen = 0
        block = []
        for t, v in enumerate(P):
            if t == i:
                before = seen
                block.append(0)
            elif t == j:
                second = seen
                block.append(0)
            else:
                block.append(v & ~seen)
                seen |= v
        need = B.initial & ~seen
        early = end[X]
        late = end[Y]
        fixed = {1 << x: h for h, z in enumerate(block) for x in names(z)}
        singles = 0
        for h in range(i + 1, 83):
            if block[h].bit_count() == 1:
                singles |= block[h]
        later = 0
        for h in range(j + 1, 83):
            if block[h].bit_count() == 1:
                later |= block[h]
        first = choices + [-2]
        for u in first:
            a = Y if u < 0 else u
            if a & singles or not a & ~before:
                continue
            if i >= 81 and (a & ~before).bit_count() > 83 - i:
                continue
            bad = False
            left = {}
            for bit in parts[a]:
                t = fixed.get(bit, -1)
                if t <= i:
                    continue
                q = block[t] & ~a
                if not q:
                    bad = True
                    break
                left[t] = q
            if bad:
                continue
            required = need & ~a
            ends = possible(required)
            if not required & ~X:
                ends = ends + [-1]
            for v in ends:
                b = X if v < 0 else v
                if b & later or not b & ~(second | a):
                    continue
                if j >= 81 and (b & ~(second | a)).bit_count() > 83 - j:
                    continue
                mul = fresh.get(u, 1) * (fresh.get(v, 1) - (u == v))
                if not mul:
                    continue
                bad = False
                for bit in parts[b]:
                    t = fixed.get(bit, -1)
                    if t > j and not left.get(t, block[t]) & ~b:
                        bad = True
                        break
                if bad:
                    continue
                if any(
                    h not in (i, j) and (block[h] & ~a & ~b).bit_count() > 83 - h
                    for h in (81, 82)
                ):
                    continue
                k = int(u < 0) + int(v < 0)
                c = (i == early and i != end[a]) or end[a] < i
                d = (j == late and j != end[b]) or end[b] < j
                pattern = (k, int(c), int(d))
                cuts[pattern] += mul
                sample.setdefault(pattern, [i, j, u, v, mul])
    return groups, cuts, sample


def study(B, g):
    groups, count, sample = endpoints(B)
    rates = past(55, "longdates")[g]["fees"]
    for k in range(3):
        total = sum(v for (r, _, t, _), v in rates if t == 95 and r == k)
        assert sum(v for (r, _, _), v in count.items() if r == k) == total
    blocked = sum(v for (k, c, d), v in count.items() if c or d)
    higher = sum(v for (k, _, t, w), v in rates if t == 95 and w >= 97)
    return {
        "groups": groups,
        "census": sorted(count.items()),
        "examples": sorted(sample.items()),
        "blocked": blocked,
        "bound": blocked - higher,
    }


def run(times, inputs):
    P, L = sources()
    return [study(Routes(P, F), g) for g, F in enumerate(L)]
