"""Cumulative cuts with a linear-size physical reconstruction and fresh dates."""

from collections import Counter, defaultdict

from ..fiftytwo.allocation import (
    allocate,
    bound,
    delayed_colors,
    horizon,
    visits,
)


def rebuild(levels, depth, targets, plan, ages):
    q = 3**depth
    m = len(levels)
    # First-available index within each pair of release dates.
    cells = defaultdict(list)
    for x, (a, b) in reversed(list(enumerate(ages))):
        cells[x % q, a, b].append(x)
    used = bytearray(len(ages))
    counts = Counter()
    hist = Counter()
    both = Counter()
    for role in (0, 1):
        for i, j, r, t, c in sorted(plan, key=lambda z: z[3]):
            assert c > 0 and (i - j) % 3**r == 0 and (i - j) % 3 ** (r + 1)
            need = c
            groups = sorted(
                (
                    (a, b)
                    for a in range(1, m + 2)
                    for b in range(1, m + 2)
                    if (a, b)[role] <= t
                ),
                key=lambda ab: (-ab[1 - role], ab),
            )
            for a, b in groups:
                v = cells[(i, j)[role], a, b]
                h = min(need, len(v))
                for _ in range(h):
                    x = v.pop()
                    assert (
                        not used[x]
                        and levels[t - 1][x] & (1 << role)
                        and x % q == (i, j)[role]
                    )
                    used[x] = 1
                    if a <= m and b <= m:
                        both[role] += 1
                    counts[role, t, r] += 1
                hist[role, t, (a, b)[role]] += h
                need -= h
                if not need:
                    break
            assert not need
        assert all(
            sum(counts[role, t, r] for t in range(1, k + 1)) == v
            for k, v in enumerate(targets, 1)
            for r in range(depth)
        )
    assert sum(used) == 2 * depth * targets[-1]
    return [
        sum(used),
        sorted(counts.items()),
        sorted(hist.items()),
        sorted(both.items()),
    ]


def population(t, s):
    D = [horizon(t) * k // 10 for k in (4, 6, 8, 10)]
    if s:
        L = list(visits(t, s, D).values())
    else:
        v = delayed_colors(t, 3, 4)
        D = [len(v) * k // 10 for k in (4, 6, 8, 10)]
        L = [v[:j] + bytearray(len(v) - j) for j in D]
    goals = [bound(v) // 4 for v in L]
    margins, plan, replay = allocate(L, 4, goals, reconstruct=rebuild)
    assert plan is not None
    assert min(u[2] for u in margins) >= 0
    return {
        "t": t,
        "sign": s,
        "source": len(L[0]),
        "dates": D,
        "goals": goals,
        "populations": [sorted(Counter(v).items()) for v in L],
        "margins": margins,
        "plan": plan,
        "replay": replay,
    }


def run(times, inputs):
    return [population(t, s) for t in (11, 12) for s in (-1, 1, 0)]
