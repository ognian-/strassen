"""Which missing original calendars admit a central handover or a full gap?"""

from functools import cache
from itertools import combinations

from ._swap import requirement


def union(iterable):
    m = 0
    for v in iterable:
        m |= v
    return m


def small(b):
    while b:
        yield b & -b
        b &= b - 1


def charts(B, i, j, S, r, handover):
    # At a gap exactly r original addresses are missing. At a handover
    # r other addresses and a different one of i,j are missing on each side.
    P, H = B.P, B.H
    D, _, _, _ = requirement(B, i, j)
    shared = (H[P[i]] & H[P[j]]) if handover else 0
    D &= ~shared
    U = B.initial & ~shared
    m = r - 2 + int(handover)
    assert m >= 0
    keys = list(B.unused)

    @cache
    def pool(x):
        return [k for k in keys if k & x]

    @cache
    def minimum(b):
        if not b:
            return 0
        return min((minimum(b & ~q) + 1 for q in pool(b & -b)), default=100)

    ans = minimum(D)
    if ans > r:
        return
    either = union(q for q in keys if q & D)
    # With no spare address, every address must help cover D. With
    # one spare it may help only outside D.
    outside = [k for k in range(83) if k not in (i, j)]

    def emit(target, hs, budget, seen):
        if not target:
            yield seen
            return
        if not budget or budget < minimum(target):
            return
        t = min(small(target), key=lambda x: len(pool(x)))
        for v in pool(t):
            yield from emit(target & ~v, hs, budget - 1, seen + (v,))

    tested = set()
    assert r <= ans + 1, (i, j, r, ans, handover)
    for z in [0] if r == ans else [0] + keys:
        avail = either | z
        eligible = [k for k in outside if not S[k] & ~avail]
        for hs in combinations(eligible, m):
            if hs in tested:
                continue
            tested.add(hs)
            lost = U & ~union(H[P[t]] for t in outside if t not in hs)
            if minimum(lost) > r:
                continue
            for values in emit(lost, hs, r, ()):
                yield hs, values


def fillings(B, P, F, values):
    # Assign the temporary addresses to the listed dates. DP over partial
    # injections records one legal ordering per full assignment.
    H = B.H
    fixed = union(H[x] for t, x in enumerate(P[:81]) if t not in F)
    fresh = tuple(B.unused[v][0] for v in values)
    assert len(set(fresh)) == len(values) == len(F)
    n = len(F)
    reach = {tuple(0 for _ in range(n)): ()}
    for h in range(n):
        nxt = {}
        for assignment, path in reach.items():
            for j, t in enumerate(F):
                if assignment[j]:
                    continue
                for a in fresh:
                    if a in assignment:
                        continue
                    new = assignment[:j] + (a,) + assignment[j + 1 :]
                    if new in nxt:
                        continue
                    ok = fixed
                    seq = P[81:]
                    for x, k in zip(new, F, strict=True):
                        if k < 81:
                            ok |= H[x or P[k]]
                        else:
                            seq[k - 81] = x or P[k]
                    if any(
                        (H[seq[q]] & ~(ok if not q else ok | H[seq[0]])).bit_count()
                        > 2 - q
                        for q in (0, 1)
                    ):
                        continue
                    if B.initial & ~(ok | H[seq[0]] | H[seq[1]]):
                        continue
                    nxt[new] = path + ((t, a),)
        reach = nxt
        if not reach:
            break
    return reach


def checks(B, i, j, S, w):
    P = B.P
    Q = P[:]
    Q[i], Q[j] = P[j], P[i]
    n = partial = joint = 0
    for hs, V in charts(B, i, j, S, w // 2, w % 2):
        if len(V) < w // 2:
            continue
        for k in (i, j) if w % 2 else (None,):
            F = [*hs, *(t for t in (i, j) if t != k)]
            left = fillings(B, P, F, V)
            right = fillings(B, Q, F, V)
            n += 1
            if left or right:
                partial += 1
            if common := left.keys() & right.keys():
                joint += 1
                m = min(common)
                out = list(left[m])
                if k is not None:
                    out.append((k, Q[k]))
                out.extend((a, Q[a]) for a, x in right[m][::-1])
                return [w, n, partial, joint], out
    return [w, n, partial, joint], None


def projected(B, i, j, extra, cut):
    # All other dates are immutable. Grant unlimited copies of every new
    # address and forget which helper position holds each old name.
    H, P = B.H, B.P
    fixed = union(H[x] for k, x in enumerate(P) if k not in (i, j) and k not in extra)
    demand = B.initial & ~fixed
    names = (-1, -2) + tuple(-3 - x for x in extra)
    own = [i, j, *extra]
    M = {x: H[P[k]] & demand for x, k in zip(names, own, strict=True)}
    raw = {x & demand for x in B.unused}
    for x in raw:
        if not any(x != y and not x & ~y for y in raw):
            M[x] = x

    def flip(s):
        return (s[1], s[0]) + s[2:]

    def adjacent(s):
        for h, x in enumerate(s):
            if h >= 3 and x == s[h - 1]:
                continue
            rest = s[:h] + s[h + 1 :]
            gap = demand & ~union(M[t] for t in rest)
            for y, q in M.items():
                if gap & ~q or y == x or y < 0 and y in s:
                    continue
                t = s[:h] + (y,) + s[h + 1 :]
                yield t[:2] + tuple(sorted(t[2:]))

    start = names[:2] + tuple(sorted(names[2:]))
    seen = {start}
    layer = seen.copy()
    for r in range((cut + 1) // 2):
        new = set()
        inv = {flip(s) for s in layer}
        for s in layer:
            for z in adjacent(s):
                if z in inv:
                    return 2 * r + 1
                if z not in seen:
                    new.add(z)
        if any(flip(x) in new for x in new):
            return 2 * r + 2
        seen.update(new)
        layer = new
    return cut + 1
