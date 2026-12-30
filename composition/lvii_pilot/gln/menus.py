"""Distinguish local lists from whole characters, preserving multiplicities.

For global lists we use independent regular permutation modules of tags,
one for each row and slot. The proof of availability and the justification
of cofinite observation are separate from these finite computations.
"""

from collections import Counter
from itertools import product
from math import factorial, prod

from sympy import isprime, nextprime

from .global_sample import classify, decode, read


def cells(d, ranks, lists, order):
    assert [len(v) for v in lists] == [d * a for a in ranks]
    return {
        label: sorted(
            sum(row) % order
            for row in product(
                *(v[i * a : (i + 1) * a] for i, v, a in zip(label, lists, ranks))
            )
        )
        for label in product(range(d), repeat=len(ranks))
    }


def local(d, ranks, s):
    m = d * sum(ranks) - len(ranks)
    size = 1 + s * m
    minors = factorial(m) // prod(factorial(d * a - 1) for a in ranks)
    base = 1 + (d ** len(ranks) - 1) * minors
    order = base**size
    code = {
        u: sum(x * d**i for i, x in enumerate(u))
        for u in product(range(d), repeat=len(ranks))
    }
    assert sorted(code.values()) == list(range(d ** len(ranks)))
    rows = [{u: q * base**i for u, q in code.items()} for i in range(size)]
    failed = []
    recovered = 0
    for f in range(s):
        block = list(range(f * m, (f + 1) * m))
        it = iter(block)
        lists = [
            [0] + [(-(base ** next(it))) % order for _ in range(d * a - 1)]
            for a in ranks
        ]
        data = cells(d, ranks, lists, order)
        initial = sorted(sum(row) % order for row in product(*lists))
        assert initial == read(data, dict.fromkeys(data, 0), order)
        bad = [i for i, row in enumerate(rows) if classify(initial, row, order) is None]
        assert bad == block
        failed.append(bad)
        final = rows[-1]
        answer = decode(
            classify(initial, final, order), read(data, final, order), order
        )
        assert all(answer[final[u]] == xs for u, xs in data.items())
        recovered += len(data)
    return {
        "d": d,
        "ranks": ranks,
        "fibres": s,
        "options": size,
        "base": base,
        "order_bits": order.bit_length(),
        "failures": failed,
        "recovered_cells": recovered,
    }


