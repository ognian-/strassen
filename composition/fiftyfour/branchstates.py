"""Literal image equality before and after inserting a public point."""

from collections import Counter, defaultdict
from itertools import permutations, product
from math import perm

from ..liv_pilot.branches import image, reduce_rows, signature, tree
from ._insertions import equal_price, future


def literal(q, N, a):
    return b"".join(bytes(t) for t in image(q, N, a))


def panels(q, N, A, Z):
    # All choices of the remaining n-2 labelled branches with their
    # prescribed full contact matrix. Here only the leading digits vary.
    rows = defaultdict(list)
    r = 1
    n = len(A) + 2
    for v, w in product(permutations(A), product(range(q ** (N - 2)), repeat=n - 2)):
        a = (0, q, *(q * (j + q * k) for j, k in zip(v, w)))
        row = [literal(q, N, a)]
        row.extend(literal(q, N, (*a, z)) for z in Z)
        if len(Z) > 1:
            row.append(literal(q, N, (*a, *Z)))
        rows[tuple(row)].append(a)
    results = []

    def group(indices, expected):
        counts = Counter()
        for row, v in rows.items():
            counts[tuple(row[i] for i in indices)] += len(v)
        assert len(counts) == expected["states"] and set(counts.values()) == {
            expected["block"]
        }
        return [len(counts), next(iter(counts.values()))]

    for h, s, indices in [(0, 0, [0]), (1, 1, [1])] + (
        []
        if len(Z) == 1
        else [(len(Z), 1, range(1, len(Z) + 1)), (len(Z), len(Z), [-1])]
    ):
        results.append(group(indices, equal_price(q, N, r, n, n - 2, h, s)))

    # Necessity via the identity polynomial at one of the two old tuples.
    def witness(before, after):
        seen = {}
        for row, v in rows.items():
            key = tuple(row[i] for i in before)
            if key in seen and row[after] != seen[key][0]:
                a = v[0]
                b = seen[key][1]
                extra = Z if after == -1 else (Z[after - 1],)
                A = image(q, N, (*a, *extra))
                B = image(q, N, (*b, *extra))
                y = tuple(t // q**k % q for t in (*a, *extra) for k in range(N))
                assert reduce_rows([*A, y], q) == A and reduce_rows([*B, y], q) != B
                return [a, b, extra]
            seen[key] = (row[after], v[0])

    examples = [witness([0], 1)]
    if len(Z) > 1:
        examples.extend([witness([1], 2), witness(range(1, 1 + len(Z)), -1)])
    return {
        "q": q,
        "N": N,
        "A": A,
        "Z": Z,
        "partitions": results,
        "witnesses": examples,
    }


def nonuniform(q, N, d, Z):
    # No assumption of equal contact, except one closed residue class
    # and two distinguished anchors. Group by all supplied contacts.
    fixed = (0, q)
    groups = defaultdict(Counter)
    first = {}
    for v in permutations([x for x in range(0, q**N, q) if x not in (*fixed, *Z)], d):
        a = (*fixed, *v)
        key = signature(tree(q, N, (*a, *Z)))
        first.setdefault(key, a)
        row = tuple(literal(q, N, (*a, z)) for z in Z)
        groups[key][row] += 1
    sizes = Counter()
    for key, counts in groups.items():
        p = future(first[key], Z, q, N)
        assert len(counts) == p["states"] and set(counts.values()) == {p["block"]}
        assert sum(counts.values()) == p["histories"]
        assert {len(set(row)) for row in counts} == {p["addresses"]}
        sizes[p["states"], p["block"], p["addresses"]] += 1
    return {
        "q": q,
        "N": N,
        "d": d,
        "Z": Z,
        "trees": len(groups),
        "histories": sum(sum(c.values()) for c in groups.values()),
        "prices": sorted(sizes.items()),
    }


def run(times, inputs):
    # q=5 has three possible missing leading digits. The three
    # disjoint cohorts together give the 3,750 normalized controls.
    base = [
        panels(5, 4, tuple(k for k in range(2, 5) if k != z), (5 * z,))
        for z in range(2, 5)
    ]
    assert sum(x["partitions"][0][0] for x in base) == 30
    later = [panels(7, N, (2, 3), (28, 35)) for N in (2, 3, 4)]
    cases = [
        nonuniform(*v)
        for v in (
            (2, 4, 2, (4, 6)),
            (2, 5, 3, (4, 6, 12)),
            (3, 4, 2, (6, 12, 15)),
            (3, 4, 3, (6, 15)),
            (5, 3, 2, (10, 15, 20)),
        )
    ]
    for p in cases:
        assert p["histories"] == perm(p["q"] ** (p["N"] - 1) - 2 - len(p["Z"]), p["d"])
    return {"five": base, "seven": later, "unequal": cases}
