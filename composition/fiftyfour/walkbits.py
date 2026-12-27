"""Traffic under calibrated ray cuts. Integer prices, one-based site IDs."""

from collections import Counter, defaultdict
from math import comb, isqrt, log2

from ..liv_pilot.punctures import cells, conjugacy, ordered, reduce_word, spatial, third
from ._walkmenus import blockers, cover, cuts, mask, pack, pairs


def crossings(E, marks):
    # Project onto height perpendicular to (21,1). Coordinates are in thirds.
    for (x, y), (a, b) in E:
        v = 3 * (21 * y - x)
        w = 3 * (21 * b - a)
        result = []
        for j, (u, h) in enumerate(marks, 1):
            t = 21 * h - u
            if not min(v, w) < t < max(v, w):
                continue
            # The intersection with this edge is ahead on the ray.
            if ((3 * x - u) * (w - v) + 3 * (a - x) * (t - v)) * (w - v) > 0:
                result.append((t, j if v < w else -j))
        yield from (j for _, j in sorted(result, reverse=v > w))


def bits(m):
    return (m - 1).bit_length()


def census(R, inner, target, h):
    cases = defaultdict(set)
    groups = defaultdict(list)
    for i, r in enumerate(R):
        groups[r["edge"]].append(i)
    for i, j in pairs(R, target, "edge"):
        cases[R[i]["edge"]].update(
            blockers(
                tuple(
                    sorted(
                        {mask(u) for u in cuts(R, i, j, h)},
                        key=lambda a: (a.bit_count(), a),
                    )
                )
            )
        )
    points = [p for p, *_ in cells(3)]

    def menu(U, rows):
        k = len(U)
        q = 2 if h == "K" else 3
        array = 5 * k + (8 if q == 2 else 13) * comb(k, q)
        L = bits(9 * k + 1)
        w = bits(2 * k) if k else 0
        data = [points[i - 1] for i in U]
        seen = defaultdict(dict)
        out = []
        for i in rows:
            r = R[i]
            raw = tuple(crossings(spatial(r["word"]), data))
            assert len(raw) <= 9 * k
            W = reduce_word(raw) if q == 2 else conjugacy(raw)
            s, P = ordered(W)
            V = P if q == 2 else third(s, P)
            assert all(abs(t) <= 9 for _, t in s)
            assert all(abs(t) <= (81 if q == 2 else 2187) for _, t in V)
            for key, reading in (("array", (s, V)), ("word", W), ("raw", raw)):
                assert seen[key].setdefault(reading, r[target]) == r[target]
            out.append((len(raw), len(W), L + w * len(raw), L + w * len(W), array))
        return out

    counts = Counter()
    costs = defaultdict(list)
    special = []
    for E, rows in groups.items():
        U = cover(cases[E])
        c = len({R[i][target] for i in rows})
        k = len(U)
        counts[c, k] += 1
        K = menu(inner, rows)
        H = menu(U, rows)
        assert k <= 4 and c >= 1
        for i, F, S in zip(rows, K, H, strict=True):
            for t, C in (("fixed", F), ("chosen", S)):
                costs[t].append(
                    (
                        *C,
                        C[2] + (6 * k if t == "chosen" else 0),
                        C[3] + (6 * k if t == "chosen" else 0),
                        C[4] + (6 * k if t == "chosen" else 0),
                    )
                )
            costs["rank"].append((bits(c), bits(c) + bits(len(groups))))
            if F[3] < S[3] + 6 * k:
                special.append([i, U, F, S])

    def stats(D):
        return {
            "total": [sum(a) for a in zip(*D, strict=True)],
            "maximum": [max(a) for a in zip(*D, strict=True)],
        }

    return {
        "size": sorted(counts.items()),
        "bill": {t: stats(C) for t, C in costs.items()},
        "longer": len(special),
        "example": special[:1],
    }


def classes(n):
    from ..liv_pilot.punctures import balanced, necklace

    G = Counter()
    F = defaultdict(set)
    for w in balanced(n):
        S = spatial(w)
        E = tuple(sorted(S))
        G[E] += 1
        F[E].add(necklace(S))
    return [
        n,
        len(G),
        max(G.values()),
        max(map(len, F.values())),
        sum(G.values()),
        sum(map(len, F.values())),
    ]


def patch(n, m, flat=False):
    """Distribution of END cycles, lower bound via a fixed last exit at each vertex."""
    W = {
        (x, y): 1 if flat else min(x + 1, y + 1, m - x, m - y) ** 2
        for x in range(m)
        for y in range(m)
    }
    S = sum(W.values())
    assert n >= S
    A = {p: n * w // S for p, w in W.items()}
    J = sorted(W, key=lambda p: -(n * W[p] % S))
    for p in J[: n - sum(A.values())]:
        A[p] += 1
    assert min(A.values()) >= 1 and sum(A.values()) == n
    local = defaultdict(lambda: [0] * 3)
    for (x, y), w in A.items():
        local[x, y][0] = w
        local[x + 1, y][1] = w
        local[x + 1, y + 1][2] = w
    score = 0
    den = 0
    for a, b, c in local.values():
        u = a + b + c
        score += log2(comb(u, a)) + log2(comb(b + c, b))
        den += log2(u)
    return [m, len(local), round(3 * n * log2(3) - score, 4), round(den, 4)]


def run(times, inputs):
    R, inner, _, _ = pack(3)
    scale = []
    for j in range(6, 21, 2):
        N = 2**j
        m = isqrt(isqrt(N // j))
        scale.append([N, patch(N, m), patch(N, m, True), patch(N, 2 * m)])
    return {
        "classes": [classes(n) for n in range(1, 5)],
        "wire": {z: census(R, inner, z, h) for z, h in (("word", "K"), ("free", "Q"))},
        "estimates": scale,
    }
