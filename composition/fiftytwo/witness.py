"""One flagged branch with two distinct clean, independently usable replacements."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..fortyfive.witness import m, old
from .common import past


@cache
def domain(m):
    return sum(1 << j for j in range((m.bit_length() + 1) // 2) if m >> (2 * j) & 3)


def build():
    marked = {i for i, *_ in past(43, "witness")["edges"]}
    _, trials = m.prepare()

    cover = {}
    index = 0
    for game, report in zip(trials, old("signed")["reports"], strict=True):
        states, bit, goals = game[3]

        @cache
        def need(v, *, goals=goals):
            if not v:
                return 0
            return 1 + min(need(v & ~g) for g in goals if g & (v & -v))

        for p, _, rs in report["faults"]:
            for s, h, *_ in rs:
                j = index
                index += 1
                if j not in marked:
                    continue
                q = sum(
                    1 << i for i, t in enumerate(states) if (t & p).bit_count() == s
                )
                assert q == h
                tests = []
                for b in range(1, 2 * bit):
                    bins = [0] * (b.bit_count() + 1)
                    for i, t in enumerate(states):
                        if q >> i & 1:
                            bins[(t & b).bit_count()] |= 1 << i
                    tests.append([max(map(need, bins)), b, sorted(set(bins) - {0})])
                for cap in range(1, need(q) + 1):
                    good = [t for t in tests if t[0] <= cap]
                    if not good:
                        continue
                    winner = None
                    for u, v in combinations(good, 2):
                        if not domain(u[1]) & domain(v[1]) and u[2] != v[2]:
                            key = sorted([u[1].bit_count(), v[1].bit_count()])
                            cand = [key[-1], sum(key), u, v]
                            if winner is None or cand < winner:
                                winner = cand

                    if winner:
                        # Keep the actual game and its first successful cap.
                        cover[j] = (states, 2 * bit, cap, q, goals)
                        break
    return cover


def accept(game, mode):
    states, w, cap, q, goals = game

    @cache
    def passes(v, r=cap):
        return (
            not v or r > 0 and any(passes(v & ~g, r - 1) for g in goals if g & (v & -v))
        )

    states = [(1 << j, t) for j, t in enumerate(states) if q >> j & 1]
    result = set()
    for v in range(1, w):
        for u in range(v if mode else 1):
            if domain(u) & domain(v):
                continue
            groups = {}
            for bit, t in states:
                x, y = (t & u).bit_count(), (t & v).bit_count()
                k = (x, y) if mode == 2 else x - y
                groups[k] = groups.get(k, 0) | bit
            if all(passes(z) for z in groups.values()):
                result.add((u, v))
    return result


def analyze(games, mode):
    out = {i: accept(g, mode) for i, g in games.items()}
    impossible = []
    caps = []

    def best(p):
        u, v = p
        return [
            domain(u | v).bit_count(),
            (u | v).bit_count(),
            u.bit_count().bit_length() + v.bit_count().bit_length(),
            u,
            v,
        ]

    for i, j in combinations(games, 2):
        bad = []
        for k in range(5):
            readings = [p for p in out[i] & out[j] if not domain(p[0] | p[1]) >> k & 1]
            if not readings:
                bad.append(k)
                continue
            d = min(map(best, readings))
            caps.append(d)
        if bad:
            impossible.append([i, j, bad])
    table = sorted(Counter(tuple(p[:3]) for p in caps).items())
    return {"missing": impossible, "costs": table}


def run(times, inputs):
    z = build()
    data = [analyze(z, m) for m in range(3)]
    assert [r[:2] for r in data[0]["missing"]] == past(51, "witness")[-1][0]

    # Allow repeated domains. Find the first passing common two-channel
    # read for every previously impossible erasure, in increasing support.
    def checker(game):
        states, w, cap, q, goals = game

        @cache
        def ok(v, r):
            return (
                not v or r > 0 and any(ok(v & ~g, r - 1) for g in goals if g & (v & -v))
            )

        live = [(1 << j, t) for j, t in enumerate(states) if q >> j & 1]

        @cache
        def probe(u, v):
            if u >= w or v >= w:
                return False
            groups = {}
            for bit, t in live:
                key = t & u if v < 0 else ((t & u).bit_count(), (t & v).bit_count())
                groups[key] = groups.get(key, 0) | bit
            return all(ok(g, cap) for g in groups.values())

        return probe

    valid = {a: checker(game) for a, game in z.items()}
    supports = sorted(
        range(1, 1024), key=lambda t: (domain(t).bit_count(), t.bit_count(), t)
    )

    @cache
    def read(a, b, sites):
        if not valid[a](sites, -1) or not valid[b](sites, -1):
            return
        v = sites
        while v:
            u = (v - 1) & sites
            while True:
                if u | v == sites and valid[a](u, v) and valid[b](u, v):
                    return u, v
                if not u:
                    break
                u = (u - 1) & sites
            v = (v - 1) & sites

    def search(a, b, k, mask=1023):
        for sites in supports:
            if sites & ~mask or (domain(sites) >> k) & 1:
                continue
            if ans := read(a, b, sites):
                return [a, b, k, domain(sites).bit_count(), sites.bit_count(), *ans]

    last = [search(a, b, k) for a, b, cases in data[2]["missing"] for k in cases]
    assert all(last)
    free = []
    opt = []
    for mask in sorted(range(1024), key=int.bit_count):
        if opt and mask.bit_count() > opt[0][0]:
            break
        if not all(
            f(mask & ~(3 << (2 * k)), -1) for k in range(5) for f in valid.values()
        ):
            continue
        free.append(mask)
        queries = [
            search(a, b, k, mask) for a, b in combinations(z, 2) for k in range(5)
        ]
        if all(queries):
            price = sorted(Counter(tuple(r[3:5]) for r in queries).items())
            opt.append([mask.bit_count(), mask, price])
    assert opt
    return [*data, last, [free, opt]]
