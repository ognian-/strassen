"""Exact fibres of one power at the consecutive calibrated phase."""

from time import perf_counter


def joins(k):
    states = {(0, 0): 1}
    work = 0
    for _ in range(k // 2):
        N = {}
        work += len(states)
        for (u, v), w in states.items():
            r = k + v - 2 * u
            for z in [r // 2] if r % 2 == 0 else [r // 2, r // 2 + 1]:
                key = (v, z)
                N[key] = N.get(key, 0) + w * (2 - r % 2)
        states = N
    total = diag = 0
    for (u, v), w in states.items():
        if k % 2 == 0:
            total += w * states.get((v, u), 0)
            if u == v:
                diag += w
        else:
            for d in (-1, 0, 1):
                y, r = divmod(k - d + v - 2 * u, 2)
                if r:
                    continue
                total += (2 - abs(d)) * w * states.get((y, v), 0)
                if y == u and d:
                    diag += w
    assert total >= diag and (total - diag) % 2 == 0
    return (total - diag) // 2, diag, len(states), work


def exact(k):
    """Integer coordinates of A+iB with the phase (1+i sqrt(15))/4."""
    mod = 4**k
    p = [(mod, 0)]
    for _ in range(k):
        x, y = p[-1]
        p.append(((x - 15 * y) // 4, (x + y) // 4))
    u, v = p[-1]
    r = -2 * k * mod + 2 * sum(x for x, y in p[1:])
    s = 2 * sum(y for x, y in p[1:])
    t = 2 * (mod - u)
    w = 2 * v
    vals = [(r, s)]
    for j in range(k):
        vals += [
            (x + 2 * (p[j][0] - p[j + 1][0]), y + 2 * (p[j][1] - p[j + 1][1]))
            for x, y in vals
        ]
    seen = {}
    collisions = []
    for j, (r, s) in enumerate(vals):
        key = (r * r + 15 * w * w + t * t + 15 * s * s, 2 * r * w + 2 * t * s)
        if key in seen:
            collisions.append((seen[key], j))
        else:
            seen[key] = j
    return collisions


def run(times, inputs):
    result = {}
    stamp = perf_counter()
    for k in range(1, 151):
        pairs, diag, n, work = joins(k)
        row = {"pairs": str(pairs), "diagonal": str(diag), "middle": n, "visits": work}
        if k <= 16:
            labels = exact(k)
            assert len(labels) == pairs
            row["joined"] = labels
        result[str(k)] = row
    times["all"] = perf_counter() - stamp
    return result
