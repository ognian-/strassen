"""Incompatible Jones returns on the two actual middle levels."""

import argparse
import json
from collections import Counter
from itertools import combinations as choose
from itertools import combinations_with_replacement, permutations
from math import comb
from pathlib import Path


def state_mask(S):
    return sum(1 << j for j in S)


def contains(A, B):
    return A & B == B


def initial(p):
    settings = {}
    pairs = []
    for S in choose(range(2 * p), p):
        a, b, c, d = (
            tuple(int(i in S) for i in range(4))
            if p == 4
            else (1,) + tuple(int(i in S) for i in range(3))
        )
        x, y = a * b, a * c * d
        settings.setdefault(f"{x}{y}{x | y}", list(S))
        obs = (x, y, x | y)
        if sum(int(i != j) for i, j in zip(obs, (0, 0, 1), strict=True)) == 1:
            pairs.append(list(S))
    assert sorted(settings) == ["000", "011", "101", "111"]
    return {"first": settings, "one_mismatch": len(pairs)}


def private(W, masks):
    out = []
    for x in W:
        who = [
            i for i, clause in enumerate(masks) if any(contains(x, z) for z in clause)
        ]
        assert who
        if len(who) == 1:
            out.append((who[0], x))
    assert len({i for i, _ in out}) == len(masks)
    return dict(sorted(out))


def lower(p):
    W = [state_mask(S) for S in choose(range(2 * p), p)]
    T = [(state_mask(t),) for t in choose(range(2 * p - 1), p - 1)]
    return private(W, T)


def six():
    W = [state_mask(S) for S in choose(range(6), 3)]

    def at(t):
        return state_mask(i for i, x in enumerate(W) if contains(x, state_mask(t)))

    simple = [at([i]) for i in range(6)] + [at(t) for t in choose(range(6), 2)]
    roles = [
        (b, c, d) for b in range(6) for c, d in choose(range(6), 2) if b not in (c, d)
    ]
    unions = [at([b]) | at([c, d]) for b, c, d in roles]
    all_states = (1 << len(W)) - 1

    def upper(obs, root, cap):
        # The root is a required set of states, and has exactly one private
        # counterexample among the chosen witnesses. All others lie inside.
        inside = [i for i in range(20) if root >> i & 1]
        bad = obs + [x ^ all_states for x in obs]
        checked = 0
        for j in range(20):
            if j in inside:
                continue
            for pick in choose(inside, cap):
                word = state_mask((*pick, j))
                covered = 0
                for fail in bad:
                    t = fail & word
                    if t.bit_count() == 1:
                        covered |= t
                assert word != covered
                checked += 1
        return checked

    witness = [0, 37, 27, 12, 11, 10, 2, 1]
    states = []
    for s in range(20):
        bad = [i for i in witness if not unions[i] >> s & 1]
        assert bad
        if len(bad) == 1:
            states.append((bad[0], W[s]))
    assert len(dict(states)) == 8
    return {
        "full_forbidden": [
            upper(simple + unions, r, 10) for r in (simple[0], simple[6], unions[0])
        ],
        "union_forbidden": [
            upper(unions, r, 8) for r in (unions[0], all_states ^ unions[0])
        ],
        "positive_8": [[list(roles[i]), dict(states)[i]] for i in witness],
    }


def rank(vectors, mask=-1):
    pivots = {}
    for v in vectors:
        x = v & mask
        while x:
            j = x.bit_length()
            if j not in pivots:
                pivots[j] = x
                break
            x ^= pivots[j]
    return len(pivots)


def four_graphs():
    pairs = list(choose(range(4), 2))
    graphs = set()
    for word in range(64):
        images = []
        for pi in permutations(range(4)):
            images.append(
                tuple(
                    sorted(
                        tuple(sorted((pi[i], pi[j])))
                        for k, (i, j) in enumerate(pairs)
                        if word >> k & 1
                    )
                )
            )
        graphs.add(min(images))
    assert len(graphs) == 11
    return sorted(graphs)


def eight():
    roles = []
    for T in choose(range(2, 8), 3):
        a = max(T)
        roles.append([a, 0, *sorted(set(T) - {a})])
    roles.append([0, 3, 1, 2])
    clauses = [(state_mask([a, b]), state_mask([a, c, d])) for a, b, c, d in roles]
    states = [state_mask(S) for S in choose(range(8), 4)]
    witnesses = private(states, clauses)
    pairs = [state_mask(e) for e in choose(range(8), 2)]
    triples = [state_mask(e) for e in choose(range(8), 3)]

    def bits(S, family):
        return state_mask(i for i, t in enumerate(family) if contains(S, t))

    W = [(bits(S, pairs), bits(S, triples)) for S in states]
    incident = [
        state_mask(i for i, z in enumerate(triples) if z & t) for t in range(256)
    ]

    def vertices(E):
        v = 0
        while E:
            e = E & -E
            v |= pairs[e.bit_length() - 1]
            E ^= e
        return v

    def trial(E):
        if vertices(E).bit_count() < 5:
            return "few_endpoints"
        eligible = set()
        free = []
        for p, t in W:
            x = p & E
            if not x:
                free.append(t)
            elif x.bit_count() == 1:
                eligible.add(x)
        if len(free) < 13:
            return "few_states"
        r = rank(free)
        if r + min(9, len(eligible)) < 22:
            return "rank"
        best = 0
        for k in range(max(0, 22 - r), min(9, len(eligible)) + 1):
            for P in choose(sorted(eligible), k):
                touch = incident[vertices(E ^ sum(P))]
                best = max(best, k + rank(free, touch))
        assert best <= 21
        return f"touched_{best}"

    cross = [
        [
            sum(1 << pairs.index((1 << i) + (1 << j)) for j in range(4) if z >> j & 1)
            for z in range(16)
        ]
        for i in range(4, 8)
    ]
    totals = Counter()
    for inside in four_graphs():
        base = state_mask(pairs.index(state_mask(e)) for e in inside)
        for word in combinations_with_replacement(range(16), 4):
            E = base
            for i, z in enumerate(word):
                E |= cross[i][z]
            totals[trial(E)] += 1
    assert sum(totals.values()) == 11 * comb(19, 4)
    return {"graph_counts": dict(totals), "negative_21": roles, "witness": witnesses}


def run():
    return {
        "initial": [initial(p) for p in (3, 4)],
        "full": [lower(p) for p in (3, 4)],
        "union_six": six(),
        "union_eight": eight(),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
