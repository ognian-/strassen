"""Distance from the first jet: complete signed suffix tests at all states."""

from collections import Counter, deque
from functools import cache
from itertools import product

from ..fiftyfour.shearphase import transport
from ..fiftyfour.silence import SIG, atlas
from ..fortyseven.common import past


def kind(label):
    a, b = divmod(label, 3)
    return 0 if 2 not in (a, b) else 2 if 1 not in (a, b) else 1


def obstruction(k, p, q):
    # -1 means no word, None means two or more inversion residues.
    # Otherwise return the only possible inversion count modulo seven.
    if k == 2:
        v = obstruction(0, q, p)
        return v if v is None or v < 0 else (p * q - v) % 7
    if not q:
        return 0
    if not p:
        return -1 if k == 0 else 0
    if k == 0:
        return 0 if p == 1 or q == 1 or (p == 2 and q % 7 == 0) else None
    if p == q == 1:
        return -1
    if p == 1:
        return q % 7
    if q == 1:
        return 0
    return None


@cache
def residues(label, p, q):
    if p == q == 0:
        return frozenset((0,))
    Z = set()
    for s in SIG:
        t, x, y = transport((None, *divmod(label, 3)), s)
        if t == 1 and p:
            Z.update(residues(3 * x + y, p - 1, q))
        if t == 2 and q:
            Z.update((z + p) % 7 for z in residues(3 * x + y, p, q - 1))
    return frozenset(Z)


def lengths(f, x, y, z):
    pairs = sorted(
        (p + q, p, q)
        for p in range(-x % 7, 38, 7)
        for q in range(-y % 7, 38 - p, 7)
        if (f + p + 3 * q) % 6 == 0
    )
    return pairs[0][0], tuple(
        next(
            n for n, p, q in pairs if obstruction(k, p, q) not in (-1, (x * y - z) % 7)
        )
        for k in range(3)
    )


def bfs(R):
    rev = [[] for _ in range(8 * len(R))]
    goals = []
    edges = []
    for i, rec in enumerate(R):
        for l in range(1, 9):
            u = i * 8 + l - 1
            if rec[0]:
                goals.append(u)
            out = []
            for s in SIG:
                t, x, y = transport((i, *divmod(l, 3)), s)
                v = 8 * rec[1 + t] + 3 * x + y - 1
                rev[v].append(u)
                out.append(v)
            edges.append(out)
    Q = deque(goals)
    dist = {g: 0 for g in goals}
    while Q:
        u = Q.popleft()
        for v in rev[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                Q.append(v)
    assert len(dist) == 16464
    return [dist[i] for i in range(len(dist))], edges


def run(times, inputs):
    # The proof covers all counts. A separate set-valued recursion here
    # covers every possible shortest suffix in the finite automaton.
    counts = Counter()
    for l, p, q in product(range(1, 9), range(38), range(38)):
        if p + q > 37:
            continue
        v = residues(l, p, q)
        predicted = obstruction(kind(l), p, q)
        assert predicted == (-1 if not v else next(iter(v)) if len(v) == 1 else None)
        counts[len(v)] += 1
    R = atlas()[0]
    D, E = bfs(R)
    J = past(54, "shearphase")["coordinates"][0]
    assert set(map(tuple, J)) == set(product(range(6), range(7), range(7), range(7)))
    indices = {}
    ids = []
    drops = Counter()
    for i, jet in enumerate(J):
        h, t = lengths(*jet)
        for l in range(1, 9):
            d = t[kind(l)]
            assert d == D[8 * i + l - 1]
            drops[d - h] += 1
        ids.append(indices.setdefault(t, len(indices)))
    assert len(indices) == 105 and set(drops) == {0, 14, 28}
    data = sum(x << (7 * i) for i, x in enumerate(ids)).to_bytes(
        (7 * len(ids) + 7) // 8, "little"
    )
    packed = int.from_bytes(data, "little")
    profiles = list(indices)
    for i, d in enumerate(D):
        assert profiles[(packed >> (7 * (i // 8))) & 127][kind(i % 8 + 1)] == d
    # The distance quotient does not promise to track a future edit.
    seen = {}
    split = None
    for i, row in enumerate(R):
        code = ids[i]
        j = seen.setdefault(code, i)
        for k in (1, 2):
            a, b = ids[row[k + 1]], ids[R[j][k + 1]]
            if a != b and split is None:
                split = [j, i, code, k, b, a]
    assert split
    # Explicit moving-label witness after a common signed continuation.
    lookup = {}
    future = None
    for i, arcs in enumerate(E):
        key = (ids[i // 8], i % 8)
        j = lookup.setdefault(key, i)
        for s, a, b in zip(SIG, E[j], arcs, strict=True):
            if D[a] != D[b] and future is None:
                future = [j, i, D[i], s, D[a], D[b]]
    assert future
    positions = set(range(8))
    examples = []
    for t in range(7):
        counts2 = Counter()
        jumps = []
        for i in sorted(positions):
            _, x, y, z = J[i // 8]
            correction = y == 6 or (x == 0 and y == 5 and kind(i % 8 + 1) == 2)
            assert D[i] == 28 - x - y + 14 * int(correction)
            if correction:
                jumps.append([i % 8 + 1, x, y, z])
            counts2[D[i]] += 1
        examples.append([t, len(positions), sorted(counts2.items()), jumps])
        positions = {j for i in positions for j in E[i]}
    return {
        "residues": sorted(counts.items()),
        "length": sorted(Counter(D).items()),
        "delta": sorted(drops.items()),
        "dictionary": profiles,
        "packed": data.hex(),
        "split": [split, future],
        "first": examples,
    }
