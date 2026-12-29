"""Recover graded nilpotent arrows with fixed, packed and adaptive WD probes.

All interval endpoints here are inclusive and grades start at zero. The
test of actual tensor kernels uses signed integer arithmetic, independently
of the rank and interval formulas used in the search.
"""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import pairwise, product


def modules(profile):
    """All interval multisets for one chain of specified dimensions."""

    def extend(start, minimum, dims):
        while start < len(dims) and not dims[start]:
            start += 1
            minimum = start
        if start == len(dims):
            yield ()
            return
        rest = list(dims)
        for end in range(start, len(dims)):
            if not rest[end]:
                return
            rest[end] -= 1
            if end >= minimum:
                for t in extend(start, end, rest):
                    yield ((start, end),) + t

    yield from extend(0, 0, profile)


def ranks(bars, width, k):
    return tuple(sum(i <= a and a + k <= j for i, j in bars) for a in range(width - k))


def barcode(rows):
    """Two endpoint differences of the path ranks."""
    width = len(rows[0])

    def at(a, b):
        if a < 0 or b >= width:
            return 0
        return rows[b - a][a]

    return tuple(
        (a, b)
        for a in range(width)
        for b in range(a, width)
        for _ in range(at(a, b) - at(a - 1, b) - at(a, b + 1) + at(a - 1, b + 1))
    )


def bound(f):
    return max(
        (
            b - a
            for a in range(len(f))
            for b in range(a + 1, len(f))
            if f[a] * f[b] and all(x >= 2 for x in f[a + 1 : b])
        ),
        default=0,
    )


def extend_by_cuts(head):
    """A rank-zero or rank-one interior is enough to reconstruct the path."""
    rows = list(head)
    width = len(rows[0])

    def path(a, k):
        if not rows[0][a] or not rows[0][a + k]:
            return 0
        i = next(i for i in range(1, k) if rows[0][a + i] <= 1)
        return rows[i][a] * rows[k - i][a + i]

    for k in range(len(rows), width):
        rows.append(tuple(path(a, k) for a in range(width - k)))
    return tuple(rows)


def switched(k, a=0):
    """Pair costing 2k dimensions invisible at every length except k."""
    assert k > 0
    return (
        ((a, a + k - 1), (a + 1, a + k)),
        ((a, a + k),) + (((a + 1, a + k - 1),) if k > 1 else ()),
    )


def fraction_free_rank(columns):
    pivots = {}
    for col in columns:
        v = col.copy()
        while v:
            i = min(v)
            if i not in pivots:
                pivots[i] = v
                break
            p = pivots[i]
            w = {
                r: v.get(r, 0) * p[i] - p.get(r, 0) * v[i] for r in v.keys() | p.keys()
            }
            v = {r: x for r, x in w.items() if x}
    return len(pivots)


def tensor_kernel(bars, k):
    """On each geometric weight compute ker(N tensor 1 + 1 tensor S_k)."""
    blocks = defaultdict(list)
    for m, (a, b) in enumerate(bars):
        for v, j in product(range(a, b + 1), range(k)):
            col = {}
            if v < b:
                col[m, v + 1, j] = 1
            if j + 1 < k:
                col[m, v, j + 1] = 1
            blocks[v + j].append(col)
    return +Counter(
        {g: len(cols) - fraction_free_rank(cols) for g, cols in blocks.items()}
    )


def spectrum(bars, k):
    """Elementary divisors (1-X q^-grade) of the standard inverse factor."""
    return Counter(v + k - 1 for i, j in bars for v in range(max(i, j - k + 1), j + 1))


def rank_from_probe(dims, k, readout):
    return tuple(dims[a] - readout[a + k - 1] for a in range(len(dims) - k))


def anchors():
    tests = 0
    for k in range(1, 10):
        a, b = switched(k)
        assert ranks(a, k + 1, 0) == ranks(b, k + 1, 0)
        for j in range(1, k + 3):
            assert (spectrum(a, j) == spectrum(b, j)) == (j != k)
            for x in (a, b):
                assert tensor_kernel(x, j) == spectrum(x, j)
                tests += 1
    return tests


def compositions(n):
    if n == 0:
        yield ()
    for i in range(1, n + 1):
        for h in compositions(n - i):
            yield (i,) + h


