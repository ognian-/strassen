"""CM correspondences with a common installation and a marked loop."""

from collections import Counter
from itertools import combinations, permutations, product
from math import gcd
from time import perf_counter

import numpy as np

from ..liv_pilot.cm import basis, pairing, probe


def reduced(x, y, p):
    return sum(
        ((x >> j & 1) << (2 * j)) + ((y >> j & 1) << (2 * j + 1)) for j in range(p)
    )


def act(pi, b, x):
    return b ^ sum(((x >> i) & 1) << z for i, z in enumerate(pi))


def candidates(p, target=0):
    """Graph y=pi x+b, b a bit-vector on the second half of the bipartition."""
    z = basis(p)[target]
    for pi in permutations(range(p)):
        for b in range(1 << p):
            if b.bit_count() % 2 != target:
                continue
            bits = [(b >> i) & 1 for i in pi]
            Y = probe(p, {j for j, v in enumerate(bits) if v})
            order = [v for j, i in enumerate(pi) for v in (2 * j, 2 * i + 1)]
            sign = (-1) ** sum(x > y for x, y in combinations(order, 2))
            A = {
                sum(1 << j for i, j in enumerate(order) if (s >> i) & 1): c * sign
                for s, c in Y.items()
            }
            assert len(A) == 1 << p and set(A) <= z.keys()
            assert abs(pairing(p, A, z)) == 1 << p
            (coeff,) = {z[k] * v for k, v in A.items()}
            words = [reduced(x, act(pi, b, x), p) for x in range(1 << p)]
            assert set(words) == set(A)
            yield pi, b, coeff, sum(1 << k for k in words)


def tilings(p, target=0):
    n = 1 << p
    B = list(candidates(p, target))
    at = [[] for _ in range(n * n)]
    for i, (_, _, _, t) in enumerate(B):
        while t:
            at[(t & -t).bit_length() - 1].append(i)
            t &= t - 1
    full = sum(1 << k for k in basis(p)[target])

    def complete(t, key):
        if not t:
            yield key
            return
        for i in at[(t & -t).bit_length() - 1]:
            q = B[i][-1]
            if t & q == q:
                yield from complete(t ^ q, (*key, i))

    return B, complete(full, ())


def equipment(pi, b):
    return frozenset((i, j, b >> j & 1) for i, j in enumerate(pi))


def census(p, target):
    B, V = tilings(p, target)
    types = Counter()
    installed = Counter()
    all_unique = {}
    minimal = []
    for row in V:
        uses = frozenset(B[i][0] for i in row)
        types[len(uses)] += 1
        items = set().union(*(equipment(*B[i][:2]) for i in row))
        installed[len(items)] += 1
        if len(uses) == len(row):
            all_unique.setdefault(uses, [(B[i][0], B[i][1]) for i in row])
        if len(items) == 2 * p:
            assert len(uses) == 1
            minimal.append([B[i][:3] for i in row])
    result = {
        "terms": len(B),
        "routings": dict(types),
        "installed": dict(installed),
        "cost": min(installed),
    }
    if p == 4:
        first, second = next(
            (x, y) for x, y in combinations(all_unique, 2) if x.isdisjoint(y)
        )
        result["seeds"] = [all_unique[t] for t in (first, second)]
        result["all_distinct_types"] = len(all_unique)
    if p == 3:
        result["matched"] = minimal
    return result


def extend(first, second, p):
    w = [((*pi, p), b) for pi, b in first] + [
        ((*pi, p), b ^ 1 ^ (1 << p)) for pi, b in second
    ]
    v = []
    for pi, b in w:
        pi = list(pi)
        pi[0], pi[-1] = pi[-1], pi[0]
        v.append((tuple(pi), b))
    return w, v


def check(f, p):
    assert len({pi for pi, b in f}) == len(f) == 1 << (p - 1)
    for x in range(1 << p):
        V = {act(pi, b, x) for pi, b in f}
        assert len(V) == len(f) and all(
            (x.bit_count() ^ y.bit_count()) % 2 == 0 for y in V
        )


def availability():
    """Pay for one read of U. Keep literal moved labels in the continuation."""
    B, _ = tilings(2, 0)
    assert len(B) == 4

    # A history loses one of the four signed U probes.
    def actions(missing):
        return set(range(4)) - set(missing)

    hist = Counter()
    for k in range(1, 5):
        for miss in combinations(range(4), k):
            hist[len(actions(miss))] += 1
    # A decision using a common action at every disclosed future.
    # Given the missing probe, one public bit distinguishing any two
    # nonempty parts suffices at the original date. Test every binary split.
    strategies = []
    for m in range(1, 8):
        A = actions(j for j in range(4) if (m >> j) & 1)
        C = actions(j for j in range(4) if not (m >> j) & 1)
        strategies.append([m, min(A), min(C)])
    # Two equal classes, remembered appearances. Erasure of a term name
    # deletes it wherever it occurs, before any new synthesis.
    B, W = tilings(2, 0)
    a, c = list(W)
    assert not set(a) & set(c)
    read = a[0]
    assert sum(B[i][3] for i in a) == sum(B[i][3] for i in c)
    return {
        "minimum_U_presentations": [[B[i][:3] for i in row] for row in [a, c]],
        "withdraw": B[read][:3],
        "surviving_terms": [len(a) - 1, len(c)],
        "common_actions": hist,
        "one_bit": strategies,
    }


