"""Fitting capacities and contacts of the four-weight pencil."""

import argparse
import json
from collections import Counter
from functools import cache
from itertools import combinations as choose
from itertools import permutations, product
from math import comb, factorial, gcd, prod
from pathlib import Path

from .rings import reduced, sub


def read(x, keep, name):
    hi = 99
    v = tuple(t if (1 << j) & keep else hi for j, t in enumerate(x))
    if name == "blind":
        return tuple(sorted(v)[:3])
    if name == "labels":
        return tuple(map(min, choose(v, 2)))
    if name == "xor":
        a, b, c, d = v
        return (
            min(v),
            max(min(a, b), min(c, d)),
            max(min(a, c), min(b, d)),
            max(min(a, d), min(b, c)),
        )
    raise ValueError(name)


def contact(name, q, total=False):
    words = list(product(range(q), repeat=4))

    def groups(keep, W):
        d = {}
        for i in W:
            d.setdefault(
                (
                    read(words[i], keep, name),
                    tuple(sorted(words[i])) if total else None,
                ),
                [],
            ).append(i)
        return d.values()

    records = []
    for group in groups(15, range(len(words))):
        if len(group) <= 1:
            continue
        for i, j in choose(group, 2):
            mask = sum(
                1 << k
                for k in range(1, 15)
                if read(words[i], k, name) != read(words[j], k, name)
            )
            records.append(mask)

    @cache
    def adaptive(imm, depth):
        if len(imm) < 2:
            return True
        if not depth:
            return False
        for a in range(1, 15):
            branches = list(groups(a, imm))
            if len(branches) == 1:
                continue
            if all(
                adaptive(tuple(h), depth - 1)
                for h in sorted(branches, key=len, reverse=True)
            ):
                return True
        return False

    d = next(
        k
        for k in range(1, 5)
        if all(adaptive(tuple(g), k) for g in groups(15, range(len(words))))
    )
    edges = sorted(set(records))
    r = []
    for t in (1, 2):

        def plans(t=t):
            from itertools import combinations_with_replacement

            for k in range(1, 9):
                for cols in combinations_with_replacement(range(1, 15), k):
                    if all(sum((h >> a) & 1 for a in cols) >= t for h in edges):
                        yield cols

        r.append(next(plans()))
    return [d, len(edges), r]


def capacity(k, e):
    return all(
        sum(e[i] for i in range(4) if j >> i & 1)
        >= comb(j.bit_count(), 2) + (j == 15) + 1 - k
        for j in range(16)
    )


def product_terms(d):
    # All choices of d cyclic summands, with one endpoint assigned in each.
    return Counter(
        tuple(w.count(i) for i in range(4))
        for slots in choose([*choose(range(4), 2), tuple(range(4))], d)
        for w in product(*slots)
    )


def linear_quotients(terms):
    q = Counter()
    for j, w in enumerate(terms):
        col = {
            tuple(max(z - t, 0) for z, t in zip(u, w, strict=True)) for u in terms[:j]
        }
        variables = {x.index(1) for x in col if sum(x) == 1}
        assert all(any(v[i] > 0 for i in variables) for v in col)
        for k in range(len(variables) + 1):
            for ix in choose(sorted(variables), k):
                q[k + 1, tuple(z + int(i in ix) for i, z in enumerate(w))] += 1
    return q


def upper_koszul(k, d):
    # For B/I at positive homological degree j use homology j-1 of I.
    out = Counter()
    for e in product(range(5), repeat=4):
        h = sum(e) - d
        if not (0 <= h <= 3) or not capacity(k, e):
            continue
        active = sum(1 << j for j, z in enumerate(e) if z)
        F = tuple(
            t
            for t in sub(active)
            if capacity(k, tuple(z - ((t >> j) & 1) for j, z in enumerate(e)))
        )
        for j, r in reduced(F):
            out[j + 1, e] += r
    return out


