"""Smallest report alphabet beating three clean names on the FIRST list."""

import argparse
import json
from itertools import combinations as choose
from itertools import combinations_with_replacement
from pathlib import Path

from .lagstock import ARCHIVE
from .lagwarning import groups


def test_reports(stock):
    offers = {
        i: s | ((s << 72) if i.bit_count() == 4 else 0)
        for i, s in enumerate(stock[:63])
        if s
    }
    rights = groups(
        [sum(1 << j for j, s in offers.items() if s >> i & 1) for i in range(144)]
    )
    with_singleton = max((s | v).bit_count() for v in rights for s in offers.values())
    candidates = []
    tested = 0
    for names in combinations_with_replacement(offers, 5):
        once = twice = 0
        for i in names:
            twice |= once & offers[i]
            once |= offers[i]
        if twice.bit_count() > 50:
            candidates.append(names)
        tested += 1
    assert len(candidates) == 1
    names = candidates[0]
    edges = list(choose(range(5), 2))
    hits = [0]
    for g in range(1, 1024):
        b = g & -g
        i, j = edges[b.bit_length() - 1]
        hits.append(hits[g ^ b] | (offers[names[i]] & offers[names[j]]))
    needed = []
    for target in (51, 52, 53):
        good = {i for i, v in enumerate(hits) if v.bit_count() >= target}
        minimal = sorted(
            i
            for i in good
            if not any((i ^ (1 << j)) in good for j in range(10) if i >> j & 1)
        )
        needed.append([target, minimal])
    return {
        "one_clean": with_singleton,
        "assignments": tested,
        "menus": names,
        "minimal": needed,
        "pair_loss": [
            [names[a], names[b], (hits[-1] ^ hits[1023 ^ (1 << j)]).bit_count()]
            for j, (a, b) in enumerate(edges)
        ],
    }


def powers():
    # The five joint responses are pairwise disjoint two-by-two rectangles.
    # Label the five omissions cyclically, using a Hamiltonian cycle after
    # excluding the disjoint pairs (0,3) and (1,2).
    order = [0, 1, 3, 2, 4]
    edges = [[order[j], order[(j + 1) % 5]] for j in range(5)]
    empty = [5]
    mixed = [(edges[i], edges[2 * i % 5]) for i in range(5)]
    ones = [
        (empty, empty),
        *[(empty, edges[i]) for i in (0, 2)],
        *[(edges[i], empty) for i in (0, 2)],
    ]
    code = ones + mixed
    assert all(
        not set(a) & set(c) or not set(b) & set(d) for (a, b), (c, d) in choose(code, 2)
    )
    return code


def run():
    data = json.loads((ARCHIVE / "campaign60/upgrade.json").read_text())
    row = data["first"]["reserve"]["served_masks"]
    return {"report": test_reports(row), "twice": powers()}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