def graph_powers():
    # A matching labelled R,T has nonzero readback iff the matching is bipartite.
    stats = {}

    def match(a):
        if not a:
            yield ()
        else:
            for j in a[1:]:
                for tail in match(tuple(k for k in a if k not in (a[0], j))):
                    yield ((a[0], j), *tail)

    for p in (2, 3, 4):
        U, V = basis(p)
        seen = Counter()
        for pairs in match(tuple(range(2 * p))):
            order = sum(pairs, ())
            sign = (-1) ** sum(x > y for x, y in combinations(order, 2))
            good = all((i ^ j) & 1 for i, j in pairs)
            for s in range(1 << p):
                test = probe(p, {j for j in range(p) if s >> j & 1})
                v = {
                    sum(1 << j for i, j in enumerate(order) if x >> i & 1): c * sign
                    for x, c in test.items()
                }
                R, T = pairing(p, v, U), pairing(p, v, V)
                assert [abs(R), abs(T)] == [
                    int(good and s.bit_count() % 2 == k) * 2**p for k in range(2)
                ]
                seen["silent" if not good else "U" if R else "V"] += 1
        stats[p] = seen
    return stats


J = np.array([[0, -1], [1, 0]])
I = np.eye(2, dtype=int)


def loop(T, n, m):
    """Cyclic permutation of n slots, two rows in the incoming lattice."""

    def orbit(u, v):
        C = np.stack([np.linalg.matrix_power(T, i) @ u for i in range(n)], axis=1)
        E = np.stack([v @ np.linalg.matrix_power(T, -i % n) for i in range(n)], axis=0)
        S = np.roll(np.eye(n, dtype=int), 1, axis=0)
        assert np.array_equal(T @ C, C @ S) and np.array_equal(E @ T, S @ E)
        return C, E

    P = [orbit(u, v) for u, v in product(I, repeat=2)]
    atoms = [C @ E for C, E in P]
    div = gcd(*(int(x) for q in atoms for x in q.ravel()))
    if n == 4:
        C, E = P[0]
    else:
        C = np.column_stack([P[0][0], P[-1][0]])
        E = np.vstack([P[0][1], P[-1][1]])
    E = m * E
    assert div == 2 and np.array_equal(C @ E, 2 * m * I)
    return {
        "order": n,
        "send": C.tolist(),
        "read": E.tolist(),
        "price": div * m,
        "rescaled_generators": [a.tolist() for a in atoms],
    }


def marked():
    # g^*: a->-b, b->a on the first factor. Check on all terms,
    # including a probe whose first R turns into a T.
    def rotate(z):
        return {k ^ 1: v * (1 if k & 1 else -1) for k, v in z.items()}

    for p in range(1, 7):
        U, V = basis(p)
        assert rotate(U) == V and rotate(V) == {s: -a for s, a in U.items()}
        assert rotate(probe(p, set())) == {s: -a for s, a in probe(p, {0}).items()}

    # Involution reversing the four elliptic factors. The parity
    # of the permutation is even in the four H^1 component.
    def reflect(z):
        return {int(format(v, "04b")[::-1], 2): c for v, c in z.items()}

    U, V = basis(2)
    assert reflect(U) == U and reflect(V) == {k: -c for k, c in V.items()}
    D = probe(2, {0, 1})
    assert reflect(D) == D and pairing(2, U, D) == -4
    return {"quarter": loop(J, 4, 4), "half": loop(-I, 2, 4), "trivial": 4, "fixed": 4}


def run(times, inputs):
    result = {}
    for p in range(2, 5):
        t = perf_counter()
        a, b = [census(p, k) for k in range(2)]
        for field in ("routings", "installed"):
            assert a[field] == b[field]
        result[p] = a
        times[str(p)] = perf_counter() - t
    a, b = result[4]["seeds"]
    for p in range(4, 10):
        check(a, p)
        check(b, p)
        assert not {pi for pi, _ in a} & {pi for pi, _ in b}
        if p < 9:
            a, b = extend(a, b, p)
    return {
        "least": result,
        "all_distinct_through": p,
        "availability": availability(),
        "graphs": graph_powers(),
        "loop": marked(),
    }
