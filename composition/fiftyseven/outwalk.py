"""Reversible carrier walks on the signed stock graph."""

import json
from collections import Counter
from itertools import combinations
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fortyseven.common import get
from ._outstock import board, fringe, params, pen, s
from .closing import compile_solver

REQUIRES = ("exits",)


def jobs():
    P, old, S, V = params()
    pairs = [None, *sorted(V), *(q for w in fringe(S).values() for q in w)]
    ids = {v: j for j, v in enumerate(pairs)}
    paid = json.loads((pen.HERE / "_paid538.json").read_text())
    text = board()
    for w in (paid, old):
        sequence = [ids[t[2:]] * (1 if t[1] == 2 else -1) for t in map(s.normalize, w)]
        text += " ".join(map(str, [len(w), *sequence])) + "\n"
    return P, pairs, (paid, old), text


def decode(pairs, k, r):
    a, b, u = pairs[abs(r)]
    return [k, 2, a, b, u] if r > 0 else [k, 1, u, a, b]


def covering(prices, family):
    n = len(prices)
    labels = [x for x, c, t in prices]
    until = [t for x, c, t in prices]
    simple = min(until)
    deadline = family[(1 << n) - 1]
    best = [[0] * n for _ in range(n)]
    for m, t in family.items():
        members = [i for i in range(n) if m >> i & 1]
        for i, j in combinations(members, 2):
            best[i][j] = max(best[i][j], t)
    extra = []
    for i, j in combinations(range(n), 2):
        a, b = min(until[i], until[j]), best[i][j]
        assert a <= b
        if a < b:
            extra.append([labels[i], labels[j], a, b])
    retained = []
    for m, t in sorted(family.items(), key=lambda z: (-z[1], -z[0].bit_count(), z[0])):
        if not any(m & k == m for k, _ in retained):
            retained.append([m, t])
    # Is there a date at which every pair can still share an optimal
    # prefix, while three clients together cannot? Check the first
    # date at which such a family could fail.
    bad = []
    for i, j, k in combinations(range(n), 3):
        q = min(best[i][j], best[i][k], best[j][k])
        if q <= deadline:
            continue
        r = (1 << i) | (1 << j) | (1 << k)
        if not any(r & m == r and t >= q for m, t in retained):
            bad.append([q, labels[i], labels[j], labels[k]])
    return {
        "appointments": prices,
        "all": [simple, deadline],
        "sets": retained,
        **obstructions(prices, retained),
        "pair_delays": sorted(extra),
        "triple_failures": len(bad),
        "first_failure": min(bad, default=None),
    }


def analyze(lines, P, pairs, words, allowed):
    output = []
    family = {}
    prices = []
    offers = []
    for row in lines.splitlines():
        tag, *data = row.split()
        w = words[len(output)]
        if tag == "price":
            prices.append(list(map(int, data)))
            continue
        if tag == "deadline":
            m, d = map(int, data)
            family[m] = d
            continue
        if tag == "paid":
            n, visited, count = map(int, data)
            assert n == len(w) and count == len(offers)
            assert sorted((x, len(u)) for x, j, u in offers) == [
                (x, c) for x, c, d in prices
            ]
            output.append(
                {
                    "base": n // 2,
                    "timing": covering(prices, family),
                    "states": visited,
                    "words": sorted(offers),
                    "prices": sorted(Counter(len(q) for a, j, q in offers).items()),
                    "missing": sorted(set(allowed) - {x for x, j, q in offers}),
                }
            )
            offers = []
            prices = []
            family = {}
            continue
        x, i, *path = map(int, data)
        assert tag == "trip" and x in allowed
        assert all(abs(q) <= 310 for q in path[:-1]) and x in pairs[abs(path[-1])]
        k = w[i][0]
        block = [decode(pairs, k, r) for r in path + [-r for r in reversed(path)]]
        total = w[:i] + block + w[i:]
        assert not s.ledger(total)
        assert (
            s.history(*P, total, {i: i + len(block)})["terminal"]
            == s.history(*P, w)["terminal"]
        )
        offers.append([x, i, path])
    assert len(output) == len(words) and not offers
    return output


def run(times, inputs):
    P, pairs, words, text = jobs()
    with TemporaryDirectory() as d:
        result = check_output([compile_solver(d, "_outwalk")], input=text, text=True)
    return analyze(result, P, pairs, words, get("exits", inputs)["singles"])


def obstructions(prices, family):
    # Minimal sets missing from the downward closure of the available
    # prefixes. Insert capacities from latest to earliest disclosure.
    names = [x for x, c, t in prices]
    full = (1 << len(names)) - 1
    bad = {1 << i for i in range(len(names))}
    previous = set()
    cases = {}
    blocks = []
    top = 1
    for t in sorted({t for m, t in family}, reverse=True):
        for m, q in family:
            if q != t:
                continue
            lost = {z for z in bad if not z & ~m}
            if not lost:
                continue
            bad -= lost
            add = full ^ m
            fresh = set()
            while add:
                i = add & -add
                add -= i
                for z in lost:
                    u = z | i
                    if not any(w & u == w for w in bad):
                        fresh.add(u)
            bad |= fresh
        for z in bad - previous:
            k = z.bit_count()
            top = max(top, k)
            if k >= 3:
                cases[z] = [t, 0, *[x for h, x in enumerate(names) if z >> h & 1]]
        if bad:
            blocks.append([t, *sorted(Counter(z.bit_count() for z in bad).items())])
        for z in previous - bad:
            if z in cases:
                cases[z][1] = t
        previous = bad.copy()
    assert not bad
    return {"arity": top, "higher": sorted(cases.values()), "blocks": blocks}
