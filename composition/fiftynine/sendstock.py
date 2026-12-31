"""One shelf choice after errors. Counts of reduced sign systems."""

import json
from collections import Counter
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

REQUIRES = ("shelves",)


def stars():
    # Up to complement, only 16 column types. A positive row sum
    # means more matches than disagreements with the proposed centre.
    with TemporaryDirectory() as d:
        path = Path(d) / "sign"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).with_name("_sender.cpp"),
                "-o",
                path,
            ]
        )
        scores = list(map(int, check_output([path]).split()))
    assert len(scores) == 65536 and min(scores) == -2
    bad = {m for m, x in enumerate(scores) if x < -1}
    counts = []
    for _ in range(3):
        counts.append(sorted(Counter(m.bit_count() for m in bad).items()))
        if len(counts) < 3:
            bad = {
                m
                for m in range(1, 65536)
                if all(m ^ (1 << j) in bad for j in range(16) if m >> j & 1)
            }
    assert len(bad) == 5
    types = []
    for mask in sorted(bad):
        # If an extra type of even positive multiplicity occurs, removing
        # one of those columns and any odd type must also be bad.
        S = [i for i in range(16) if mask >> i & 1]
        assert len(S) == 4
        pairs = [min(t, 31 - t, key=int.bit_count) for t in S]
        c = 31
        for t in pairs:
            assert t.bit_count() == 2
            c &= t
        assert c.bit_count() == 1
        extra = [
            k
            for k in range(16)
            if k not in S and all(scores[mask ^ (1 << k) ^ (1 << i)] == -2 for i in S)
        ]
        assert extra == [min(c, 31 - c)]
        # Delete two distinct odd columns and retain two extra copies.
        # All other equal pairs can cancel.
        for a, b in combinations(pairs, 2):
            assert (
                min(
                    2 * (1 - 2 * (c >> j & 1))
                    - (1 - 2 * (a >> j & 1))
                    - (1 - 2 * (b >> j & 1))
                    for j in range(5)
                )
                >= 0
            )
        types.append([S, c.bit_length() - 1, extra])
    return {
        "margins": sorted(Counter(scores).items()),
        "deletions": counts,
        "stars": types,
    }


def run(times, inputs):
    S = json.loads((inputs / "shelves.json").read_text())["optimal"]
    B = [{j for j, *_ in q} for _, q in S]
    packs = []
    for k in (2, 3, 4, 5):
        sets = [
            I
            for I in combinations(range(len(S)), k)
            if all(B[i].isdisjoint(B[j]) for i, j in combinations(I, 2))
        ]
        counts = Counter(len(set.union(*(set(S[j][0]) for j in I))) for I in sets)
        packs.append([k, len(sets), sorted(counts.items()), sets if k >= 4 else []])
    # Three conflicting quintuples. Swapping the fifth client forces the same word.
    common = [10, 76, 201, 1047]
    swap = [1180, 137]
    triples = [[*common, j] for j in swap] + [[1032, 343, 423, *swap]]
    hits = []
    for names in triples:
        cut = [[i for i, j in enumerate(names) if j in b] for b in B]
        assert all(cut)
        hits.append([names, cut])
    return {"disjoint": packs, "hits": hits, **stars()}
