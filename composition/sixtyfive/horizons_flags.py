"""Reoptimize the four remaining flags at the previous exact openings."""

from fractions import Fraction
from functools import lru_cache

from ..sixtyfour.horizons_flags import population
from ._write import emit

OLD = [
    (25017, 554035),
    (22825, 412755),
    (22105, 375745),
    (17849, 213729),
    (13417, 47281),
    (10289, 0),
]


def hull(policies):
    ans = []
    for usage, saving in sorted(policies.items(), reverse=True):
        while ans:
            x, w, a = ans[-1]
            t = Fraction(w - saving, a - usage)
            if t > x:
                break
            ans.pop()
        ans.append((t if ans else Fraction(0), saving, usage))
    return ans


def run():
    groups, red = population()
    rows = sorted(groups)
    allbits = (1 << len(rows)) - 1
    bad = sum(1 << i for i, v in enumerate(rows) if v in red)
    col = [
        [sum(1 << i for i, v in enumerate(rows) if v[j] == q) for q in range(4)]
        for j in range(5)
    ]
    tests = [
        (j, k, sum(c for x, c in enumerate(V) if k >> x & 1))
        for j, V in enumerate(col)
        for k in range(1, 8)
    ]
    wt = [groups[v] for v in rows]

    @lru_cache(None)
    def mass(h):
        if not h:
            return 0
        return mass(h & (h - 1)) + wt[(h & -h).bit_length() - 1]

    @lru_cache(None)
    def go(h, k):
        r = h & bad
        u = h ^ r
        if not r:
            return [(mass(h), 0, "stop")]
        if not u:
            return [(0, 0, "last")]
        cost = mass(h)
        if k == 1:
            win = [(0, 0, "last")]
            for j, W in enumerate(col):
                m = sum(1 << x for x, c in enumerate(W) if (c & u) and not c & r)
                a = mass(sum(c & u for c in W if not c & r))
                if a > win[-1][0]:
                    win = [(0, 0, "last"), (a, cost, [j + 1, m, "stop", "last"])]
            return win
        stuff = {0: 0}
        tree = {0: "last"}
        seen = set()
        for j, m, v in tests:
            x = h & v
            y = h ^ x
            if not x or not y or min(x, y) in seen:
                continue
            seen.add(min(x, y))
            L = go(x, k - 1)
            R = go(y, k - 1)
            for a, b, c in L:
                for d, e, f in R:
                    p = b + e + cost
                    if a + d > stuff.get(p, 0):
                        stuff[p] = a + d
                        tree[p] = [j + 1, m, c, f]
        return [(a, p, tree[p]) for _, a, p in hull(stuff)]

    old = {b: a for a, b in OLD}
    now = old.copy()
    policies = {}
    stages = []
    for i, j, z in [(2, 4, 37183), (2, 4, 60992), (2, 3, 12703), (2, 4, 4383)]:
        H = sum(
            1 << k for k, v in enumerate(rows) if z >> (4 * v[i - 1] + v[j - 1]) & 1
        )
        L = go(H, 4)
        R = go(H ^ allbits, 4)
        local = {}
        for a, b, c in L:
            for d, e, f in R:
                p = b + e
                local[p] = max(a + d, local.get(p, 0))
                if a + d > now.get(p, 0):
                    now[p] = a + d
                    policies[p] = [i, j, z, c, f]
        stages.append([i, j, z, [[str(x), a, b] for x, a, b in hull(local)]])
        print(stages[-1], go.cache_info().currsize, flush=True)
    env = [[str(x), a, b, policies.get(b)] for x, a, b in hull(now)]
    print([a[:3] for a in env], flush=True)
    return {
        "upper": env,
        "old": OLD,
        "individual": stages,
        "states": go.cache_info().currsize,
    }


if __name__ == "__main__":
    emit(run)
