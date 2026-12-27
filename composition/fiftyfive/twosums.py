"""Two distinct sum clients at every finite supply."""

import json
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path

from ..fiftyfour.activations import certify
from ..fiftyfour.activations import make as one
from ..fiftythree.waivers import profile

TEMPLATES = json.loads(Path(__file__).with_name("_twosums.json").read_text())


def colex(n, q):
    return sorted(combinations(range(n), q), key=lambda S: sum(1 << j for j in S))


def check_templates():
    record = {}
    for code, ((a, b), (x, y)) in TEMPLATES.items():
        t, q, gap, end = map(int, code)
        h = t + 2 - gap
        n = len(a[0])
        assert comb(n - 1, q) < h <= comb(n, q)
        guards = []
        for i, S in enumerate(colex(n, q)):
            v = [sum(row[j] for j in S) - c for row, c in zip(a, b, strict=True)]
            w = [sum(row[j] for j in S) - c for row, c in zip(x, y, strict=True)]
            ords = list(zip(v[: t - gap], w[: t - gap], strict=True))
            sums = [(sum(v[:2]), sum(w[:2])), (sum(v[-2:]), sum(w[-2:]))]
            good = [u <= 0 and z <= 0 for u, z in ords] + [
                u < 0 and z < 0 for u, z in sums
            ]
            bad = [u >= 1 and z >= 0 for u, z in ords] + [
                u >= 0 and z >= 0 for u, z in sums
            ]
            if i < h:
                assert all(u <= 0 for u in v[t - gap :] + w[t - gap :])
                assert sum(good) == h - 1 and sum(bad) == 1
                j = bad.index(True)
                assert (ords + sums)[j] == (int(j < t - gap), 0)
                guards.append(j)
            elif end:
                assert any(bad)
            else:
                assert all(good)
        assert sorted(guards) == list(range(h))
        record[code] = guards
    return record


def make(n, k, t, e, s, delta=(1, 1)):
    """s=3 incident, s=4 disjoint. Each sum cap can have its own deficit."""
    assert n > k > 0 and t >= s and min(delta) > 0
    h, r, d = profile(n, k, t + 2, e)
    if h == k + 1:
        r, d = k - 1, 2
    q = k - r
    gap = max(0, s + 2 - d)
    stop = d <= s + 2
    core = max(0, q - s - 1)
    assert not stop or not core
    (a, b), (x, y) = TEMPLATES[f"{s}{q - core}{gap}{int(stop)}"]
    m = len(a[0]) + core
    assert m <= n - r
    H = 10 * (q + 1)
    w = max(delta)
    table = []
    caps = []
    for row, c, ramp, inc in zip(a, b, x, y, strict=True):
        # A compulsory core for the isolated prefix, and cheap tail sites.
        filler = [H] * core + row + ([H] if stop else [-H]) * (n - r - m)
        cap = c + core * H
        ramp = [H] * core + ramp + ([H] if stop else [-H]) * (n - r - m)
        table.append(
            [
                u + H + 1 + (w - 1) * (z + H + 1)
                for u, z in zip(filler, ramp, strict=True)
            ]
        )
        caps.append(cap + (w - 1) * (inc + core * H) + w * q * (H + 1))
    indices = list(range(s - gap))
    P = colex(n - r, q)
    for j in range(s + 2, d):
        S = P[j]
        indices.append(len(table))
        if j == d - 1:
            row = [1 << i for i in range(n - r)]
            caps.append(sum(row[i] for i in S) - 1)
        else:
            row = [1 + int(i in S) for i in range(n - r)]
            caps.append(2 * q - 1)
        table.append(row)
    if r and not gap and len(table) < t:
        table.append([1] * (n - r))
        caps.append(q)
    fees = []
    for j, row in enumerate(table):
        big = sum(row) + 1
        fees.append([big] * r + row)
        caps[j] += r * big
    clients = [(None, (i,), caps[i]) for i in indices]
    for pair, z in zip(((0, 1), (s - 2, s - 1)), delta, strict=True):
        clients.append((None, pair, sum(caps[i] for i in pair) - z))
    extra = len(table) - 1
    for i in range(r):
        if extra not in indices:
            clients.append((i, (extra,), caps[extra]))
        else:
            j = 0 if e is None else i
            assert e is None or r <= e
            clients.append((i, (j,), caps[j] + 1))
    assert len(clients) == h and len(fees) <= t
    return fees, clients


def run(times, inputs):
    hist = Counter()
    examples = []
    for s in (3, 4):
        for n in range(2, 11):
            for k in range(1, n):
                for t in range(s, 10):
                    for e in (None, 0, 1, 2):
                        v = [profile(n, k, t + i, e)[0] for i in range(3)]
                        for delta in ((1, 1), (2, 5)):
                            a, clients = make(n, k, t, e, s, delta)
                            W, total = certify(a, clients, k, e)
                            assert len(W) == v[2]
                            hist[s, delta, "systems"] += 1
                            hist[s, delta, "placements"] += total
                            hist[s, delta, "first_gain"] += int(v[1] > v[0])
                            hist[s, delta, "second_gain"] += int(v[2] > v[1])
                            if (n, k, t, e) in (
                                (s + 2, 1, s, None),
                                (8, 4, s, None),
                                (10, 5, s + 2, 0),
                            ) and delta == (2, 5):
                                examples.append([s, n, k, t, e, v, a, clients, W])
                        # Repeated sums reduce to the one-sum maximum if optional.
                        a, c = one(n, k, t, e)
                        assert len(c) == v[1]
                        certify(a, c, k, e)
    return {
        "guard": check_templates(),
        "totals": [[*k, v] for k, v in sorted(hist.items())],
        "examples": examples,
    }
