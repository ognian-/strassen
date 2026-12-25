"""Projection certificates for unrestricted edits of an owner calendar."""

from functools import cache
from itertools import combinations

from ._dates import read


def locations(B):
    P, H = B.P, B.H
    unique = []
    mask = 0
    for i, x in enumerate(P):
        rest = 0
        for j, y in enumerate(P):
            if i != j:
                rest |= H[y]
        unique.append(H[x] & ~rest)
        mask |= H[x]
    assert mask == B.initial
    return unique


def canonical(D, A, B, T):
    # Reorder retained owner bits without distinguishing their names.
    bits = [
        1 << i
        for z in (A & ~B, B & ~A, A & B)
        for i in range(z.bit_length())
        if z >> i & 1
    ]
    assert D == A | B

    def code(t):
        return sum(1 << j for j, b in enumerate(bits) if t & b)

    keys = {code(t) for t in T}
    return (
        code(A),
        code(B),
        tuple(sorted(k for k in keys if all(k == q or k & ~q for q in keys))),
    )


def requirement(B, i, j):
    P, H = B.P, B.H
    fixed = 0
    for t, x in enumerate(P):
        if t not in (i, j):
            fixed |= H[x]
    D = B.initial & ~fixed
    A = H[P[i]] & D
    Q = H[P[j]] & D
    keys = {k & D for k in B.unused}
    return D, A, Q, keys


def neighbours(state, S, g):
    needs = g[-1] | g[-2]
    all_ = len(state)
    for k in range(all_ + 1):
        a, b = state[:k], state[k + 1 :]
        mask = needs
        for t in a + b:
            mask &= ~g[t]
        if k >= 2 and k < all_ and not mask:
            yield a + b
        for t in S:
            if k < all_ and t == state[k] or t < 0 and t in a + b or mask & ~g[t]:
                continue
            u = a + (t,) + b
            yield u[:2] + tuple(sorted(u[2:]))


def flip(s):
    return (s[1], s[0]) + s[2:]


@cache
def lower(a, b, T, indirect=False):
    # Breadth first from both ends, using the date exchange as symmetry.
    g = {-1: a, -2: b} | {i: i for i in T}
    W = (-1, -2)
    prev = {W: None}
    layer = [W]
    for depth in range(10):
        new = []
        for s in layer:
            for t in neighbours(s, tuple(g), g):
                if indirect and not (set(s) & set(t) & {-1, -2}):
                    continue
                if flip(t) in prev:
                    return 2 * depth + 1
                if t not in prev:
                    new.append(t)
        nxt = list(dict.fromkeys(new))
        prev.update(dict.fromkeys(nxt))
        if any(flip(x) in prev for x in nxt):
            return 2 * depth + 2
        layer = nxt
    raise ValueError("no abstract route")


def visits(B, positions):
    # Return a lower bound for each legal swap.
    p = B.P[:]
    for a, b in combinations(positions, 2):
        p[a], p[b] = p[b], p[a]
        ok = read(p, B.H, B.initial)
        p[a], p[b] = p[b], p[a]
        if ok:
            D, A, C, T = requirement(B, a, b)
            k = canonical(D, A, C, T)
            yield a, b, lower(*k), k


def replay(B, path):
    p = B.P[:]
    for i, x in path:
        if p[i] == x:
            return False
        p[i] = x
        if read(p, B.H, B.initial) is None:
            return False
    return True


def expand(B, A):
    # Assign unused physical names to repeated owner classes, including
    # both temporary positions and the two final real addresses.
    occupied = set()
    out = []
    for t, k in A:
        if k < 0:
            x = B.P[-k - 1]
        else:
            x = next((x for x in B.unused[k] if x not in occupied), None)
            if x is None:
                return
            occupied.add(x)
        out.append((t, x))
    if replay(B, out):
        return out


def assignment(B, i, j, step, S):
    D, _, _, _ = requirement(B, i, j)
    E = S[i] | S[j]
    upper = step // 2
    h = upper - (2 if step % 2 == 0 else 1)
    if h < 0:
        return
    book = sorted(
        [m for m in B.unused if m & D],
        key=lambda m: (-(m & D).bit_count(), m.bit_count(), m),
    )
    # Extra slots are fixed for the duration of the exchange.
    choices = {}
    for m in book:
        choices[m] = [k for k in range(83) if k not in (i, j) and not S[k] & ~m]

    def trial(buffer, w):
        return expand(B, buffer + w + [(k, -1 - k) for k, m in reversed(buffer)])

    def helpers(req, buf, used, w):
        if not req:
            if len(buf) == h:
                return trial(buf, w)
            return
        if len(buf) == h:
            return
        t = req & -req
        for z in book:
            if not z & t:
                continue
            for k in choices[z]:
                if k in used:
                    continue
                ans = helpers(req & ~z, buf + [(k, z)], used | {k}, w)
                if ans:
                    return ans

    if step % 2:
        for i0, j0 in [(i, j), (j, i)]:
            for z in book:
                ans = helpers(
                    E & ~z, [], set(), [(i0, z), (j0, -i0 - 1), (i0, -j0 - 1)]
                )
                if ans:
                    return ans
    else:
        for i0, j0 in [(i, j), (j, i)]:
            for z in book:
                for r in book:
                    ans = helpers(
                        (D & ~(r | z)) | (S[i0] & ~(r & z)),
                        [],
                        set(),
                        [(i0, z), (j0, r), (i0, -j0 - 1), (j0, -i0 - 1)],
                    )
                    if ans:
                        return ans


def within(B, i, j, extra=(60, 65)):
    # Unchanged suffixes have at most three owners per request.
    from collections import deque

    H = B.H
    positions = tuple(dict.fromkeys((i, j, *extra)))
    if max(positions) > 80:
        return
    old = tuple(B.P[v] for v in positions)
    target = old[:2][::-1] + old[2:]
    earlier = 0
    for v in range(81):
        if v not in positions:
            earlier |= H[B.P[v]]
    end = H[B.P[-2]], H[B.P[-1]]
    outstanding = B.initial & ~earlier
    masks = {}
    for m in B.unused:
        if m & outstanding:
            masks.setdefault(m & outstanding, []).extend(B.unused[m][:2])
    fresh = tuple(
        x
        for m, q in masks.items()
        if not any(m != n and not m & ~n for n in masks)
        for x in q[:1]
    )
    options = old + fresh

    def allowed(t):
        eligible = earlier
        for x in t:
            eligible |= H[x]
        for k, r in zip((2, 1), end, strict=True):
            if (r & ~eligible).bit_count() > k:
                return False
            eligible |= r
        return not B.initial & ~eligible

    q = deque([old])
    pred = {old: None}
    used = set()
    while q:
        s = q.popleft()
        if s == target:
            path = []
            while s != old:
                t = pred[s]
                path.extend(
                    (v, x) for v, x, y in zip(positions, s, t, strict=True) if x != y
                )
                s = t
            path.reverse()
            assert replay(B, path)
            return path
        for k in range(len(s)):
            fixed = s[:k] + s[k + 1 :]
            if (k, fixed) in used:
                continue
            used.add((k, fixed))
            for z in options:
                if z in s:
                    continue
                t = s[:k] + (z,) + s[k + 1 :]
                if t not in pred and allowed(t):
                    pred[t] = s
                    q.append(t)
