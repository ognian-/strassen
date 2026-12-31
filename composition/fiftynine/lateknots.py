"""Unknown stopping distance on the weighted knot clock with one phase unavailable."""

from itertools import combinations

from .together import knot


def fits(x, y):
    return all(v <= w for v, w in zip(x, y, strict=True))


def chains(rows):
    P = []
    for i, x in enumerate(rows):
        opts = [j for j, p in enumerate(P) if fits(rows[p[-1]], x)]
        if opts:
            j = max(opts, key=lambda j: (sum(rows[P[j][-1]][2:4]), -j))
            P[j].append(i)
        else:
            P.append([i])
    return P


def calendar(d):
    def open_date(t):
        return 1 + (t - 1) % 30 != d

    times = [t for t in range(1, 121) if open_date(t)]
    total = [[0] * 6]
    for j in range(1, 121):
        total.append(
            [x + y * open_date(j) for x, y in zip(total[-1], knot(j), strict=True)]
        )
    delta = total[30]
    speed = min(delta)
    assert min(delta[2:]) >= max(delta[:2])
    for t in range(60, 91):
        assert min(total[t + 30]) == min(total[t]) + speed

    A = [[t for t in times if not knot(t)[1 - j]] for j in range(2)]

    def slots(j, t):
        return sum(v <= t for v in A[j])

    rows = []
    for t in times:
        h = min(total[t])
        if h == min(total[t - 1]):
            continue
        u, v = (x - h for x in total[t][:2])
        assert min(u, v) == 0
        if min(total[t][2:]) < h + u + v:
            assert h == 1 and t == 3 and d in (1, 2)
            assert all(not all(knot(j)) for j in times if j <= 3)
            u = v = 0
        rows.append((h, t, u, v, slots(0, t) - u, slots(1, t) - v))
    P = chains(rows)
    width = len(P)
    assert 2 <= width <= 4
    first = [r for r in rows if 60 < r[1] <= 90]
    last = [r for r in rows if 90 < r[1]]
    assert len(first) == len(last) == speed
    shift = [
        speed,
        30,
        delta[0] - speed,
        delta[1] - speed,
        speed - delta[0] - delta[1] + len(times) // 4,
        speed - delta[0] - delta[1] + len(times) // 4,
    ]
    assert all(
        [j - i for i, j in zip(u, v, strict=True)] == shift
        for u, v in zip(first, last, strict=True)
    )
    for p in P:
        a = [rows[j][1] + 30 for j in p if 60 < rows[j][1] <= 90]
        b = [rows[j][1] for j in p if rows[j][1] > 90]
        assert a == b
    conflicts = {}
    for i, k in combinations(range(len(rows)), 2):
        x, y = rows[i], rows[k]
        if fits(x, y):
            continue
        charges = []
        for j in (0, 1):
            gap = x[j + 2] - y[j + 2]
            if gap > 0:
                charges.append([A[j][slots(j, x[1]) - gap], j, gap])
        assert charges
        conflicts[i, k] = min(charges)

    def clique(size, active):
        if not size:
            return []
        for i in active:
            future = [k for k in active if (i, k) in conflicts]
            if len(future) >= size - 1:
                b = clique(size - 1, future)
                if b is not None:
                    return [i, *b]
        return None

    forced = clique(width, list(range(len(rows))))
    assert forced is not None
    alpha, i, j = min((v[0], i, j) for (i, j), v in conflicts.items())
    triple = []
    if width == 3:
        beta, *triple = min(
            (max(conflicts[a, b][0] for a, b in combinations(w, 2)), *w)
            for w in combinations(range(len(rows)), 3)
            if all(p in conflicts for p in combinations(w, 2))
        )
        groups = [[0], [1, 2]]
    elif width == 4:
        beta = alpha
        groups = [[0, 1], [2, 3]]
        assert all(conflicts[forced[0], v][0] == alpha for v in forced[1:])
    else:
        beta = alpha
        groups = [[0], [1]]
    skips = []
    for group in groups:
        during = [rows[i] for j0 in group for i in P[j0]]
        common = set()
        for k in (0, 1):
            for t in A[k]:
                if t >= beta:
                    break
                need = max(
                    v[k + 2] - max(0, slots(k, v[1]) - slots(k, t)) for v in during
                )
                if need > len(common.intersection(A[k])):
                    common.add(t)
        assert not common or min(common) >= alpha
        for j0 in group:
            schedule = set(common)
            date = beta - 1
            for i0 in P[j0]:
                r = rows[i0]
                if r[1] > date:
                    for k in (0, 1):
                        need = r[k + 2] - len(schedule.intersection(A[k]))
                        options = [t for t in A[k] if date < t <= r[1]]
                        assert 0 <= need <= len(options)
                        if need:
                            schedule.update(options[-need:])
                    date = r[1]
                gone = [t for t in schedule if t <= r[1]]
                assert len(gone) == r[2] + r[3]
                assert all(
                    total[r[1]][k] - sum(knot(t)[k] for t in gone) >= r[0]
                    for k in range(6)
                )
            skips.append(sorted(schedule))
    return {
        "missing": d,
        "velocity": delta,
        "rows": rows,
        "chains": P,
        "antichain": forced,
        "first": [alpha, i, j],
        "second": [beta, *triple],
        "groups": groups,
        "skip": skips,
    }


def run(times=None, inputs=None):
    return [calendar(i) for i in range(31)]
