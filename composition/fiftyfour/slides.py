"""Directed generator metric, pivot classes, costs of retaining intermediate states."""

from collections import Counter
from functools import cache
from itertools import accumulate, pairwise
from math import comb
from time import perf_counter

import numpy as np

from .. import planar_pilot as P
from ..liv_pilot.cycles import permute, products, rotations, sweep


def graph(p):
    trees = P.trees(p)
    words = [P.dyck(z) for z in trees]
    diagrams = [P.matching(w) for w in words]
    index = {x: i for i, x in enumerate(diagrams)}
    moves = [
        {
            i: index[sweep(m, [i])]
            for i in range(2 * p - 1)
            if i != p - 1 and m[i] != i + 1
        }
        for m in diagrams
    ]
    heights = np.array(
        [list(accumulate(1 if a == "(" else -1 for a in w)) for w in words],
        dtype=np.int16,
    )
    return trees, diagrams, index, moves, heights


def peel(moves, h):
    n, p = len(h), h.shape[1] // 2
    areax2 = h.sum(axis=1)
    seam = h[:, p - 1]
    unreachable = 32000
    answer = np.full((n, n), unreachable, dtype=np.int16)
    kinds = Counter()
    for i in np.argsort(areax2):
        ok = (seam == seam[i]) & (h >= h[i]).all(axis=1)
        cost = answer[i]
        cost[ok] = (areax2[ok] - areax2[i]) // 2
        for g, j in moves[i].items():
            diff = h[j] - h[i]
            if areax2[j] < areax2[i]:
                changed = np.flatnonzero(diff)
                assert np.all(diff[changed[0] : changed[-1] + 1] == -2)
                assert seam[i] >= seam[j]
                kinds["peels"] += 1
                np.minimum(cost, answer[j] + 1, out=cost)
            else:
                assert diff[g] == 2 and np.count_nonzero(diff) == 1
                kinds["raises"] += 1
        assert np.array_equal(cost < unreachable, seam <= seam[i])
    answer[answer == unreachable] = -1
    return answer, kinds


def bfs(moves, i):
    q = [i]
    d = [-1] * len(moves)
    ways = [0] * len(moves)
    d[i] = 0
    ways[i] = 1
    for j in q:
        for t in moves[j].values():
            if d[t] < 0:
                q.append(t)
                d[t] = d[j] + 1
            if d[t] == d[j] + 1:
                ways[t] += ways[j]
    return d, ways


def pivot_plans(src, left, r, reverse=False):
    """Compress B. For reverse, read the physical label list from the other end."""
    p = len(src) // 2
    t = left + 2 * r
    end = src[left]
    physical = [*range(left, t + 1), end]
    D = {x: src[x] for x in physical}
    if reverse:
        shift = dict(zip(physical, [end, *physical[:-1]]))
        D = {shift[x]: shift[y] for x, y in D.items()}
        physical.reverse()
    for k, i in enumerate(physical):
        if i > D[i]:
            continue
        circle = physical[k:] + physical[:k]
        seen = {i, D[i]}
        gates = []
        for a, b in pairwise(circle):
            if b in seen:
                continue
            seen.add(D[b])
            if abs(a - b) == 1 and min(a, b) != p - 1:
                gates.append(min(a, b))
            elif (a, b) == (t, end) and t + 1 < end:
                # The only legal replacement when a compressed gate would
                # join the separated ends. Keep the two original orders.
                gates.extend(j - 1 for j in range(t + 1, end) if src[j] > j)
                gates.append(end - 1)
                gates.extend(j - 1 for j in range(end - 1, t, -1) if src[j] < j)
            else:
                break
        else:
            assert len(gates) == len(set(gates))
            if p - 1 not in gates:
                yield i, tuple(gates)


def plans(src, left, r, reverse=False):
    q = list(pivot_plans(src, left, r, reverse))
    best = min((len(g) for _, g in q), default=-1)
    formal = [
        j - 1 for j in range(left + 1, left + 2 * r + 1) if (j > src[j]) == reverse
    ]
    assert len(formal) == r
    p = len(src) // 2
    expected = r
    if p - 1 in formal:
        expected = -1 if reverse else r + src[left] - left - 2 * r - 1
    assert best == expected
    return best, [(i, g) for i, g in q if len(g) == best]


def fingerprint(w):
    return tuple(
        (i, i - 1 in w and w.index(i - 1) > k)
        for k, i in sorted(enumerate(w), key=lambda q: q[1])
    )


