"""Find a shortest all-eight pair of signed discrepancies by joining return blocks."""

from collections import defaultdict
from functools import cache

from .alllabels import I, U, check, letter, mat, mul
from .separations import axis
from .shearphase import append, observe
from .silence import SIG


@cache
def turns(f):
    out = []
    for t in SIG:
        # digits on (1,0) and (0,1) determine the linear form
        j = 3 * axis(f[2], t)[0] + axis(f[0], t)[0]
        out.append((j, t, mat(f, t)))
    return out


def blocks(n):
    def go(f, w, s):
        if len(w) == 8 * n:
            yield f, w, s
            return
        for j, t, h in turns(f):
            if count[j] < n:
                count[j] += 1
                yield from go(h, (*w, t), (*s, j))
                count[j] -= 1

    count = [0] * 9
    groups = defaultdict(dict)
    widths = defaultdict(int)
    for f, w, s in go(I, (), ()):
        widths[f] += 1
        groups[f].setdefault(s, w)
    return groups, widths


@cache
def state(s):
    r = U
    for j in s:
        r = tuple(append(x, letter(j, i)) for x, i in zip(r, I))
    assert all(f == 0 and a == b == 3 * len(s) // 8 for f, a, b, *_ in r)
    return r


def key(r):
    return tuple(s[4] for s in r)


def split(A, B):
    # The first block need not close. The next frame is forced.
    for f, G in A.items():
        inv = tuple(f.index(i) + 1 for i in I)
        candidates = []
        for q, v in B[inv].items():
            T = tuple(state(q)[i - 1] for i in f)
            candidates.append((T, v))
        for s, w in G.items():
            u = state(s)
            for t, v in candidates:
                yield mul(u, t), (w, v)


def solve(A, B):
    # Closed 24- and 32-letter blocks. Each P(2) sum is additive.
    H = defaultdict(list)
    for r, w in split(A, B):
        H[tuple(-x % 7 for x in key(r))].append((r, w))
    matched = 0
    for tried, (Z, X) in enumerate(split(B, B), 1):
        for D, d in H.get(key(Z), ()):
            matched += 1
            R = mul(D, Z)
            if all(observe(u) == (-1, 1) for u in R):
                return [len(H), tried, matched], d + X, R
    raise AssertionError


def run(times, inputs):
    A, wa = blocks(1)
    B, wb = blocks(2)
    costs, tape, r = solve(A, B)
    w = sum(tape, ())
    assert len(w) == 56
    pos = check(r, w)
    back = tuple(-t for t in reversed(w))
    g = tuple((f, x, y, -z % 7, v, u) for f, x, y, z, u, v in r)
    neg = check(g, back)
    assert all(observe(s) == (-1, -1) for s in g)
    return {
        "blocks": [[sum(X.values()), X[I], len(G[I])] for X, G in [(wa, A), (wb, B)]],
        "join": costs,
        "tape": tape,
        "loop": r,
        "readings": [pos, neg],
    }