def power_reading(rows, r, q):
    """Recover a single leading coefficient at every nontrivial frequency.

    Read the powers of the same installed tag. Invert the Fourier transform
    over a prime field in which q-th roots split. Multiplicity is below p.
    """
    assert len(rows) == r + 1 and all(len(row) < q for row in rows)
    p = q + 1
    while not isprime(p):
        p += q
    h = 2
    while pow(h, (p - 1) // q, p) == 1:
        h += 1
    w = pow(h, (p - 1) // q, p)
    assert w != 1 and pow(w, q, p) == 1
    assert len(rows[0]) > 0
    # Zero frequency comes from the disclosed ranks in the caller.
    moments = [0]
    for k in range(1, q):
        nodes = [pow(w, i * k, p) for i in range(r + 1)]
        assert len(set(nodes)) == r + 1
        a = 0
        for z, row in zip(nodes, rows):
            den = prod(z - y for y in nodes if y != z)
            a += pow(den, -1, p) * sum(pow(w, k * x, p) for x in row)
        moments.append(a % p)
    return p, w, moments


def fixed(d, ranks):
    r = len(ranks)
    q = int(nextprime(d**r * prod(ranks)))
    lists = [
        [(2 * i + j * j + i * j) % q for j in range(a * d)] for i, a in enumerate(ranks)
    ]
    target = tuple((j + 1) % d for j in range(r))
    data = cells(d, ranks, lists, q)
    rows = [
        read(data, {u: i * sum(x == y for x, y in zip(u, target)) for u in data}, q)
        for i in range(r + 1)
    ]
    p, w, moments = power_reading(rows, r, q)
    moments[0] = prod(ranks)
    count = [
        sum(z * pow(w, -k * j, p) for k, z in enumerate(moments)) * pow(q, -1, p) % p
        for j in range(q)
    ]
    assert [j for j, n in enumerate(count) for _ in range(n)] == data[target]
    # Defeat r fixed rows. Every local list here is realized by root of unity labels.
    order = d * q
    mark = [
        [
            [((i + 1) * (v + 2) * (j + 3) + v * v) % order for v in range(d)]
            for j in range(r)
        ]
        for i in range(r)
    ]
    x = [
        [(q * v - mark[j][j][v]) % order for v in range(d) for _ in range(a)]
        for j, a in enumerate(ranks)
    ]
    y = [x0[:] for x0 in x]
    y[-1] = [(z + q) % order for z in y[-1]]
    before, after = (cells(d, ranks, t, order) for t in (x, y))
    assert all(before[u] != after[u] for u in before)
    for row in mark:
        phase = {u: sum(slot[v] for slot, v in zip(row, u)) for u in before}
        assert read(before, phase, order) == read(after, phase, order)
    return {
        "d": d,
        "ranks": ranks,
        "target": target,
        "phase_order": q,
        "field": p,
        "recovered": data[target],
        "rows": r + 1,
        "failed_rows": r,
        "changed_cells": len(before),
    }


def table(group):
    if isinstance(group, int):
        return [[(a + b) % group for b in range(group)] for a in range(group)]
    assert group in {"Q8", "D8"}
    return [
        [
            (a + (-1) ** b * c + (2 * b * f if group == "Q8" else 0)) % 4
            + 4 * ((b + f) % 2)
            for f, c in product(range(2), range(4))
        ]
        for b, a in product(range(2), range(4))
    ]


def whole(group, ranks):
    # A tag (l,j,g) is the conjugate by g of probe j in row l. A character
    # here is a sorted tuple of tags with duplicates. All exponents ≤2, so
    # this embeds without wrap in a direct sum of regular F5-modules.
    law = table(group)
    d = len(law)
    assert all(
        law[law[i][j]][k] == law[i][law[j][k]]
        for i, j, k in product(range(d), repeat=3)
    )
    r = len(ranks)
    labels = list(product(range(d), repeat=r))
    slots = [[sum(ranks[:j]) + i for i in range(a)] for j, a in enumerate(ranks)]
    data = {
        u: [
            tuple((l, j, g) for j, (l, g) in enumerate(zip(letters, u)))
            for letters in product(*slots)
        ]
        for u in labels
    }
    first = [x for xs in data.values() for x in xs]
    assert len(first) == d**r * prod(ranks)
    failed = []
    for l in range(1 + sum(ranks)):
        tagged = {u: tuple((l, j, g) for j, g in enumerate(u)) for u in labels}
        inverse = {}
        conflict = False
        for u, c in tagged.items():
            for x in first:
                key = tuple(sorted(c + x))
                if key in inverse:
                    assert inverse[key] != u
                    conflict = True
                    break
                inverse[key] = u
            if conflict:
                break
        if conflict:
            # Even the all-identity translate has a rival.
            j = next(j for j, xs in enumerate(slots) if l in xs)
            desired = (0,) * r
            rival = tuple(int(i == j) for i in range(r))
            choice = tuple(l if i == j else xs[0] for i, xs in enumerate(slots))

            def witness(u, choice=choice):
                return tuple((v, i, g) for i, (v, g) in enumerate(zip(choice, u)))

            assert witness(rival) in data[rival] and witness(desired) in data[desired]
            assert sorted(witness(rival) + tagged[desired]) == sorted(
                witness(desired) + tagged[rival]
            )
            failed.append(l)
            continue
        assert l == sum(ranks)
        marked = Counter(tuple(sorted(tagged[u] + x)) for u in labels for x in data[u])
        recovered = {u: Counter() for u in labels}
        for z, n in marked.items():
            u = inverse[z]
            x = list(z)
            for tag in tagged[u]:
                x.remove(tag)
            recovered[u][tuple(x)] += n
        assert recovered == {u: Counter(xs) for u, xs in data.items()}
    assert failed == list(range(sum(ranks)))
    return {
        "group": group,
        "ranks": ranks,
        "order": d,
        "global_options": 1 + len(failed),
        "local_options": 1 + d * sum(ranks) - r,
        "failures": failed,
        "recovered_cells": len(data),
        "total_entries": len(first),
    }


def run():
    return {
        "finite_options": [
            local(d, a, s)
            for d, a, s in [
                (2, [2, 2], 1),
                (3, [1, 2, 1], 2),
                (2, [1, 1, 1, 2], 3),
                (3, [2], 2),
            ]
        ],
        "finite_fixed": [
            fixed(d, a)
            for d, a in [(3, [2]), (2, [2, 2]), (3, [1, 2, 1]), (2, [1, 1, 1, 2])]
        ],
        "regular_tags": [
            whole(g, a)
            for g, a in [
                (2, [2, 2]),
                (3, [1, 2, 1]),
                (3, [2]),
                ("D8", [1, 2]),
                ("Q8", [2, 1]),
            ]
        ],
    }