def loci(k):
    d = 8 - k
    terms = product_terms(d)
    assert set(terms) == {
        e for e in product(range(d + 1), repeat=4) if sum(e) == d and capacity(k, e)
    }
    q = linear_quotients(sorted(terms, reverse=True))
    assert q == upper_koszul(k, d)
    ranks = [1] + [sum(r for (j, _), r in q.items() if j == i) for i in range(1, 5)]
    pol = {e: t * prod(factorial(i) for i in e) for e, t in terms.items()}
    mult = [["".join(map(str, e)), terms[e], pol[e]] for e in sorted(terms)]
    return {
        "ranks": ranks,
        "price": [gcd(*terms.values()), gcd(*pol.values())],
        "marked": mult,
        "degrees": [[i, *e, r] for (i, e), r in sorted(q.items())],
    }


def embedded(k):
    lengths = []
    for r in range(2, 5):
        d = max(comb(r, 2) + (r == 4) + 1 - k, 0)
        # Exponents allowed on every proper stratum, but obstructed here.
        w = [
            e
            for e in product(range(d), repeat=r)
            if sum(e) < d
            and all(
                sum(e[i] for i in J) >= 1 + comb(len(J), 2) - k
                for d0 in range(2, r)
                for J in choose(range(r), d0)
            )
        ]
        lengths.append(len(w))
    return lengths


def chamber(k):
    supports = product_terms(8 - k)
    degenerate = 0
    switches = Counter()
    for word in permutations(range(4)):
        x = [word.index(i) + 1 for i in range(4)]
        val = {e: sum(i * j for i, j in zip(e, x, strict=True)) for e in supports}
        point = max(val, key=val.get)
        assert list(val.values()).count(val[point]) == 1
        for i in range(3):
            y = list(word)
            j, l = word[i : i + 2]
            y[i], y[i + 1] = l, j
            new = tuple(
                point[j] if u == l else point[l] if u == j else point[u]
                for u in range(4)
            )
            assert new in supports
            mid = [word.index(u) + y.index(u) for u in range(4)]
            on = {e: sum(t * r for t, r in zip(e, mid, strict=True)) for e in supports}
            face = {e for e in on if on[e] == max(on.values())}
            assert point in face and new in face
            assert len(face) == 1 + abs(point[j] - point[l])
            switches[len(face) - 1] += 1
            if point == new:
                degenerate += 1
    return [sorted(point, reverse=True), degenerate, sorted(switches.items())]


def blades():
    import numpy as np

    from .pencil import table

    K = table()[4:]
    I = np.eye(8, dtype=np.int64)
    omega = K[0] @ K[1] @ K[2] @ K[3]
    assert np.array_equal(omega, np.diag([1] * 4 + [-1] * 4))
    for perm in permutations(range(4)):
        i, j, k, l = perm
        parity = (-1) ** sum(a > b for a, b in choose(perm, 2))
        assert np.array_equal(K[i] @ K[j] @ K[k] @ K[l], parity * omega)
        assert np.array_equal((K[i] @ K[j]) @ omega, -parity * (K[k] @ K[l]))
        # A bare Clifford lift has a nonzero commutator.
        assert np.array_equal(K[i] @ K[j] - K[j] @ K[i], 2 * K[i] @ K[j])
        assert np.array_equal(K[i] @ K[j] @ K[i] @ K[j], -I)
        F = np.kron(K[i], K[i])
        G = np.kron(K[j], K[j])
        assert np.array_equal(F @ G, G @ F)
    return 24


def collide():
    def pole(x):
        return (sum(x), prod(j**j for j in x))

    s, t = (1, 1, 8, 9), (1, 3, 3, 12)
    assert pole(s) == pole(t)
    for name in ["blind", "xor", "labels"]:
        assert read(s, 15, name) != read(t, 15, name)
    a, b = (1, 2, 3, 4), (1, 2, 3, 9)
    for name in ["blind", "xor", "labels"]:
        assert read(a, 15, name) == read(b, 15, name)
    assert pole(a) != pole(b)
    return [pole(s), pole(a), pole(b)]


def run():
    return {
        "strata": [[loci(k), embedded(k), chamber(k)] for k in range(1, 8)],
        "contacts": {
            n: [[contact(n, q, f) for q in range(2, 5)] for f in [False, True]]
            for n in ["labels", "blind", "xor"]
        },
        "orientation": blades(),
        "poles": collide(),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    args.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
