"""Relative cup phases. All angles here are rational multiples of one turn.

Each read compares one ordered pair of framed frequency pairs, at one
specified angle. Erasure locations are disclosed. This does not price the
construction of sharp sequences or the measurement of limiting ranks.
"""

from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product


def price(r, k, fixed=False):
    """Minimum number of real readings for distance k (k-1 erasures)."""
    if r < 1 or k < 1:
        raise ValueError("positive number of pairs and distance required")
    if r == 1:
        return 0
    if k == 1:
        return 2 * (r - 1)
    if fixed:
        return r * k + (r * k) % 2
    if r == 2:
        return k + 1
    return (1 + (k + 1) // 2) * r - k % 2


def panel(r, k, fixed=False):
    """Triples (index, index, offset in turns). No unknown phase enters the design."""
    opt = price(r, k, fixed)
    if r == 1:
        return []
    circle = [(i, (i + 1) % r) for i in range(r)]
    if fixed or k == 1:
        if r == 2:
            pairs = [(0, 1)] * k
        elif k == 1:
            pairs = circle[:-1]
        else:
            pairs = circle * (k // 2)
            if k % 2:
                h = r // 2
                pairs += [(i, (i + h) % r) for i in range(h)]
                if r % 2:
                    pairs.append((2 * h, h - 1))
        out = [(i, j, a) for i, j in pairs for a in (Q(0), Q(1, 4))]
    else:
        mult = [k + 1] if r == 2 else [1 + (k + 1) // 2] * r
        if r > 2 and k % 2:
            mult[0] -= 1
        out = [(i, j, Q(a, 2 * m)) for (i, j), m in zip(circle, mult) for a in range(m)]
    assert len(out) == opt
    return out


def cuts(n):
    # vertex n-1 outside, one representative of each unordered bipartition
    return range(1, 1 << (n - 1))


def crosses(b, i, j):
    return ((b >> i) ^ (b >> j)) & 1


def potential(n, edges, b):
    """Solve s_j-s_i=-2a in R/Z on the crossing subgraph or return None."""
    adj = [[] for _ in range(n)]
    for i, j, a in edges:
        if crosses(b, i, j):
            adj[i].append((j, -2 * a))
            adj[j].append((i, 2 * a))
    s = [None] * n
    for i in range(n):
        if s[i] is not None:
            continue
        s[i] = Q(0)
        stack = [i]
        while stack:
            u = stack.pop()
            for v, w in adj[u]:
                x = (s[u] + w) % 1
                if s[v] is None:
                    s[v] = x
                    stack.append(v)
                elif x != s[v]:
                    return None
    return s


def reads(edges, x):
    # cos(2πt) identifies t and -t and no other residues in R/Z.
    def key(t):
        return min(t % 1, (-t) % 1)

    return tuple(key(x[j] - x[i] + a) for i, j, a in edges)


def obstruction(n, edges):
    """Return two exact phase assignments indistinguishable by this panel."""
    for b in cuts(n):
        s = potential(n, edges, b)
        if s is None:
            continue
        x = tuple((w - Q((b >> i) & 1, 4)) / 2 for i, w in enumerate(s))
        y = tuple((w + Q((b >> i) & 1, 4)) / 2 for i, w in enumerate(s))
        assert reads(edges, x) == reads(edges, y)
        assert len({(i - j) % 1 for i, j in zip(x, y)}) == 2
        return b, x, y
    return None


def reduce_distance(n, edges):
    """Minimum number of deletions, by removing real readings, for small panels."""
    for w in range(len(edges) + 1):
        for removed in combinations(range(len(edges)), w):
            test = [e for i, e in enumerate(edges) if i not in removed]
            o = obstruction(n, test)
            if o:
                b, x, y = o
                assert (
                    sum(a != b for a, b in zip(reads(edges, x), reads(edges, y))) == w
                )
                return [w, list(removed), b, list(map(str, x)), list(map(str, y))]
    raise AssertionError("a nontrivial cut is required")


def rank_constraints(n):
    """Incidence rank on each possible support of a cut in K_n."""
    pairs = list(combinations(range(n), 2))
    ans = []
    for b in cuts(n):
        crossing = [i for i, (u, v) in enumerate(pairs) if crosses(b, u, v)]
        ranks = []
        for mask in range(1 << len(crossing)):
            classes = list(range(n))
            for j, label in enumerate(crossing):
                if mask >> j & 1:
                    a, c = pairs[label]
                    src, tgt = classes[a], classes[c]
                    classes = [tgt if v == src else v for v in classes]
            ranks.append(n - len(set(classes)))
        ans.append((crossing, ranks))
    return sorted(ans, key=lambda p: len(p[0]))


def enumerate_free(n, k):
    """Exhaustive search for the first free phase budget.

    For each edge multiplicity vector, charge every cut its size minus
    incidence rank. Independent generic offsets attain all these bounds
    at once. A pair need never occur more than k+1 times.
    """
    constraints = rank_constraints(n)
    bound = price(n, k)
    tally = Counter()
    for x in product(range(k + 2), repeat=n * (n - 1) // 2):
        m = sum(x)
        if m > bound:
            continue
        tally["tested"] += 1
        for I, ranks in constraints:
            s = sum(x[i] for i in I)
            if s <= k:
                break
            if s >= k + n - 1:
                continue
            mask = sum((x[i] > 0) << j for j, i in enumerate(I))
            if s - ranks[mask] < k:
                break
        else:
            assert m == bound
            tally["optimal"] += 1
    assert tally["optimal"]
    return [n, k, bound, tally["tested"], tally["optimal"]]


def certified(n, k, fixed):
    """Count surviving angle conflicts per cut before any erasures."""
    E = panel(n, k, fixed)
    groups = {}
    for i, j, a in E:
        if i > j:
            i, j, a = j, i, -a
        groups.setdefault((i, j), Counter())[(2 * a) % 1] += 1
    D = {(i, j): sum(c.values()) - max(c.values()) for (i, j), c in groups.items()}
    w = min(sum(p for (i, j), p in D.items() if crosses(b, i, j)) for b in cuts(n))
    assert w >= k
    return [n, k, len(E), w]


def bridge(a):
    # Inside two marked pairs take both readings. Only one angle on
    # each of the four connecting edges. All independent pair ranks stay fixed.
    return [(u, v, t) for u, v in [(0, 1), (2, 3)] for t in (Q(0), Q(1, 4))] + [
        (u, v, a if (u, v) == (0, 2) else Q(0)) for u in (0, 1) for v in (2, 3)
    ]


def run():
    baseline = reduce_distance(4, bridge(Q(0)))
    turned = reduce_distance(4, bridge(Q(1, 4)))
    assert baseline[0] == 0 and turned[0] == 1
    small = [
        enumerate_free(n, k)
        for n, b in [(2, 9), (3, 7), (4, 4), (5, 1)]
        for k in range(1, b + 1)
    ]
    cases = {}
    for fixed in (False, True):
        grid = [certified(n, k, fixed) for n in range(2, 11) for k in range(1, 10)]
        tests = []
        for n in range(2, 6):
            for k in range(1, 4):
                E = panel(n, k, fixed)
                record = reduce_distance(n, E)
                assert record[0] == k
                tests.append([n, k, *record])
        cases["quarter" if fixed else "free"] = {
            "panel_counts": grid,
            "failures": tests,
        }
    return {
        "price_columns": ["frequency_pairs", "distance", "readings", "cut_certificate"],
        "failure_columns": [
            "frequency_pairs",
            "distance",
            "actual_distance",
            "removed",
            "cut",
            "first",
            "second",
        ],
        "cycle_control": [baseline, turned],
        "free_optimum_columns": [
            "frequency_pairs",
            "distance",
            "optimum",
            "tested",
            "attaining",
        ],
        "all_counts": small,
        **cases,
    }
