"""Every singleton position on a translated 30-clock, allowing repeated visits."""

from collections import Counter

from .nivenclock import U
from .nivenshift import conflict


def equality():
    # Coordinates are offsets 0 through 29 here. Translation puts the
    # first paid position at zero, even on a forward walk starting at one.
    rows = [conflict(j, (1,)) for j in range(30)]
    collision = Counter(
        tuple(j for j, v in enumerate(rows) if v >> i & 1) for i in range(3600)
    )
    keep = []
    for R in sorted(collision, key=lambda v: (-len(v), v)):
        if not any(set(R) <= set(P) for P in keep):
            keep.append(R)
    reps = {}
    for R in keep:
        Q = min(tuple(sorted(s * (a - b) % 30 for a in R)) for s in U for b in R)
        reps.setdefault(Q, [0, 0])
        reps[Q][0] += 1
        reps[Q][1] += collision[R]
    long = tuple(sorted((0, *(j for j in range(30) if j % 6 in (1, 5)))))
    assert len(keep) == 240 and all(
        tuple(sorted((j + i) % 30 for j in long)) in collision for i in range(30)
    )
    return (
        keep,
        sorted(reps.items()),
        sorted(Counter(len(R) for R in collision.elements()).items()),
    )


def bound(n):
    v = n // 2
    w = n - v
    return max(v - v // 3 + (w // 3 + 4) // 5, w - w // 3 + (v // 3 + 4) // 5)


def small(n):
    return {2: (0, 3), 3: (0, 1, 3), 4: (0, 1, 3, 4)}.get(n, tuple(range(n)))


def prices(rows):
    out = []
    for n in range(30):
        m = bound(n)
        # 5n+12*max(i,j) is necessary. For an improvement, the larger
        # parity count after removing complete rounds is bounded above.
        possible = []
        for j in range((n + 1) // 2, (30 * (m - 1) - 5 * n) // 12 + 1):
            if all(5 * n + 12 * r + 8 * (r % 3) <= 30 * (m - 1) for r in (j, n - j)):
                possible.append(j)
        assert possible == ([6] if n == 9 else [])

        def load(dates, family):
            return max(sum(k in R for k in dates) for R in family)

        chosen = small(n)
        delay = max(chosen, default=-1) + 1 - n
        assert load(chosen, rows) == m
        # Every shorter schedule would have to omit fewer hits than needed
        # in the heaviest length-eleven set on that prefix.
        below = []
        for t in range(n, n + delay):
            x = load(range(t), [R for R in rows if len(R) == 11])
            assert x - (t - n) > m
            below.append([t, x])
        out.append([n, m, n - m, delay, below])
    return out


def run(times, inputs):
    S, reps, hist = equality()
    for N in range(1, 151):
        n = N % 30
        assert bound(N) == 11 * (N // 30) + bound(n)
    return {
        "orbits": reps,
        "collisions": hist,
        "prices": prices(S),
        "pairs": [
            (conflict(0, (1,)) & conflict(j, (1,))).bit_count() for j in range(30)
        ],
    }
