"""One fixed writable destination in the 248-state pending-letter installation."""

from collections import Counter
from itertools import combinations

from ..fiftyfive.otherorigins import build
from ..fiftyfour.common import past
from ..fiftyfour.fibrecost import BITS, intersections

PHASE = (2, 256)
OUT = [j for j in BITS if j not in PHASE]


def step(H, t, j):
    return H[t][BITS.index(j)]


def read(H, t, z):
    for j in OUT:
        if j & z:
            t = step(H, t, j)
    return t


def labels(H):
    result = []
    for p, q in (PHASE, PHASE[::-1]):
        row = []
        for i in range(len(H)):
            u = step(H, step(H, i, p), q)
            z = 258
            for j in OUT:
                y = read(H, u, 511 ^ j)
                if step(H, y, j) == y:
                    z |= j
            row.append(z)
        result.append(row)
    for i, x in enumerate(result[1]):
        assert result[0][step(H, i, 256)] == x
    return result


def repeat(G, H, C):
    # Phase state 0, first letter, or 258 for arbitrary positive closure.
    todo = [(s, x, 0) for s, g in enumerate(G) for x in g]
    seen = set(todo)
    at = [set() for _ in H]
    for s, x, v in todo:
        at[s].add(x)
        for j in BITS if v == 258 else PHASE:
            nxt = step(H, s, j), x | j, 258 if v == 258 else v | j
            if nxt not in seen:
                todo.append(nxt)
                seen.add(nxt)
    return all(g and all(intersections(g, C)) for g in at), len(seen)


def mutable(data, C, drops1, drops2):
    tables = []
    for drop, current in [(drops1, drops2), (drops2, drops1)]:
        G, H, _ = build(data, C, drop)
        i = G.index(list(current))
        order = [x for x in range(len(H)) if x != i] + [i]
        G = [G[x] for x in order]
        H = [[order.index(y) for y in H[x]] for x in order]
        assert repeat(G, H, C)[0]
        tables.append([G, H])
    a, b = tables
    diff = [
        [i, j, x, y]
        for i, (l, r) in enumerate(zip(a[1], b[1], strict=True))
        for j, x, y in zip(BITS, l, r, strict=True)
        if x != y
    ]
    assert len(diff) == 1 and diff[0][0] == 247 and diff[0][1] in PHASE
    return diff[0], [a, b]


def run(times, inputs):
    prev = past(55, "otherorigins")
    data = past(54, "fibrecost")["groups"]
    C = past(24, "dispatch")["cells"]
    size = {V[-1]: n for V, P, n, Q in data}
    assert all(size[511 ^ b] != 3 for b in [0, *OUT])
    # Check every directed separation under either additional pending letter.
    extra = {}
    for x, y in prev["across"] + prev["within"]:
        if x & 258 and y & 258:
            reasons = []
            for j in PHASE:
                xx, yy = x | j, y | j
                if x | 258 != y | 258:
                    xx |= 258
                    yy |= 258
                sep = next(
                    (m, k)
                    for m in ([0] if x | 258 == y | 258 else sorted(size))
                    for k, F in enumerate(C)
                    if not F[xx | m] & F[yy | m]
                )
                reasons.append(sep)
            extra[x, y] = reasons
    h = Counter()
    pairs = {}
    repeatstats = Counter()
    groups = {b: [] for b in PHASE}
    for x, y in prev["across"] + prev["within"]:
        G, H, _stats = build(data, C, [x, y])
        u, v = labels(H)
        i, j = (next(iter(Counter(size) - Counter(w))) for w in (u, v))
        assert x | 258 == i and y | 258 == j
        assert (i, j) not in pairs
        pairs[i, j] = [x, y]
        h[(i == j, len(G), sum(a != b for a, b in zip(u, v, strict=True)))] += 1
        passed, n = repeat(G, H, C)
        assert passed == ((x, y) not in extra)
        repeatstats[passed, n] += 1
        if passed:
            groups[y ^ x].append((x, y))
    answer = []
    for b, T in groups.items():
        changes = []
        for h1, h2 in combinations(T, 2):
            row, both = mutable(data, C, h1, h2)
            assert row[1] == 258 ^ b
            if not changes:
                example = both
            changes.append([h1, h2, row[2:]])
        answer.append([b, T, changes, example])
    return {
        "profiles": sorted(h.items()),
        "repeat": sorted(repeatstats.items()),
        "obstructions": sorted(extra.items()),
        "pairs": sorted(pairs.items()),
        "banks": answer,
    }
