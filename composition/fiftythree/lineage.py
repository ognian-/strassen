"""One mandatory reduction and its persistent output, over the binary host."""

from functools import cache
from itertools import chain, combinations

from ..fiftyone.persistent import SH, check, children, host, indices, profile
from ..fiftytwo.seams import allstates, project, three
from ..fortynine.shapes import restrict

BASES = (((2, 2), (5, 6)), ((3, 6), (5, 3)))
SEATS = ((20, 19), (33, 23, 32))
PIVOT = 2
STAGES = ((), (1,), (2,), (1, 2))


@cache
def block(n, i, side):
    def term(t):
        for d, key in enumerate(BASES[side], 1):
            t = restrict(SH, (t,), d, key, True)[1][0]
        x, y, z = t
        return (
            x << (12 * i),
            y,
            sum(1 << (j % 4 + 4 * i + 4 * n * (j // 4)) for j in indices(z)),
        )

    return tuple(map(term, host()))


def locals_at(n, i, side):
    return tuple(
        sorted(
            t
            for j, t in enumerate(block(n, i, side))
            if j not in SEATS[side] and j != PIVOT
        )
    )


def mix(p, q):
    x, y, z = p
    u, r, v = q
    assert y == r
    return (x, y, z ^ v), (x ^ u, y, v)


def segment(n, i, j):
    a, d = (block(n, i, 0)[p] for p in SEATS[0])
    b, e, c = (block(n, j, 1)[p] for p in SEATS[1])
    return (*mix(a, b), c, *mix(d, e))


def join(n, ports, side):
    # The pivot exchange is internal to one vertex.
    u, *rest = (block(n, i, side)[PIVOT] for i in ports)
    out = []
    for t in rest:
        u, v = mix(u, t)
        out.append(v)
    return tuple(sorted([u, *out]))


def label_paths():
    # Keep slot sets even when several histories give the same unlabelled state.
    S = segment(2, 0, 1)

    def single(t, stage):
        (u,) = project(2, (t,), stage)[1]
        return u

    original = [block(2, side, side)[j] for side in range(2) for j in SEATS[side]]
    traces = []
    for path in STAGES:
        terms = tuple(single(t, path) for t in S)
        for t in original:
            single(t, path)
        if len(path) < 2:
            assert not list(children(terms))
        traces.append([path, terms, [single(t, path) for t in original]])
    terms = traces[-1][1]
    result = []
    for a in range(2):
        for b in range(2):
            colour = (a, 1 - a, 1, b, 1 - b)
            right = sum(c << i for i, c in enumerate(colour))
            free = []

            def walk(t, steps, right=right, free=free):
                more = False
                for (i, u), (j, v) in combinations(enumerate(t), 2):
                    x, h = u
                    y, k = v
                    D = [d for d in range(3) if x[d] != y[d]]
                    if len(D) != 1:
                        assert D
                        continue
                    d = D[0]
                    z = list(x)
                    z[d] ^= y[d]
                    cross = (not h & right and not k & ~right) or (
                        not h & ~right and not k & right
                    )
                    w = [q for m, q in enumerate(t) if m not in (i, j)] + [
                        (tuple(z), h | k)
                    ]
                    walk(w, steps + [[h, k, d, int(cross)]])
                    more = True
                if not more:
                    assert sorted(q[1] for q in t) == [15, 16]
                    assert sorted(q[0] for q in t) == list(
                        three(2, tuple(sorted(S)))[2][0]
                    )
                    assert any(s[3] for s in steps)
                    free.append(steps)

            walk([(x, 1 << i) for i, x in enumerate(terms)], [])
            # Full separated costs, including the two first-cut optima.
            parts = [
                tuple(sorted(t for i, t in enumerate(S) if colour[i] == c))
                for c in (0, 1)
            ]
            fees = [
                len(u[0]) + len(v[0])
                for u, v in zip(*(three(2, t) for t in parts), strict=True)
            ]
            result.append([a, b, fees, free])
    assert [r[2] for r in result] == [[c] * 3 for c in (3, 3, 5, 4)]
    return [traces, result]


def connected(sh, t):
    return profile(sh, tuple(t)) == [[len(t)]] * 3


def no_interaction(groups):
    # Compare possible individual terms even across incompatible histories.
    tests = 0
    for a, b in combinations(groups, 2):
        tests += len(a) * len(b)
        for k in range(3):
            values = {(t[k - 1], t[k]) for t in a}
            assert all((t[k - 1], t[k]) not in values for t in b)
    return tests


def stars():
    # On a star, port i is coupled to port i+d. A permutation of complete
    # row blocks preserves equality, dual pairing, and every restriction.
    record = []
    for path in STAGES:
        for side in (0, 1):
            for d in (1, 2, 3):
                n = 2 * d
                sh = project(n, (), path)[0]
                footprints = []
                fixed = []
                numbers = []
                for i in range(n):
                    t = locals_at(n, i, side ^ (i >= d))
                    states = allstates(n, t, path)
                    core = tuple(sorted(set.intersection(*map(set, states))))
                    assert connected(sh, core) and all(connected(sh, u) for u in states)
                    fixed.append(core)
                    footprints.append(set(chain.from_iterable(states)))
                    numbers.append([len(states), len(core)])
                pivot = join(n, range(d), side)
                (z,) = allstates(n, pivot, path)
                assert len(z) == d
                assert connected(sh, tuple(chain.from_iterable(fixed[:d])) + z)
                footprints.append(set(z))
                for i in range(d):
                    u, v = (i + d, i) if side else (i, i + d)
                    S = tuple(sorted(segment(n, u, v)))
                    states = allstates(n, S, path)
                    footprints.append(set(chain.from_iterable(states)))
                    assert all(
                        connected(sh, fixed[i] + fixed[i + d] + g) for g in states
                    )
                    numbers.append(len(states))
                record.append([path, side, d, numbers, no_interaction(footprints)])
    return record


def distribute(edges):
    groups = {}
    owners = []
    for k, (i, j) in enumerate(edges):
        for side, x in enumerate([i, j]):
            v = (side, x)
            groups.setdefault(v, []).append(2 * k + side)
            owners.append(v)
    assert max(map(len, groups.values())) <= 3
    return groups, owners


def shear(n, groups, sh, T):
    # On Z add corresponding rows of every other port into the first.
    # On X do the inverse transpose. The other raw supports are retained.
    r, k, h = sh
    assert r == 4 * n
    Q = []
    for x, y, z in T:
        for ports in groups.values():
            i = ports[0]
            m = (x >> (4 * k * i)) & ((1 << (4 * k)) - 1)
            for j in ports[1:]:
                x ^= m << (4 * k * j)
                for c in range(h):
                    z ^= ((z >> (4 * j + c * r)) & 15) << (4 * i + c * r)
        Q.append((x, y, z))
    return tuple(Q)


def build(edges, policy=2, physical=False):
    G, owners = distribute(edges)
    n = len(owners)
    parts = [tuple(sorted(segment(n, i, i + 1))) for i in range(0, n, 2)]
    parts.extend(locals_at(n, i, t[0]) for i, t in enumerate(owners))
    parts.extend(join(n, p, v[0]) for v, p in G.items())
    T = tuple(chain.from_iterable(parts))
    assert len(T) == 40 * n
    if physical:
        for stage in STAGES:
            sh, u = project(n, T, stage)
            raw = shear(n, G, sh, u)
            check(sh, raw)
            assert connected(sh, raw)
            if not stage:
                assert not list(children(raw))
    end = tuple(chain.from_iterable(three(n, v)[policy][0] for v in parts))
    sh = (4 * n, 2, 3)
    assert len(end) == 57 * len(edges)
    end = shear(n, G, sh, end)
    if physical:
        check(sh, end)
        assert connected(sh, end) and not list(children(end))
    shared = [end[2 * i : 2 * i + 2] for i in range(len(edges))]

    # Exactly one two-vertex output per edge.
    def vertices(z):
        return {owners[j % (4 * n) // 4] for j in indices(z)}

    marks = {}
    for i, group in enumerate(shared):
        (q,) = [z for _, _, z in group if len(vertices(z)) == 2]
        marks[i] = q
        assert vertices(q) == {owners[2 * i], owners[2 * i + 1]}
    assert all(len(vertices(z)) == 1 for _, _, z in end[2 * len(edges) :])
    coordinates = []
    for v, p in G.items():
        w = marks[p[0] // 2]
        for j in p[1:]:
            w &= marks[j // 2]
        w = sum(1 << j for j in indices(w) if owners[j % (4 * n) // 4] == v)
        assert w
        assert any(z & w for _, _, z in end[2 * len(edges) :])
        coordinates.append([v, w])
    return end, marks, coordinates


def run(times, inputs):
    log = label_paths()
    rows = stars()
    count = [
        [len(g[0]) for g in three(2, t)]
        for t in (
            locals_at(2, 0, 0),
            locals_at(2, 1, 1),
            tuple(sorted(segment(2, 0, 1))),
        )
    ]
    assert count == [[28] * 3, [25] * 3, [2] * 3]
    samples = []
    for E in (
        [(0, 0)],
        [(0, 0), (0, 1), (1, 1)],
        [(i, j) for i in range(3) for j in range(3)],
    ):
        T, m, c = build(E, physical=True)
        for s in range(2):
            assert build(E, s)[0] == T
        samples.append([E, len(T), list(m.values()), c])
    return {
        "bases": BASES,
        "positions": SEATS,
        "pivot": PIVOT,
        "stages": log,
        "stars": rows,
        "price": count,
        "samples": samples,
    }
