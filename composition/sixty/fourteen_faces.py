"""Literal even permutations carrying the four-face incidences."""

from collections import Counter, defaultdict
from functools import cache, reduce
from operator import xor

X = (1 << 14) - 1
BITS = tuple(1 << i for i in range(15))


def moment(j):
    return int(j & 3 == 3) + 2 * (j & 5 == 5) + 4 * (j & 6 == 6)


def classify(y):
    # Index i=1,...,15 occupies bit i-1. Position 1 has no mate.
    s = h = 0
    for j in range(1, 8):
        if y >> (2 * j - 1) & 1:
            s ^= j
            h ^= moment(j)
    return s, h ^ moment(s)


def syndrome(y):
    return reduce(xor, (j for j in range(1, 16) if y >> (j - 1) & 1), 0)


@cache
def classes():
    D = defaultdict(dict)
    for y in range(32768):
        if not y.bit_count() & 1:
            continue
        r = syndrome(y)
        if r > 1:
            continue
        s, h = classify(y)
        group = (y & 1) + sum(
            1 << j for j in range(1, 8) if ((y ^ (y >> 1)) >> (2 * j - 1)) & 1
        )
        D[group][r, s, h] = y
    assert len(D) == 16
    assert all(len(d) == 128 for d in D.values())
    return dict(sorted(D.items()))


def neighbors(y):
    return [y ^ a for a in BITS]


def partners(y):
    return [y ^ (3 << (2 * j - 1)) for j in range(1, 8)]


def points(m, tag):
    w = X ^ m
    while True:
        yield tag + w
        if not w:
            break
        w = (w - 1) & (X ^ m)


class Generator:
    def __init__(self, seed=1):
        self.x = seed

    def choose(self, mask):
        self.x ^= (self.x << 13) & 0xFFFFFFFF
        self.x ^= self.x >> 17
        self.x ^= (self.x << 5) & 0xFFFFFFFF
        for _ in range(self.x % mask.bit_count()):
            mask &= mask - 1
        return mask & -mask

    def draw(self, mask, n):
        out = []
        for _ in range(n):
            x = self.choose(mask)
            mask -= x
            out.append(x)
        return out

    def tree(self, d, m=0, v=0, axes=X):
        if m.bit_count() == d:
            yield m, v
            return
        a = self.choose(axes & ~m)
        yield from self.tree(d, m + a, v, axes)
        yield from self.tree(d, m + a, v + a, axes)


def put(x, axes):
    return sum(a for i, a in enumerate(axes) if x >> i & 1)


def simple(mode, p, q, rand):
    all_p = sorted(y for d in classes().values() for (r, _, _), y in d.items() if not r)
    if mode == "parallel":
        for y in all_p:
            p[y] = 1023, len(p)
        return
    if mode == "disjoint":
        p.update(zip(all_p, rand.tree(10), strict=True))
        return
    qs = sorted(d[1, 0, h] for d in classes().values() for h in range(8))
    spare = iter(sorted(set(all_p) - {i for y in qs for i in partners(y)}))
    for (m, t), y in zip(rand.tree(7), qs, strict=True):
        D = sum(rand.draw(X ^ m, 4))
        q[y] = X ^ D, t
        ids = partners(y) + [next(spare)]
        p.update(zip(ids, rand.tree(10, m, t, D), strict=True))
    assert next(spare, None) is None


def groups():
    # Project the two selected syndromes onto their Q3 components.
    out = []
    for d in classes().values():
        Q = {d[1, s, h] for s in (0, 1) for h in range(8)}
        hits = defaultdict(list)
        for q in sorted(Q):
            for p in partners(q):
                hits[p].append(q)
        while Q:
            block = {min(Q)}
            for _ in range(3):
                block.update(
                    [y for v in hits.values() if block.intersection(v) for y in v]
                )
            order = sorted(block)
            first = order[0]
            direct = [y for y in order if (y ^ first).bit_count() == 4]
            assert len(block) == 8 and len(direct) == 3
            cube = [
                first
                ^ reduce(
                    xor, (a ^ first for i, a in enumerate(direct) if j >> i & 1), 0
                )
                for j in range(8)
            ]
            assert set(cube) == block
            edges = defaultdict(list)
            for x, v in sorted(hits.items()):
                if block.intersection(v):
                    key = tuple(sorted(cube.index(y) for y in v))
                    edges[key].append(x)
            Q -= block
            out.append((cube, edges))
    assert len(out) == 32
    return out


TILE = ((4, 1), (6, 8), (7, 8), (8, 2), (9, 2), (12, 1))
PARALLEL = tuple((a, 1) for a in range(4, 16, 2))


