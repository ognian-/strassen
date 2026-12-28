"""Minimum number of gate residues touched at full rank. All words on the line."""

from collections import Counter

from ..fiftyfive import oddmotion as om


def pivot(M):
    m = len(M)
    n = 2 * m
    r = om.minimum(M)[0]
    for c in range(n):
        sites = om.nearest(M, c)
        if sum(min((x - c) % n, (c - x) % n) for x in sites) - m * m // 4 != r:
            continue
        for sign in [1, -1]:
            chosen = sorted((m + sign * (x - c)) % n for x in sites)
            if m % 2 == 0 and (m + 1 not in chosen or 1 in chosen):
                continue
            assert 0 not in chosen and m in chosen
            # Keep each old fixed site. Pack the two sides toward m.
            left = sum(x < m for x in chosen)
            start = m - left
            rest = [i for i in range(n) if i not in chosen]
            target = rest[:start] + chosen + rest[start:]
            curr = list(range(n))
            word = []
            for j, x in enumerate(target):
                k = curr.index(x)
                for i in range(k - 1, j - 1, -1):
                    curr[i], curr[i + 1] = curr[i + 1], curr[i]
                    word.append(i)
            assert curr == target and len(word) == r
            assert all(1 + (m % 2 == 0) <= i % m <= m - 2 for i in word)
            return [r, c, sign, start, om.mask(chosen), word]
    raise AssertionError("no optimal centre")


def extremal(m):
    if m % 2:
        return tuple((i, i + 1) for i in range(0, 2 * m, 2))
    assert m >= 8
    b = 2 * m - 8
    return tuple((i, i + 1) for i in range(0, b, 2)) + (
        (b, b + 7),
        (b + 1, b + 2),
        (b + 3, b + 6),
        (b + 4, b + 5),
    )


def lower(m):
    M = extremal(m)
    signs = {}
    for i in range(2 * m):
        for rev in (False, True):
            t, s = om.orient(M, i, rev)
            assert signs.setdefault(t, s) == s
    # One of two antipodal runs contains a whole adjacent chord.
    length = 2 + (m % 2 == 0)
    for i in range(m):
        runs = [{(i + j + k) % (2 * m) for j in range(length)} for k in (0, m)]
        assert any({a, b} <= R for a, b in M for R in runs)
    return [len(signs), length, m - length]


def board(m):
    orbits = om.sectors(m)
    plans = [pivot(next(iter(o))) for o in orbits]
    rows = {w: [0] * len(plans) for r, c, s, i, w, path in plans}
    for j, o in enumerate(orbits):
        for M, v in o.items():
            for x, p in om.expand(M).items():
                if x in rows:
                    rows[x][j] += v * p
    gates = set()
    for j, (r, c, s, i, w, path) in enumerate(plans):
        assert abs(rows[w][j]) == 1
        assert all(not x or k == j or plans[k][0] < r for k, x in enumerate(rows[w]))
        gates.update(x % m for x in path)
    ans = lower(m) if m != 6 else []
    if ans:
        assert ans[2] == len(gates)
    return {
        "m": m,
        "orbits": len(plans),
        "radii": dict(sorted(Counter(p[0] for p in plans).items())),
        "residues": sorted(gates),
        "lower": ans,
        "pivots": plans,
    }


def run(times, inputs):
    return {
        "finite": [board(m) for m in [3, 5, 6, 7, 8, 9]],
        "obstruction": [[m, *lower(m)] for m in range(10, 31)],
    }
