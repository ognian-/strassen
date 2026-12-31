"""Reversal-even readings and the exact joint kernel on a physical square side."""

import argparse
import json
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path

from composition.lvii_pilot.gln import square


def rev(t, r, m):
    return 1 + (t - 1) % m + r - (r - t) % m - t


def direct(pairs, r, m):
    """Signed equations. A missing partner is zero, a reversal gives an opposite value."""
    arcs = [{v[j]: i for i, v in enumerate(pairs)} for j in (0, 1)]
    seen = set()
    active = []
    for i in range(len(pairs)):
        if i in seen:
            continue
        queue = [i]
        sign = {i: 1}
        killed = False
        while queue:
            u = queue.pop()
            seen.add(u)
            for e in (0, 1):
                v = arcs[e].get(rev(pairs[u][e], r, m))
                if v is None or sign.get(v, 0) == sign[u]:
                    killed = True
                elif v not in sign:
                    sign[v] = -sign[u]
                    queue.append(v)
        if not killed:
            active.append(tuple(sorted(pairs[z] for z in sign)))
    return sorted(active)


def criterion(pairs, r, m):
    return sorted(
        ((x, y), (r - y, r - x))
        for x, y in pairs
        if r > x + y
        and (r - x - y) % m == 0
        and (x - 1) // m == x // m == y // m == (y - 1) // m
    )


def verify(pairs, r, m):
    H = direct(pairs, r, m)
    assert H == criterion(pairs, r, m)
    # A single left linear moment in each of these different cells is enough.
    assert len({x % m for ((x, y), _) in H}) == len(H)
    for (x, y), (u, v) in H:
        assert x < u and u - x == v - y and x % m == u % m and y % m == v % m
        assert (r - x - y) * (2 * y - x) == x * x - 2 * y * y
        assert r <= 2 * (m - 2) ** 2 + 3 * (m - 2) + 1
    return H


def width_scan():
    totals = Counter()
    prices = Counter()
    hard = []
    records = []
    for r in range(1, 1771):
        p = [(x + r, y) for x, y in square.partners(r)]
        assert not verify(p, r, 30)
        cost = chain(p, r, 30)
        prices[cost["amplification"]] += 1
        if cost["amplification"] > 2:
            hard.append((r, p, cost))
        if r > 300:
            continue
        for m in range(1, 41):
            H = verify(p, r, m)
            if H:
                totals[m] += len(H)
                records.append((m, r, H))
    examples = []
    for m in range(1, 41):
        # The supplied prime widths up to 40 for which two is a nonzero square.
        for q, t in ((7, 2), (17, 3), (23, 9), (31, 4)):
            if m % q:
                continue
            assert (2 * t * t - 1) % q == 0
            x, y = 2 * t + 1, t + 1
            r = x * y * (m // q)
            D = verify([(u + r, v) for u, v in square.partners(r)], r, m)
            assert D
            examples.append((m, r, D[0]))
    assert set(totals) == {x[0] for x in examples}
    return {
        "totals": sorted(totals.items()),
        "exceptions": records,
        "witnesses": examples,
        "costs": sorted(prices.items()),
        "hard": hard,
    }


def gram(k):
    # Orthogonal projection onto the reversal-odd subspace after taking out the trend.
    M = 6 * k
    support = [(0, 3 * k), (1, 2 * k), (0, 4 * k), (1, 3 * k), (0, 6 * k), (1, 6 * k)]
    vectors = [(1, -1, -1, 1, 0, 0), (1, -1, 0, 0, -1, 1)]
    obs = []
    four_s = M * (M * M - 1) // 3
    assert 3 * four_s == M * (M * M - 1)
    for v in vectors:
        U = dict(zip(support, v, strict=True))
        row = []
        for arc in (0, 1):
            x = [U.get((arc, j), 0) for j in range(1, M + 1)]
            y = [a - b for a, b in zip(x, x[::-1], strict=True)]
            slope = sum((2 * j + 1 - M) * a for j, a in enumerate(y))
            row.extend(four_s * a - slope * (2 * j + 1 - M) for j, a in enumerate(y))
        obs.append(row)
    result = [
        [
            Q(sum(a * b for a, b in zip(x, y, strict=True)), (2 * four_s) ** 2)
            for y in obs
        ]
        for x in obs
    ]
    assert result == [
        [
            Q(1 + int(i == j)) - Q(4 * k * k, four_s) * ((2, 7), (7, 25))[i][j]
            for j in range(2)
        ]
        for i in range(2)
    ]
    return [[str(t) for t in row] for row in result]


def chain(pairs, r, m, release=()):
    """Price of reversal means with exact folded sums. Free real values, no centring."""
    maps = [{v[j]: i for i, v in enumerate(pairs)} for j in (0, 1)]
    n = len(pairs)
    high = 2 * n + 3
    dist = [high] * n
    edges = set()
    for i, pair in enumerate(pairs):
        if pair in release:
            dist[i] = 0
        for e, t in enumerate(pair):
            other = maps[e].get(rev(t, r, m))
            if other is None or other == i:
                dist[i] = min(dist[i], 1 if other == i else 2)
            else:
                edges.add(tuple(sorted((i, other))))
    for _ in range(n):
        for i, j in sorted(edges):
            dist[j] = min(dist[j], 2 + dist[i])
            dist[i] = min(dist[i], 2 + dist[j])
    assert max(dist, default=0) < high
    color = {}
    for i in range(n):
        if i not in color:
            color[i] = 1
            q = [i]
            while q:
                s = q.pop()
                for u, v in edges:
                    if s in (u, v) and u + v - s not in color:
                        color[u + v - s] = -color[s]
                        q.append(u + v - s)
    P = [
        {x[e]: color[i] * d for i, (x, d) in enumerate(zip(pairs, dist, strict=True))}
        for e in (0, 1)
    ]
    for V in P:
        for t, a in V.items():
            assert abs(a + V.get(rev(t, r, m), 0)) <= 2
    assert all(dist[pairs.index(p)] == 0 for p in release)
    return {
        "prices": dist,
        "edges": sorted(edges),
        "amplification": max(dist, default=0),
    }


def run():
    data = width_scan()
    data["centres"] = {}
    repair = [(u + 15, v) for u, v in square.partners(15)]
    data["witness"] = chain(repair, 15, 7, [(5, 3)])
    for k in (61, 67, 71, 73):
        rows = []
        charged = []
        for r in range(180 * k - 3, 180 * k + 4):
            pairs = list(square.partners(r))
            row = []
            links = []
            for c in (0, 1, 2):
                graph = square.graph(r, c, pairs)
                p = [(r + u, v) for u, v in graph["pairs"]]
                H = verify(p, r, 30)
                links.append(chain(p, r, 30))
                assert not H
                row.append([len(p), len(graph["chords"]), len(H)])
            rows.append(row)
            charged.append(links)
        data["centres"][k] = {"rows": rows, "gram": gram(k), "prices": charged}
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.parse_args().out.write_text(
        json.dumps(run(), sort_keys=True, indent=2) + "\n"
    )