def double(mode, p, q, rand):
    for (m, t), (block, edges) in zip(rand.tree(5), groups(), strict=True):
        u = rand.draw(X ^ m, 3)
        f = rand.draw(X ^ m ^ sum(u), 4)
        z = X ^ m ^ sum(u) ^ sum(f)
        dup = [z & -z, z ^ (z & -z), u[2]]
        tile = PARALLEL if mode == "fixed" else TILE
        if mode != "copies":
            dup = u
        for i, y in enumerate(block):
            tag = t + put(i, u)
            extra = put(i & 3, dup) if mode == "copies" else 0
            q[y] = X ^ sum(f), tag + extra
            (x,) = edges[i,]
            p[x] = m + sum(u) + f[2] + f[3], tag
            for j in range(3):
                if i >> j & 1:
                    continue
                group = edges[i, i + (1 << j)]
                assert len(group) == 2
                for l, x in enumerate(group):
                    axes = dup if l else u
                    b, a = tile[2 * j + l]
                    p[x] = (
                        m + sum(axes) - axes[j] + sum(f) - put(a, f),
                        t + put(i, axes) + put(b, f),
                    )


SLOTS = ((0, 1), (2, 1), (4, 2), (5, 8), (7, 8), (8, 4), (9, 2), (10, 4))


def area(a, b):
    return ((a & 1) * ((b >> 1) & 1)) ^ ((b & 1) * ((a >> 1) & 1))


def code(s, h):
    g = h >> 1
    return [int((s ^ g) >> i & 1) for i in range(2)] + [
        (h & 1) ^ area(s, 3) ^ area(g, t ^ 3) for t in range(4)
    ]


def read(v, h):
    # Physical three-bit test on the high coordinates for this primary slot.
    if v >= 4:
        return (0, 1, 2 + (v & 3)), (h >> 1) | (((h & 1) ^ area(h >> 1, v ^ 7)) << 2)
    s = next(s for s in range(3) if s != v)
    val = 0
    for j in range(3):
        w = (v + j) % 4
        val += ((h & 1) ^ area(s, v ^ 3) ^ area(h >> 1, w ^ 3)) << j
    return tuple(2 + (v + j) % 4 for j in range(3)), val


def triple(p, q, rand):
    for (m, t), d in zip(rand.tree(4), classes().values(), strict=True):
        high = rand.draw(X ^ m, 6)
        slots = rand.draw(X ^ m ^ sum(high), 4)
        for (r, s, h), y in d.items():
            if not r:
                a, b = SLOTS[s]
                indices, val = read(s, h)
                axis = [high[i] for i in indices]
                p[y] = (
                    m + sum(axis) + sum(slots) - put(b, slots),
                    t + put(a, slots) + put(val, axis),
                )
            elif s < 3:
                q[y] = (
                    m + sum(high),
                    t + sum(a * b for a, b in zip(high, code(s, h), strict=True)),
                )


def design(mode, seed=1):
    p, q = {}, {}
    rand = Generator(seed)
    if mode in ("parallel", "disjoint", "single"):
        simple(mode, p, q, rand)
    elif mode in ("fixed", "tile", "copies"):
        double(mode, p, q, rand)
    else:
        assert mode == "triple"
        triple(p, q, rand)
    assert len(p) == 1024
    return p, q


def install(p, q):
    # First allocate the shared positions, then the extra address at each q.
    groups = {}
    occupied = {}
    for i, face in p.items():
        labels = list(points(*face))
        assert len(labels) == 16
        groups.update(dict.fromkeys(labels, i))
        occupied.update(dict.fromkeys(neighbors(i), i))
    assert len(groups) == 1 << 14 and len(occupied) == 15 * 1024
    assigned = {}
    for y, face in q.items():
        by_p = defaultdict(list)
        for x in points(*face):
            by_p[groups[x]].append(x)
        assert all(i in by_p for i in partners(y))
        for v in neighbors(y):
            if v in occupied:
                assigned[v] = by_p[occupied[v]].pop()
        (extra,) = [v for v in neighbors(y) if v not in occupied]
        tail = sorted(x for val in by_p.values() for x in val)
        assert len(tail) == 2
        assigned[extra] = tail[0]
    used = set(assigned.values())
    assert len(assigned) == len(used) == 15 * len(q)
    for y, face in p.items():
        available = [x for x in points(*face) if x not in used]
        for v in neighbors(y):
            if v not in assigned:
                assigned[v] = available.pop()
    empty = sorted(set(range(1 << 14)) - set(assigned.values()))
    unassigned = [
        v for v in range(1 << 15) if not v.bit_count() % 2 and v not in assigned
    ]
    assigned.update(zip(unassigned, empty, strict=True))
    assert len(set(assigned.values())) == len(assigned) == 1 << 14
    # Certify the hull from the fifteen actual possible damaged prefixes.
    for y, (m, t) in {**p, **q}.items():
        a, b = X, 0
        for v in neighbors(y):
            a &= assigned[v]
            b |= assigned[v]
        assert a == t and X ^ (b ^ a) == m
    return assigned


def census(q, table):
    C = Counter(i for y in q for i in partners(y))
    H = Counter()
    all_faces = {}
    for v in range(1 << 15):
        if v.bit_count() & 1:
            a, b = X, 0
            for bit in BITS:
                x = table[v ^ bit]
                a &= x
                b |= x
            H[(a ^ b).bit_count()] += 1
            all_faces[v] = (X ^ (a ^ b), a)
    return (
        {str(k): v for k, v in sorted(Counter(C.values()).items())},
        {str(k): v for k, v in sorted(H.items())},
        all_faces,
    )


MODES = ("parallel", "disjoint", "single", "fixed", "tile", "copies", "triple")
