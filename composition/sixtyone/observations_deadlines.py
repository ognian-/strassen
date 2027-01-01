"""Pay a noisy singleton decision by retaining only the most recent use of each act."""

from itertools import product
from random import Random

from ..fiftysix import markerdates as old
from ..sixty.observations_deadlines import match, verify
from .observations import emit


def solve(D, h):
    n = len(D)
    if any(all(v[a] >= 0 for v in D) for a in range(2)):
        return [[], [], []]
    o = [max(x[:2]) for x in D]
    l = list(map(max, D))
    if min(o) < 1:
        return
    stats = [0, 0]
    for T in range(1, min(2 * n, h + 1)):
        for a in range(3):
            dead = {i for i in range(n) if D[i][a] < T}
            if len(dead) == n or 2 * len(dead) > T or a == 2 and n + len(dead) > T:
                continue
            for z in range(n):
                pin = z in dead
                if (pin and l[z] < T) or (not pin and (a != 2 or o[z] < T)):
                    continue
                for E, j in (
                    product(range(T, min(h + 1, T + n)), range(3)) if pin else [(T, -1)]
                ):
                    v = _calendar(D, o, l, T, a, z, E, j, dead, pin, stats)
                    if v is not None:
                        assert verify(D, h, v[0]), (v, D, h)
                        return [*v, stats]


def _calendar(D, o, l, T, a, z, E, j, dead, pin, stats):
    K = E - T
    opts = sorted(set(range(len(D))) - dead)
    live = [i for i in opts if a != 2]
    base = [i for i in range(len(D)) if i in dead or a == 2 and i != z]
    secs = sorted(dead - {z})
    final = pin and D[z][j] < E
    slots = K + T - 1
    if len(secs) + len(base) + int(final) > slots:
        return
    due = lambda i: max(0, min(K, l[i] - T))
    possible = [
        [
            b
            for b in range(3)
            if any(
                v[b] == s and (l[i] == s or b < 2 and o[i] == s)
                for i, v in enumerate(D)
            )
        ]
        + [-1]
        for s in range(1, T)
    ]

    def blocked(i, r):
        return any(x > d for x, d in zip(r, D[i], strict=True))

    def hall(s, r, b):
        # s is one past the tested negative prefix
        if not pin and blocked(z, r):
            return False
        c = sum(
            s == T or o[i] < s or (o[i] == s and b not in (0, 1)) or blocked(i, r)
            for i in base
        )
        c += sum(
            s == T or l[i] < s or (l[i] == s and (b < 0 or D[i][b] < s)) for i in secs
        )
        bins = [0] * (K + 1)
        if final:
            bins[due(z)] += 1
        for i in live:
            if blocked(i, r):
                c += 1
            elif s == T and D[i][j] < E:
                bins[due(i)] += 1
        for u, w in enumerate(bins):
            c += w
            if c >= s + u:
                return False
        return True

    pool = {(-1, -1, -1): ()}
    for s, bs in enumerate(possible + [[-1]], 1):
        fresh = {}
        for prior, word in pool.items():
            for b in bs:
                r = prior if b == -1 else prior[:b] + (s,) + prior[b + 1 :]
                if r in fresh:
                    continue
                stats[0] += 1
                if hall(s, r, b):
                    fresh[r] = word + (b,)
        if not fresh:
            return
        pool = fresh
        stats[1] = max(stats[1], len(pool))
    r, word = next(iter(pool.items()))
    acts = {s: b for s, b in enumerate(word, 1) if b >= 0}
    jobs = {}
    if final:
        jobs[z, 3] = list(range(T + 1, T + 1 + due(z)))
    for i in base + live:
        bound = min([T] + [s for s, b in acts.items() if D[i][b] < s])
        slots = [
            s
            for s in range(1, bound)
            if o[i] > s or o[i] == s and acts.get(s, -1) in (0, 1)
        ]
        if i in live and bound == T:
            if D[i][j] >= E:
                continue
            slots.extend(range(T + 1, T + 1 + due(i)))
        jobs[i, 1] = slots
    for i in secs:
        jobs[i, 2] = [
            s
            for s in range(1, T)
            if l[i] > s or (l[i] == s and s in acts and D[i][acts[s]] >= s)
        ]
    assignment = match(jobs)
    assert assignment is not None
    ids = sorted((s, i) for (i, _), s in assignment.items() if s < T)
    return [[i for s, i in ids] + [z], sorted(acts.items())]


def tight(m):
    D = tuple((2 * i, -1, 2 * i) for i in range(1, m + 1)) + ((-1, 2 * m, 2 * m),) * (
        2 * m + 1
    )
    o = [max(x[:2]) for x in D]
    l = list(map(max, D))
    stats = [0, 0]
    v = _calendar(D, o, l, 2 * m, 1, m - 1, 2 * m, 2, set(range(m)), True, stats)
    assert v and verify(D, 2 * m, v[0]) and all((2 * i, 2) in v[1] for i in range(1, m))
    return {"m": m, "word": v[0], "marks": v[1], "stats": stats}


def run():
    rng = Random(6103)
    sample = []
    for n in range(2, 8):
        counts = [0, 0]
        for _ in range(120):
            h = rng.randint(1, 2 * n)
            D = tuple(
                tuple(rng.choice([-1, *range(1, h + 1)]) for _ in range(3))
                for _ in range(n)
            )
            v = solve(D, h)
            verdict = old.success(D, h)
            assert verdict == (v is not None), (D, h)
            counts[int(verdict)] += 1
        sample.append([n, *counts])
    swaps = []
    for k in range(1, 5):
        cases = [
            ((4, -1, 4), (k, -1, 4), (-1, 4, -1), (-1, 4, 4)),
            ((4, -1, -1), (k, -1, 4), (-1, 4, 4), (-1, 4, 4)),
        ]
        result = [solve(D, 4) for D in cases]
        assert list(map(bool, result)) == [k == 4, k >= 2]
        swaps.append(result)
    urgent = []
    for m in (3, 6, 12, 24):
        D = old.deadlines(old.family(m), 100 * m, 1, 2 * m + 1)
        v = solve(D, 2 * m + 1)
        assert v and not solve(D, 2 * m)
        urgent.append([m, v])
    anti = []
    for m in (2, 4, 12, 40):
        D = tuple(
            q
            for i in range(m)
            for q in ((2 * m + 1, i or -1, m - i), (i or -1, 2 * m + 1, m - i))
        )
        v = solve(D, 2 * m + 1)
        assert v and not solve(D, 2 * m)
        anti.append([m, v])
    return {
        "counts": sample,
        "swaps": swaps,
        "urgent": urgent,
        "anti": anti,
        "tight": [tight(i) for i in (4, 8, 32, 64)],
    }


if __name__ == "__main__":
    emit(run)
