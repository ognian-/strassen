"""Private installations at arbitrary supply with three prescribed sum deficits."""

import json
from collections import Counter
from math import comb
from pathlib import Path

from ..fiftyfive.twosums import colex
from ..fiftyfour.activations import certify
from ..fiftythree.waivers import profile

EDGES = {
    "t": ((0, 1), (1, 2), (0, 2)),
    "s": ((0, 1), (0, 2), (0, 3)),
    "p": ((0, 1), (1, 2), (2, 3)),
    "d": ((0, 1), (1, 2), (3, 4)),
    "m": ((0, 1), (2, 3), (4, 5)),
}
TABLE = json.loads(Path(__file__).with_name("_threesums.json").read_text())


def size(g):
    return max(map(max, EDGES[g])) + 1


def order(code):
    # Preferred active subset in two small star templates consists of leaves.
    return (3, 0, 1, 2) if code in {"s221", "s231"} else tuple(range(size(code[0])))


def codes():
    for g in EDGES:
        s = size(g)
        for q in range(1, s + 3):
            for c in range(q - 1, s + 1):
                yield f"{g}{q}{c}1"
            yield f"{g}{q}{s}0"
        yield f"{g}201"


def verify():
    assert sorted(codes()) == sorted(TABLE)
    cert = {}
    for key, arrays in TABLE.items():
        g = key[0]
        q, c, stop = map(int, key[1:])
        b = c + 3
        n = len(arrays[0][0]) - 1
        assert comb(n - 1, q) < b <= comb(n, q)
        assert len(arrays) == 2 and all(len(a) == size(g) for a in arrays)
        assert all(
            len(row) == n + 1
            and min(row[:-1]) >= 1
            and max(row[:-1]) <= 10
            and q <= row[-1] <= 10 * q
            for a in arrays
            for row in a
        )
        u = order(key)
        guards = []
        for j, S in enumerate(colex(n, q)):
            cols = []
            for a in arrays:
                v = [sum(row[i] for i in S) - row[-1] for row in a]
                if j < b:
                    assert all(x <= 0 for x in v[c:])
                cols.append(v[:c] + [v[u[i]] + v[u[k]] for i, k in EDGES[g]])
            good = []
            bad = []
            for h, (x, y) in enumerate(zip(*cols, strict=True)):
                good.append(x <= -int(h >= c) and y <= -int(h >= c))
                bad.append(x >= int(h < c) and y >= 0)
            if j < b:
                assert sum(good) == b - 1 and sum(bad) == 1
                idx = bad.index(True)
                assert [z[idx] for z in cols] == [int(idx < c), 0]
                guards.append(idx)
            elif stop:
                assert any(bad)
            else:
                assert all(good)
        assert sorted(guards) == list(range(b))
        cert[key] = guards
    return cert


def spread(edges, delta, t):
    """Minimum spreads when a single filler must realize every ordinary test as well."""
    D = [0] * t
    for (i, j), z in zip(edges, delta, strict=True):
        D[i] = max(D[i], z)
        D[j] = max(D[j], z)
    caps = [z + 2 if z else 1 for z in D]
    fees = [[1] * (t + len(edges)) for _ in range(t)]
    for i, w in enumerate(fees):
        w[i] = caps[i] + 1
    for k, pair in enumerate(edges):
        for i in pair:
            fees[i][t + k] = caps[i]
    V = [(None, (i,), c) for i, c in enumerate(caps)]
    V.extend(
        (None, (i, j), caps[i] + caps[j] - z)
        for (i, j), z in zip(edges, delta, strict=True)
    )
    return fees, V


def make(n, k, t, e, g, delta):
    assert n > k > 0 and n >= 3 and t >= size(g) and len(delta) == 3 and min(delta) > 0
    h, r, d = profile(n, k, t + 3, e)
    if h == k + 1:
        assert k >= 2
        r, d = k - 2, 3
    q = k - r
    s = size(g)
    c = min(s, d - 3)
    stop = d <= s + 3
    core = max(q - s - 2, 0)
    assert not stop or not core
    key = f"{g}{q - core}{c}{int(stop)}"
    a, z = TABLE[key]
    u = order(key)
    m = len(a[0]) - 1 + core
    assert m <= n - r
    H = 20 * (q + 1)
    D = max(delta)
    table = []
    caps = []
    for i in u:
        row = [x + (D - 1) * y for x, y in zip(a[i], z[i], strict=True)]
        filler = [D * H] * core + row[:-1] + [D * H * (1 if stop else -1)] * (n - r - m)
        table.append([x + D * (H + 1) for x in filler])
        caps.append(row[-1] + core * D * H + q * D * (H + 1))
    indices = [i for i in range(s) if u[i] < c]
    # Later ordinary price clients. The last uses a binary threshold to close.
    P = colex(n - r, q)
    for j in range(s + 3, d):
        S = P[j]
        indices.append(len(table))
        if j == d - 1:
            row = [1 << i for i in range(n - r)]
            caps.append(sum(row[i] for i in S) - 1)
        else:
            row = [1 + int(i in S) for i in range(n - r)]
            caps.append(2 * q - 1)
        table.append(row)
    if r and len(indices) == len(table) < t:
        table.append([1] * (n - r))
        caps.append(q)
    fees = []
    for j, row in enumerate(table):
        big = sum(row) + 1
        fees.append([big] * r + row)
        caps[j] += r * big
    clients = [(None, (i,), caps[i]) for i in indices]
    for pair, w in zip(EDGES[g], delta, strict=True):
        clients.append((None, pair, sum(caps[i] for i in pair) - w))
    unused = next((i for i in range(len(table)) if i not in indices), None)
    for i in range(r):
        if unused is not None:
            clients.append((i, (unused,), caps[unused]))
        else:
            j = 0 if e is None else i
            assert e is None or r <= e
            clients.append((i, (j,), caps[j] + 1))
    assert len(clients) == h and len(fees) <= t
    return fees, clients


def run(times, inputs):
    hist = Counter()
    examples = []
    sharp = {}
    for g, E in EDGES.items():
        s = size(g)
        for n in range(3, 11):
            for k in range(1, n):
                for t in range(s, 10):
                    for e in (None, 0, 1, 2):
                        v = [profile(n, k, t + i, e)[0] for i in (2, 3)]
                        for delta in ((1, 1, 1), (2, 1, 5)):
                            a, clients = make(n, k, t, e, g, delta)
                            W, total = certify(a, clients, k, e)
                            assert len(W) == v[1]
                            hist[g, delta, "systems"] += 1
                            hist[g, delta, "placements"] += total
                            hist[g, delta, "gain"] += int(v[1] > v[0])
                            if (n, k, t, e) in (
                                (3, 2, s, 0),
                                (8, 4, s, 1),
                                (10, 5, s + 2, 0),
                            ) and delta == (2, 1, 5):
                                examples.append([g, n, k, t, e, v, a, clients, W])
        a, V = spread(E, (2, 1, 5), s + 1)
        assert certify(a, V, 1)[0] == [(i,) for i in range(s + 4)]
        sharp[g] = [max(row) - min(row) for row in a]
    # Require all three sums alone. Every singleton exposes one missing discount.
    a, V = spread(EDGES["t"], (1, 1, 1), 3)
    triangle = [[r[3:] for r in a], V[3:]]
    certify(*triangle, 1)
    return {
        "guard": verify(),
        "totals": [[*k, v] for k, v in sorted(hist.items())],
        "examples": examples,
        "spreads": sharp,
        "gate": triangle,
    }
