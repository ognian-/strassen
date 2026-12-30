"""Read the XLIX restricted witnesses, no external packages or file writes."""

import json
import sys
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path


def terminals(state):
    """Fixed coordinates. A terminal is a sorted multiset, not a path."""
    result = set()
    for i, j in combinations(range(len(state)), 2):
        x, y = state[i], state[j]
        if sum(a != b for a, b in zip(x, y)) > 1:
            continue
        child = list(state)
        child.pop(j)
        child.pop(i)
        if x != y:
            child.append(tuple(a if a == b else a ^ b for a, b in zip(x, y)))
        result.update(terminals(tuple(sorted(child))))
    return result or {state}


def rows(state, out=None):
    def bits(a):
        return [j for j in range(a.bit_length()) if (a >> j) & 1]

    return [
        frozenset(product(*(bits(a) for i, a in enumerate(term) if i != out)))
        for term in state
    ]


def span(vectors):
    seen = {frozenset()}
    for v in vectors:
        seen |= {x ^ v for x in seen}
    return seen


def rank_one(row):
    # The binary support of a nonzero pure two-way tensor is a rectangle.
    return bool(row) and len(row) == len({i for i, _ in row}) * len({j for _, j in row})


def main(repo):
    raw = (repo / "artifacts/campaign49/obstructions.json").read_bytes()
    assert (
        sha256(raw).hexdigest()
        == "267215a7516198a5e307e6b4f6bdab01f97a93ae8060087a85dd717bd78774c3"
    )
    counts, signatures, sizes = Counter(), Counter(), Counter()
    failures = {s: [] for s in "ABC"}
    for index, (_, record) in enumerate(json.loads(raw), 1):
        start = tuple(sorted(map(tuple, record[-1])))
        sizes[len(start)] += 1
        opt, old = sorted(terminals(start), key=len)
        assert [len(old), len(opt)] == record[5] == [3, 2]
        total = rows(opt)[0] ^ rows(opt)[1]
        for state in (start, old):
            test = frozenset()
            for v in rows(state):
                test ^= v
            assert test == total
        sig = []
        for label, out in (("ABC", None), ("A", 0), ("B", 1), ("C", 2)):
            installed, wanted = rows(old, out), rows(opt, out)
            s, t = span(installed), span(wanted)
            ok = t <= s
            counts[label, len(s).bit_length() - 1, ok] += 1
            assert len(t) == 4 and len(s) in (4, 8)
            if out is None:
                assert s & t == {frozenset(), total}
                continue
            sig.append((len(s).bit_length() - 1, ok))
            assert ok == (len({x[out] for x in opt}) == 2)
            assert ok == (len({x[out] for x in old}) > 1)
            if not ok:
                failures[label].append(index)
                assert s & t == {frozenset(), wanted[0] ^ wanted[1]}
                assert t <= span(installed + [wanted[0]])
                assert {r for r in s if rank_one(r)} == set(installed)
                assert (
                    wanted[0] ^ wanted[1] == installed[0] ^ installed[1] ^ installed[2]
                )
                assert len(s) == 8
        signatures[tuple(sig)] += 1
        if index == 1:
            for state, expected in ((old, [0, 0, 0]), (opt, [1, 1])):
                assert [
                    ((x & 5).bit_count() & (z & 35).bit_count() & 1)
                    for x, _, z in state
                ] == expected
            print("first case", old, "->", opt)
    assert sizes == {4: 26, 5: 2}
    for label in ("ABC", "A", "B", "C"):
        print(
            label,
            "equal, strict inclusion, fail:",
            [counts[label, d, ok] for d, ok in [(2, True), (3, True), (3, False)]],
        )
    print("failed cases by output", failures)
    print(
        "all three orientations pass:",
        sum(n for sig, n in signatures.items() if all(ok for _, ok in sig)),
    )


if __name__ == "__main__":
    main(
        Path(sys.argv[1]).expanduser()
        if sys.argv[1:]
        else Path(__file__).resolve().parents[3]
    )
