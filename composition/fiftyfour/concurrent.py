"""Minimum separation times under simultaneous signed unit updates."""

from itertools import combinations, product
from math import comb, isqrt

from ..fiftythree.horizons import INPUT, mask
from ..liv_pilot.edits import base, read
from ..liv_pilot.edits import run as pilot

AXES = "adnuxyc"
START = tuple(base(0)[s] for s in AXES)


def endpoint(h, submit=None):
    # A single test either picks one j or cuts between two consecutive j.
    interval = [
        range(max(int(s == "u"), v - h), v + h + 1)
        for s, v in zip(AXES, START, strict=True)
    ]
    seen = 0
    counts = [0, 0]
    D = {}

    def add(key, j, p):
        steps = [abs(x - y) for x, y in zip(p, START, strict=True)]
        M = max(steps)
        if M > h:
            return
        z = (key, j, M)
        if submit is not None:
            submit(key, j, p, steps)
            return
        counts[key] += 1
        D[z] = min(D.get(z, (1000, ())), (sum(steps), p))

    for a, d, n, u, x, y in product(*interval[:-1]):
        seen += 1
        V = ((a + u * u * (u * u - a)) ** 2 - 1) * (n + 4 * d * y) ** 2 + 1
        if V < 0:
            continue
        L = isqrt(V)
        q = (L - x) // u
        if q < 0 or q > 31 + h:
            continue
        pos = (a, d, n, u, x, y)
        if V == L * L and x + q * u == L:
            for j in range(max(q - h, 0), min(32, q + h + 1)):
                add(0, j, pos + (q - j,))
        for t in (q, q + 1):
            if t >= 1 and (x + u * (t - 1)) ** 2 <= V <= (x + u * t) ** 2:
                for j in range(max(1, t - h), min(32, t + h + 1)):
                    add(1, j, pos + (t - j,))
    return seen, counts, D


def word(length, p, k):
    batches = [[] for _ in range(length)]
    index = 0
    for s, x, y in zip(AXES, START, p, strict=True):
        assert abs(x - y) <= length
        for _ in range(abs(x - y)):
            batches[index % length].append(s + ("+" if x < y else "-"))
            index += 1
    assert all(1 <= len(b) <= k and len({t[0] for t in b}) == len(b) for b in batches)
    return batches


def answer(j, W):
    g = base(j)
    for step, B in enumerate(W):
        for s, t in B:
            g[s] += 1 if t == "+" else -1
        if min(g.values()) < 0:
            return [step, "illegal"]
    z = read(g)[10]
    return [len(W), z]


def check(k, records, key):
    listwords = []
    for j in range(key, 32):
        h, _, p = records[key, j]
        w = word(h, p, k)
        obs = [answer(i, w) for i in range(32)]
        if p[-1] == -h and h == j + 1 - key and p[:-1] == START[:-1]:
            assert obs[j - key] == [h - 1, "illegal"]
        elif not key:
            assert [i for i, t in enumerate(obs) if t == [h, 0]] == [j]
        else:
            (a, f), (b, g) = obs[j - 1 : j + 1]
            assert a == b == h and f >= 0 >= g and f > g
        listwords.append([j, h, w])
    return listwords


def update(k, D):
    best = {}
    for key in (0, 1):
        for j in range(key, 32):
            h = j + 1 - key
            best[key, j] = (h, h, START[:-1] + (-h,))
    for (key, j, M), (n, p) in D.items():
        h = max(M, (n + k - 1) // k)
        best[key, j] = min(best[key, j], (h, n, p))
    top = max(h for h, n, p in best.values())
    plan = {}
    for key, name in enumerate(("mask", "sign")):
        words = check(k, best, key)
        levels = [min(32, 1 + sum(d <= j for i, d, w in words)) for j in range(top + 1)]
        plan[name] = {"classes": levels, "sharp": levels.index(32), "proofs": words}
    return plan


def literal():
    separating = []
    for r in (1, 2):
        for args in combinations(INPUT, r):
            for d in product((-1, 1), repeat=r):
                rows = []
                for i in (1, 2):
                    g = base(i)
                    for a, b in zip(args, d, strict=True):
                        g[a] += b
                    rows.append(None if min(g.values()) < 0 else mask(read(g)))
                if rows[0] != rows[1]:
                    separating.append([args, d, rows])
    assert len(separating) == 2 and all("u" in a for a, d, r in separating)
    return separating


def run(times, inputs):
    # The 10-step serial census from the earlier pilot already exhausts
    # every j. Six rounds suffice at all larger capacities, verified below.
    serial = pilot()
    seen, T, D = endpoint(6)
    plans = {k: update(k, D) for k in range(2, 8)}
    assert all(
        h <= 6 for p in plans.values() for H in p.values() for j, h, w in H["proofs"]
    )
    rows = []
    for k in range(1, 26):
        options = sum(comb(25, i) * 2**i for i in range(1, k + 1))
        bits = (options - 1).bit_length()
        m, s = (
            (serial["masks"].index(32), serial["signs"].index(32))
            if k == 1
            else (plans[min(k, 7)][x]["sharp"] for x in ("mask", "sign"))
        )
        rows.append([k, options, bits, m, s, m * bits, s * bits])
    return {
        "literal": literal(),
        "serial": [serial["masks"], serial["signs"]],
        "endpoints": [seen, T, len(D)],
        "batches": plans,
        "prices": rows,
    }
