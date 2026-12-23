"""Small binary matrix multiplication experiment. Run with Python 3.10+.

The numeric data are the 20 binary schemes in Google DeepMind's
AlphaTensor algorithms/factorizations_f2.npz, packed into integer masks.
Source  https://github.com/google-deepmind/alphatensor/tree/main/algorithms
SHA256  70f09f349d8d2874ef0e0e089459c7320f5aa3eef277df5ffa67f573709db2da
Bit 0 is the first row-major coordinate. Factors have indices ij, jk, ki.
All computations below are over the field of two elements. Run with assertions.
Run python -B -m composition.campaign49 shapes to repeat the three diamonds.

Every scheme is checked against every tensor coefficient. Visits count
integer multiplicities on desired cells before reduction. In three schemes
delete one inner direction and one output-column direction, in either
order. Each pair of masks (x,y) specifies two dual quotient maps with
kernels x,y and dot product one. The final target is independent of order.
The only allowed simplification merges terms agreeing on two factors.
Keep all shortest intermediate multisets. Compare the sets of shortest
final multisets in common coordinates, retaining all ties. No quotient by
further changes of basis. In a witness each order gives three counts,
the surviving terms after its first restriction, the shortest intermediate
length, then the best possible final length. The raw and late counts are
before and after merging when both restrictions are applied up front.
"""

from collections import Counter
from functools import cache
from itertools import combinations, product

from ._hosts import HOSTS


def indices(x):
    while x:
        bit = x & -x
        yield bit.bit_length() - 1
        x ^= bit


@cache
def check(shape, terms):
    a, b, c = shape
    visits = Counter(
        (i, j, k)
        for u, v, w in terms
        for i in indices(u)
        for j in indices(v)
        for k in indices(w)
    )
    cells = {
        (i * b + j, j * c + k, k * a + i)
        for i, j, k in product(range(a), range(b), range(c))
    }
    assert {t for t, n in visits.items() if n % 2} == cells
    return dict(Counter(visits[t] for t in cells))


def parity(x):
    return x.bit_count() % 2


def maps(n, x, y):
    # X kills x, Y kills y. Their surviving coordinates pair by the identity.
    assert parity(x & y)
    pivot = x & -x
    units = [1 << i for i in range(n) if 1 << i != pivot]
    X = [u ^ (pivot if u & x else 0) for u in units]
    Y = [u ^ (x if u & y else 0) for u in units]
    assert all(not parity(u & x) for u in X) and all(not parity(v & y) for v in Y)
    assert all(
        parity(u & v) == int(i == j) for i, u in enumerate(X) for j, v in enumerate(Y)
    )
    return X, Y


def cuts(n):
    return [(x, y) for x, y in product(range(1, 1 << n), repeat=2) if parity(x & y)]


@cache
def restrict(shape, terms, d, xy, full=False):
    X, Y = maps(shape[d], *xy)
    new = list(shape)
    if full:
        X = X + [xy[1]]
        Y = Y + [xy[0]]
    else:
        new[d] -= 1
    width = shape[(d + 1) % 3]
    height = shape[d - 1]
    result = []
    for term in terms:
        a, b = term[d], term[d - 1]
        q = list(term)
        q[d] = sum(
            parity(a & sum(1 << (i * width + j) for i in indices(row)))
            << (u * width + j)
            for u, row in enumerate(X)
            for j in range(width)
        )
        q[d - 1] = sum(
            parity((b >> (i * shape[d])) & row) << (i * len(Y) + j)
            for i in range(height)
            for j, row in enumerate(Y)
        )
        if all(q):
            result.append(tuple(q))
    return tuple(new), tuple(sorted(result))


@cache
def best(terms):
    # Enumerate every shortest multiset reachable by merging terms equal on
    # two factors. Identical terms cancel. No flips or expansions allowed.
    winners = {terms}
    length = len(terms)
    for i, j in combinations(range(len(terms)), 2):
        u, v = terms[i], terms[j]
        changes = [h for h in range(3) if u[h] != v[h]]
        if len(changes) > 1:
            continue
        new = [t for k, t in enumerate(terms) if k not in (i, j)]
        if changes:
            t = list(u)
            t[changes[0]] ^= v[changes[0]]
            new.append(tuple(t))
        for end in best(tuple(sorted(new))):
            if len(end) < length:
                winners.clear()
                length = len(end)
            if len(end) == length:
                winners.add(end)
    return frozenset(winners)


def size(front):
    return len(next(iter(front)))


def early(shape, terms, d, xy):
    outcomes = set()
    for current in best(terms):
        target, t = restrict(shape, current, d, xy)
        outcomes.update(best(t))
    price = min(map(len, outcomes))
    finals = {t for t in outcomes if len(t) == price}
    for t in finals:
        check(target, t)
    return finals


def diamond(shape0, host):
    data = {"visits": check(shape0, host)}
    cuts_b, cuts_c = cuts(shape0[1]), cuts(shape0[2])
    for d, bank in [(1, cuts_b), (2, cuts_c)]:
        records = []
        for xy in bank:
            shape, terms = restrict(shape0, host, d, xy)
            check(shape, terms)
            records.append((len(terms), size(best(terms))))
        data["inner" if d == 1 else "column"] = {
            "count": len(bank),
            "fewest_survivors": min(r for r, _ in records),
            "fewest_after_merging": min(s for _, s in records),
        }
    data["target"] = [shape0[0], shape0[1] - 1, shape0[2] - 1]
    stats = Counter()
    examples = []
    for x, y in product(cuts_b, cuts_c):
        sb, b = restrict(shape0, host, 1, x)
        sc, c = restrict(shape0, host, 2, y)
        target, direct = restrict(sb, b, 2, y)
        assert (target, direct) == restrict(sc, c, 1, x)
        assert target == (shape0[0], shape0[1] - 1, shape0[2] - 1)
        check(target, direct)
        B = early(sb, b, 2, y)
        C = early(sc, c, 1, x)
        p, q = size(B), size(C)
        late = size(best(direct))
        for t in best(direct):
            check(target, t)
        # A merge before projection specializes to a merge, an identity,
        # or a cancellation after projection.
        assert late <= min(p, q)
        stats["cases"] += 1
        stats["different_lengths"] += p != q
        stats["different_sets"] += B != C
        stats["equal_lengths_different_sets"] += p == q and B != C
        stats["disjoint_sets"] += not (B & C)
        stats["different_lengths_coordinate_only"] += p != q and all(
            i == j and i.bit_count() == 1 for i, j in (x, y)
        )
        stats["column_first_misses_11"] += p == 11 and q > 11
        stats["late_beats_both"] += late < min(p, q)
        stats["coordinate_pairs"] += all(
            i == j and i.bit_count() == 1 for i, j in (x, y)
        )
        if p != q:
            examples.append(
                {
                    "inner": x,
                    "column": y,
                    "raw": len(direct),
                    "late": late,
                    "inner_first": [len(b), size(best(b)), p],
                    "column_first": [len(c), size(best(c)), q],
                }
            )
    data.update(statistics=stats, examples=examples)
    return data


def run(times, inputs):
    result = []
    for shape, scheme in HOSTS.items():
        data = dict(products=len(scheme), visits=sorted(check(shape, scheme).items()))
        if shape in {(2, 3, 4), (3, 3, 3), (3, 3, 4)}:
            d = diamond(shape, scheme)
            del d["visits"]
            data.update(d)
        result.append([shape, data])
        check.cache_clear()
        best.cache_clear()
        restrict.cache_clear()
    return result