def fixed(limit):
    summary = []
    for n in range(1, limit + 1):
        sizes = Counter()
        checks = Counter()
        for f in compositions(n):
            w = len(f)
            cap = bound(f)
            assert cap <= n // 2
            sizes[cap] += 1
            clients = {}
            for t in modules(f):
                checks["modules"] += 1
                active = tuple(
                    rank_from_probe(f, i, spectrum(t, i)) for i in range(1, cap + 1)
                )
                if n <= 6:
                    for i in range(1, cap + 1):
                        assert tensor_kernel(t, i) == spectrum(t, i)
                        checks["matrix_kernels"] += 1
                assert active not in clients
                clients[active] = t
                r = extend_by_cuts((f,) + active)
                assert barcode(r) == t
                assert r == tuple(ranks(t, w, i) for i in range(w))
                checks["rank_tables"] += 1
            for k in range(cap):
                # Full factors of all other lengths still collide, as rows > cap are forced.
                # Test the *unabridged* rows too, without relying on the rank cut.
                observed = set()
                for t in clients.values():
                    key = tuple(ranks(t, w, i) for i in range(1, w) if i != k + 1)
                    if key in observed:
                        checks["necessary_lengths"] += 1
                        break
                    observed.add(key)
                else:
                    raise AssertionError((f, k))
        summary.append(
            {"dimension": n, "caps": {str(k): v for k, v in sizes.items()}, **checks}
        )
    return summary


def adaptive(first):
    """Return pairs of consecutive rank-one arrows and a path to measure each."""
    selected = {}
    # Adjoin zero arrows just outside the support.
    cuts = [-1] + [i for i, x in enumerate(first) if not x] + [len(first)]
    for left, right in pairwise(cuts):
        ones = [i for i in range(left + 1, right) if first[i] == 1]
        for j in range(0, len(ones) - 1, 2):
            a, b = ones[j : j + 2]
            if j + 2 == len(ones):
                selected[a, b] = (a, b)
                continue
            c = ones[j + 2]
            m = max(b - a, c - b)
            selected[a, b] = (a, a + m)
            selected[b, c] = (c - m, c)
    return selected


def restore(rows):
    first = rows[1]
    sel = adaptive(first)
    read = {k: rows[k] for k in {1} | {b - a + 1 for a, b in sel.values()}}
    passed = {pair: bool(read[t - s + 1][s]) for pair, (s, t) in sel.items()}

    def r(a, k):
        if 0 in first[a : a + k]:
            return 0
        ones = [j for j in range(a, a + k) if first[j] == 1]
        if not ones:
            return 2
        return int(all(passed[x, y] for x, y in pairwise(ones)))

    rebuilt = (rows[0],) + tuple(
        tuple(r(a, k) for a in range(len(first) - k + 1)) for k in range(1, len(rows))
    )
    assert rows == rebuilt
    return sum(read)


def decision_tree(tables):
    """Exact minimax on all subsets reached by individual length queries."""

    @lru_cache(None)
    def rec(states):
        if len(states) < 2:
            return (0, 0)
        cost = float("inf")
        depth = float("inf")
        for i in range(1, len(tables[0])):
            groups = defaultdict(list)
            for t in states:
                groups[tables[t][i]].append(t)
            if len(groups) < 2:
                continue
            children = [rec(tuple(v)) for v in groups.values()]
            cost = min(cost, i + max(c for c, _ in children))
            depth = min(depth, 1 + max(d for _, d in children))
        return cost, depth

    cost, depth = rec(tuple(range(len(tables))))
    return {
        "minimum_rank": cost,
        "minimum_queries": depth,
        "decision_states": rec.cache_info().currsize,
    }


def thin(k):
    f = (1,) + (2,) * (k - 1) + (1,)
    tables = [tuple(ranks(t, k + 1, i) for i in range(k + 1)) for t in modules(f)]
    worst = max(map(restore, tables))
    tree = decision_tree(tables)
    assert worst == tree["minimum_rank"] == (1 if k == 1 else k + 1)
    return {
        "arrows": k,
        "modules": len(tables),
        "fixed": k * (k + 1) // 2,
        "adaptive": worst,
        **tree,
    }


def run():
    return {
        "fixed": fixed(8),
        "actual_switch_kernels": anchors(),
        "adaptive": [thin(k) for k in range(1, 8)],
    }
