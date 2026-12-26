"""Exact interval relaxations for two independent displacement windows on producer 41."""

from functools import cache
from heapq import heappop, heappush
from itertools import product

from ..fiftythree._expiry import JOBS


def contains(outer, inner):
    return all(
        any(a <= i and j <= b and s <= r for a, b, r in outer) for i, j, s in inner
    )


def keep(P, candidate, data):
    if any(contains(candidate, w) for w in P):
        return
    for g in [w for w in P if contains(w, candidate)]:
        del P[g]
    P[candidate] = data


def assign(l, h, r, limits):
    # Jobs outside [l,h] stay put. Match the rest by earliest deadline.
    events = []
    for j in range(l, h + 1):
        a, b = limits.get(j, (43, 73))
        a, b = max(a, j - r, l), min(b, j + r, h)
        if a > b:
            return None
        events.append((a, b, j))
    events.sort(reverse=True)
    ready = []
    result = []
    for k in range(l, h + 1):
        while events and events[-1][0] <= k:
            _, b, j = events.pop()
            heappush(ready, (b, j))
        if not ready:
            return None
        b, j = heappop(ready)
        if b < k:
            return None
        if k != j:
            result.append((j, k))
    return tuple(sorted(result))


@cache
def local(start, stop, targets, R):
    changed = [(j, a, b) for j, a, b in targets if not a <= j <= b]
    if not changed:
        return (((), ()),)
    low = min(min(j, b) for j, a, b in changed)
    high = max(max(j, a) for j, a, b in changed)
    if low < start or high > stop:
        return ()
    radius = max(max(a - j, j - b) for j, a, b in changed)
    limits = {j: (a, b) for j, a, b in targets}
    found = {}
    for r in range(radius, R + 1):
        if any(contains(((low, high, r),), w) for w in found):
            break
        h = stop
        for l in range(low, start - 1, -1):
            # For fixed radius, extending a window preserves feasibility.
            if h < high:
                break
            if (prior := assign(l, h, r, limits)) is None:
                continue
            while h > high and (next_row := assign(l, h - 1, r, limits)) is not None:
                prior = next_row
                h -= 1
            keep(found, ((l, h, min(r, h - l)),), prior)
            h -= 1
    return tuple(sorted(found.items()))


def positions(moves):
    P = list(range(74))
    for j, t in moves:
        P[j] = t
    assert sorted(P) == list(range(74))
    return P


def windows(targets, R):
    P = {}
    for i in range(len(targets) + 1):
        left = targets[:i]
        right = targets[i:]
        a = left[-1][0] + 1 if left else 43
        b = right[0][0] - 1 if right else 73
        L = local(43, b, left, R)
        if not L:
            continue
        H = local(a, 73, right, R)
        for (u, p), (v, q) in product(L, H):
            if u and v and u[-1][1] >= v[0][0]:
                continue
            keep(P, u + v, p + q)
    return P


def obligations(R):
    for p in range(max(67 - R, 62), min(67 + R, 73) + 1):
        for s in range(max(2, 5 - R + p - 67), 6):
            if 62 + s - R > p:
                continue
            for e in range(9, 16):
                if e > 9 and 58 + e - R > p:
                    continue
                for D in range(5):
                    if D < 4 and 54 + D + R < p - 8:
                        continue
                    for B, L, G in product(range(2), repeat=3):
                        if not G and s == 2:
                            continue
                        if L and (not D or B or s == 2):
                            continue
                        if B and 64 - R > 57 + R:
                            continue
                        for z in (
                            [p]
                            if s == 2 or not (B or L)
                            else range(
                                max(64 - R, 57 if B else 51),
                                min(
                                    p - 1,
                                    64 + R,
                                    57 + R if B else 73,
                                    53 + D + R + 8 if L else 73,
                                )
                                + 1,
                            )
                        ):
                            limits = {}

                            def bound(j, a, b, limits=limits):
                                left, right = limits.get(j, (43, 73))
                                limits[j] = max(a, left), min(b, right)

                            if B and z > 57:
                                bound(49, z - 8, 73)
                            for j in range(2, 6):
                                bound(JOBS[j], p if j == s else 43, p)
                            for j in range(10, e + 1):
                                bound(JOBS[j], 43, p)
                            for j in range(54 + D, 58):
                                bound(j, p - 8, 73)
                            bound(64, 43, z)
                            if s > 2 and G:
                                bound(JOBS[s - 1], p - 8, 73)
                            if L:
                                bound(53 + D, z - 8, 73)
                            for job in range(64, 68):
                                bound(job - 14, 43, limits[job][1] - 1)
                            for job in range(68, 59 + e):
                                bound(job - 10, 43, p - 1)
                            if any(
                                max(43, j - R, a) > min(73, j + R, b)
                                for j, a, b in ((j, *h) for j, h in limits.items())
                            ):
                                continue
                            stale = max(D, e - s + 1 - 9 + (B if s == 2 else G))
                            allow = int(bool(L) or (not B and s > 2 and stale > D))
                            yield (
                                (s, e, stale, B, allow, G),
                                p,
                                tuple(
                                    sorted((j, a, b) for j, (a, b) in limits.items())
                                ),
                            )


def templates(R):
    P = {}
    calls = 0
    for key, p, targets in obligations(R):
        calls += 1
        L = P.setdefault(key, {})
        for w, moves in windows(targets, R).items():
            keep(L, w, (p, moves))
    return {k: v for k, v in sorted(P.items()) if v}, calls