@cache
def count_extensions(f):
    """Orient the path components, then delete a legal first gate."""
    if not f:
        return 1
    total = 0
    for j, (g, right_first) in enumerate(f):
        if j and f[j - 1][0] == g - 1 and not right_first:
            continue
        if j + 1 < len(f) and f[j + 1] == (g + 1, True):
            continue
        total += count_extensions(f[:j] + f[j + 1 :])
    return total


def shortest(moves, d, i, j):
    if i == j:
        yield ()
    else:
        for g, t in moves[i].items():
            if d[t, j] + 1 == d[i, j]:
                for w in shortest(moves, d, t, j):
                    yield (g, *w)


def operands(m, g):
    return frozenset([g, g + 1, m[g], m[g + 1]])


def exchanges(moves, d, m, i, j):
    words = set(shortest(moves, d, i, j))
    equal = Counter()
    example = {}
    for w in sorted(words):
        t = i
        for k, (g, h) in enumerate(pairwise(w)):
            if h > g + 1:
                v = (*w[:k], h, g, *w[k + 2 :])
                assert v in words
                b, c = moves[t][g], moves[t][h]
                same = not (operands(m[t], g) & operands(m[t], h))
                assert (operands(m[c], g) == operands(m[t], g)) == same
                assert (operands(m[b], h) == operands(m[t], h)) == same
                assert m[b][g] == g + 1 and m[c][g] != g + 1
                kind = "independent" if same else "changed"
                equal[kind] += 1
                example.setdefault(kind, [w, v, k, t, b, c, moves[c][g]])
            t = moves[t][g]
    return {"words": len(words), "exchanges": equal, "example": example}


def product_test(m, moves):
    p = len(m[0]) // 2
    z = [products([(i, j) for i, j in enumerate(a) if i < j]) for a in m]
    loops = 0
    for i, a in enumerate(m):
        for g in range(2 * p - 1):
            if g == p - 1:
                continue
            coeff = Counter(z[i])
            coeff.subtract(permute(z[i], g, g + 1))
            coeff = {k: v for k, v in coeff.items() if v}
            if g in moves[i]:
                assert coeff == z[moves[i][g]]
                by_even = [j for j in operands(a, g) if j % 2 == 0]
                assert permute(z[i], *by_even) == coeff
            else:
                assert a[g] == g + 1 and coeff == {k: 2 * v for k, v in z[i].items()}
                loops += 1
    return loops


def audit(p):
    trees, m, I, M, H = graph(p)
    using_bfs = p <= 8
    results = {"trees": len(trees)}
    if using_bfs:
        d, mov = peel(M, H)
        results.update(moves=mov, accessible=int((d >= 0).sum()), diameter=int(d.max()))
    if p == 6:
        results["double"] = product_test(m, M)
    hist = Counter()
    detours = []
    example = None
    if using_bfs:
        ways = []
        for i in range(len(trees)):
            prices, w = bfs(M, i)
            ways.append(w)
            assert np.array_equal(prices, d[i])
    for i, tree in enumerate(trees):
        for target, left, k in rotations(tree):
            j = I[P.matching(P.dyck(target))]
            for x, y, back in ((i, j, False), (j, i, True)):
                price, q = plans(m[i], left, k + 1, back)
                if using_bfs:
                    assert price == d[x, y]
                if not q:
                    hist["blocked"] += 1
                    continue
                fingerprints = {fingerprint(g) for _, g in q}
                assert len(fingerprints) == len(q)
                for pivot, g in q:
                    assert sweep(m[x], g) == m[y]
                if using_bfs:
                    count = sum(count_extensions(f) for f in fingerprints)
                    assert count == ways[x][y]
                    hist["shortest_words"] += count
                extra = price - k - 1
                hist[f"extra_{extra}"] += 1
                hist[f"{'detour' if extra else 'direct'}_{len(q)}_classes"] += 1
                if extra:
                    assert not back
                    if p == 6:
                        detours.append(
                            dict(x=x, y=y, gate=q, **exchanges(M, d, m, x, y))
                        )
                    if len(q) > 1 and (example is None or len(q) > len(example[2])):
                        example = [x, y, q]
    assert sum(v for a, v in hist.items() if a.startswith("extra_")) + hist[
        "blocked"
    ] == comb(2 * p, p) // (p + 1) * (p - 1)
    if detours:
        results["detours"] = detours
    if example:
        results["multiple"] = example
    return {**results, **hist}


def run(times, inputs):
    result = {}
    for p in range(2, 11):
        t = perf_counter()
        result[p] = audit(p)
        times[str(p)] = perf_counter() - t
    return result
