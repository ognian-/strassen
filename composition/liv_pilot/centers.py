"""Count on complete parity cylinders and on S32's four named tips."""

from collections import Counter
from itertools import combinations, product
from math import comb


def timeline(x, h):
    states = [x]
    ordinary = [x]
    steps = []
    for _ in range(h):
        bit = x % 2
        steps.append(bit)
        if bit:
            x = 3 * x + 1
            ordinary.append(x)
        x //= 2
        ordinary.append(x)
        states.append(x)
    return {"word": "".join(map(str, steps)), "states": states, "ordinary": ordinary}


def affine(w):
    b = 0
    for i, c in enumerate(w):
        if c == "1":
            b = 3 * b + 2**i
    return len(w), w.count("1"), b


def join(a, b):
    h, j, c = a
    m, k, d = b
    return h + m, j + k, 3**k * c + 2**h * d


def decode(h, j, b):
    seq = ["0"] * h
    for k in reversed(range(j)):
        i = (b & -b).bit_length() - 1
        assert 0 <= i < h and seq[i] == "0"
        seq[i] = "1"
        b -= 3**k * 2**i
    assert b == 0
    return "".join(seq)


def splits(rows):
    out = []
    for t in range(1, len(rows[0]["word"])):
        left = {a["word"][:t] for a in rows}
        right = {a["word"][t:] for a in rows}
        assert len(rows) == len(left) * len(right) == len({a["word"] for a in rows})
        maximum = max(a["states"][t] for a in rows)
        widths = [(len(v) - 1).bit_length() for v in (left, right)]
        out.append(
            {
                "t": t,
                "classes": [len(left), len(right)],
                "width": max(widths),
                "max_state": maximum,
                "bits": maximum.bit_length(),
                "joint": sum(widths) + maximum.bit_length(),
            }
        )
    return out


def collatz():
    first = None
    for h in range(1, 13):
        seen = {}
        totals = Counter()
        names = set()
        for start in range(1, 2**h + 1):
            row = timeline(start, h)
            w = row["word"]
            assert w not in names
            names.add(w)
            _, j, b = affine(w)
            assert decode(h, j, b) == w and 2**h * row["states"][-1] == 3**j * start + b
            assert len(row["ordinary"]) == h + j + 1
            assert all(
                join(affine(w[:k]), affine(w[k:])) == (h, j, b) for k in range(h + 1)
            )
            if b in seen and first is None:
                first = {"h": h, "offset": b, "inputs": sorted([seen[b], (w, start)])}
            seen[b] = w, start
            totals[j] += 1
        assert all(totals[i] == comb(h, i) for i in range(h + 1))
    population = [timeline(x, 4) for x in range(1, 17)]
    selected = [v for v in population if v["states"][0] % 4 == 2]
    # The named event 'first h=3 bits are 000' is impossible on [1,7].
    # Each pair of its individual requirements has a physical witness.
    zero = [timeline(x, 3)["word"] for x in range(1, 8)]
    assert "000" not in zero and len(set(zero)) == 7
    return {
        "full": splits(population),
        "restricted": splits(selected),
        "rows": selected,
        "missing": "000",
        "deletion_witnesses": [1 + zero.index(w) for w in ("100", "010", "001")],
        "first_offset_collision": first,
    }


def named_trees(labels):
    """Root at the ancestor edge. Put the least name in the first child."""
    if len(labels) == 1:
        yield labels[0]
        return
    for r in range(len(labels) - 1):
        for rest in combinations(labels[1:], r):
            left = (labels[0],) + rest
            right = tuple(i for i in labels if i not in left)
            for x in named_trees(left):
                for y in named_trees(right):
                    yield x, y


def score(tree, word):
    """Four possible parent states. Charge the edge from the exterior too."""
    if isinstance(tree, int):
        return [int(i != word[tree]) for i in range(4)]
    a, b = (score(t, word) for t in tree)
    return [
        min(x + y + (i != j) for j, (x, y) in enumerate(zip(a, b))) for i in range(4)
    ]


def four_tips():
    trees = list(named_trees(tuple(range(4))))
    assert len(set(trees)) == len(trees) == 15
    columns = {}
    names = set(range(15))
    compatible = {}
    for w in product(range(4), repeat=4):
        if any(c > 1 + max((0,) + w[:i]) for i, c in enumerate(w)):
            continue
        prices = [score(t, w)[0] for t in trees]
        if min(prices) == max(prices):
            continue
        columns[w] = prices
        compatible[w] = {i for i in names if prices[i] == min(prices)}
    bad = Counter()
    for a, b, c in combinations(columns, 3):
        A, B, C = (compatible[k] for k in (a, b, c))
        if A & B and B & C and C & A and not A & B & C:
            failures = [names - g for g in (A, B, C)]
            signed = (
                len(names)
                - sum(map(len, failures))
                + sum(len(g & h) for g, h in combinations(failures, 2))
                - len(set.intersection(*failures))
            )
            prices = [sum(row) for row in zip(columns[a], columns[b], columns[c])]
            floor = sum(min(columns[q]) for q in (a, b, c))
            assert signed == 0 and min(prices) == floor + 1
            bad[sum(max(v) == 1 for v in (a, b, c))] += 1
    fixture = ((0, 0, 1, 1), (0, 1, 1, 2), (1, 0, 2, 1))
    A, B, C = (compatible[k] for k in fixture)
    assert not A & B & C and all(len(g) == 1 for g in (B & C, A & C, A & B))
    values = [sum(row) for row in zip(*(columns[k] for k in fixture))]
    ties = [trees[i] for i, v in enumerate(values) if v == min(values)]
    return {
        "columns": len(columns),
        "triples": comb(len(columns), 3),
        "failures_by_binary": bad,
        "fixture": fixture,
        "floors": [min(columns[k]) for k in fixture],
        "opt": min(values),
        "names": ties,
        "deletions": [trees[min(g)] for g in (B & C, A & C, A & B)],
    }


def run():
    return {"s32": four_tips(), "collatz": collatz()}
