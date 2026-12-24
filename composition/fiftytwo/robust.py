"""Compulsory exchanges on two-coloured graphs with three edge colours."""

from functools import cache
from itertools import chain, combinations, product

from ..fiftyone.persistent import check, children, host, indices, profile
from .path import costs, guarantee
from .seams import allstates, project, three

ACTIVE = (3, 34, 12)
BRIDGE = (2, 8, 20)
REST = tuple(i for i in range(40) if i not in ACTIVE + BRIDGE)


def change(x, y, z):
    # Apply one shear and its inverse transpose on the inner spaces.
    for j in range(4):
        x ^= ((x >> (j * 3 + 2)) & 1) << (j * 3 + 1)
    return x, y ^ (((y >> 4) & 15) << 8), z


@cache
def block(n, i, side):
    return tuple(
        (
            x << (12 * i),
            y,
            sum(1 << (j % 4 + 4 * i + 4 * n * (j // 4)) for j in indices(z)),
        )
        for x, y, z in ((change(*t) for t in host()) if side else host())
    )


def parts(sides, edges):
    n = len(sides)
    rows = [block(n, i, d) for i, d in enumerate(sides)]
    used = set()
    pairs = set()
    for i, j, c in edges:
        assert i < j and (i, j) not in pairs and sides[i] != sides[j]
        pairs.add((i, j))
        for k in (i, j):
            assert 0 <= c < 3 and (k, c) not in used
            used.add((k, c))
        for tag, lst in (("A", ACTIVE), ("B", BRIDGE)):
            # Active term p survives the inner cut on side 1 only for colour 2.
            u, v = (i, j) if sides[i] == (tag == "A" and c == 2) else (j, i)
            h = lst[c]
            x, y, z = rows[u][h]
            w, r, b = rows[v][h]
            assert y == r
            yield (tag + "2", i, j, c), tuple(sorted(((x, y, z ^ b), (x ^ w, y, b))))
    for i, T in enumerate(rows):
        yield ("O", i, i, -1), tuple(sorted(T[k] for k in REST))
        for c in range(3):
            if (i, c) not in used:
                yield ("A", i, i, c), (T[ACTIVE[c]],)
                yield ("B", i, i, c), (T[BRIDGE[c]],)


def pieces(n):
    for (tag, i, _j, _c), t in parts(
        tuple(i % 2 for i in range(n)), [(i, i + 1, i % 2) for i in range(n - 1)]
    ):
        yield (tag, i), t


def star(side, mask):
    sides = (side,) + (1 - side,) * 3
    edges = [(0, c + 1, c) for c in indices(mask)]
    return [(g, t) for g, t in parts(sides, edges) if g[1] == 0]


ROUTES = ((), (1,), (2,), (1, 2))


@cache
def states(t, path):
    return tuple(sorted(allstates(4, t, path)))


@cache
def anchor(side, i, path):
    s = tuple(sorted(block(4, i, side)[k] for k in REST))
    return tuple(sorted(set.intersection(*map(set, states(s, path)))))


def check_stars():
    # A vertex has at most three incident edges. Number its neighbours by
    # edge colour. Different blocks can be freely permuted on the row axis.
    log = []
    from ..fiftyone.persistent import SH

    for side in range(2):
        check(SH, tuple(sorted(block(1, 0, side))))
        for path in ROUTES:
            sh, _ = project(4, (), path)

            def connected(v, sh=sh):
                return profile(sh, v) == [[len(v)]] * 3

            root = anchor(side, 0, path)
            assert connected(root)
            if path == (1, 2):
                assert project(4, (block(4, 0, side)[0],), path)[1][0] in root
            core, leaf, edges = {}, [], []
            checks = 0
            for mask in range(8):
                V = star(side, mask)
                footprints = []
                for (tag, i, j, c), t in V:
                    R = states(t, path)
                    footprints.append(set(chain.from_iterable(R)))
                    if mask not in (0, 7) or (tag == "O" and mask):
                        continue
                    prices = [len(g[0]) for g in three(4, t)]
                    if tag == "O":
                        assert all(connected(q) for q in R)
                        core = [len(R), len(root), prices]
                        assert prices == [[24, 23, 22], [25, 24, 24]][side]
                    elif tag in ("A", "B"):
                        assert len(R) == 1 and connected(root + R[0])
                        alive = int(tag == "B" or side == (c == 2))
                        assert prices == [alive] * 3
                        leaf.append([tag, c, len(R[0]), prices])
                    else:
                        base = root + anchor(1 - side, j, path)
                        if tag == "A2":
                            link = next(
                                u
                                for (name, _i, _j, k), u in V
                                if k == c and name == "B2"
                            )
                            base += project(4, link, path)[1]
                            assert prices == [1] * 3
                            assert sorted(map(len, R)) == ([1, 2] if 1 in path else [2])
                            if 1 in path:
                                middle = project(4, t, path)[1]
                                assert (
                                    len(middle) == 2 and middle[0][:2] == middle[1][:2]
                                )
                                assert middle[0][2] != middle[1][2]
                        else:
                            assert prices == [2] * 3 and list(map(len, R)) == [2]
                        assert all(connected(base + q) for q in R)
                        edges.append([tag, c, sorted(map(len, R)), prices])
                for a, b in combinations(footprints, 2):
                    checks += len(a) * len(b)
                    assert not any(
                        sum(i == j for i, j in zip(x, y)) >= 2 for x, y in product(a, b)
                    )
            log.append([side, path, core, leaf, edges, checks])
    return log


def mixed(n, E, u):
    left = right = 0
    for h, (i, j, _c) in enumerate(E):
        if u >> h & 1:
            left |= (1 << i) | (1 << j)
        else:
            right |= (1 << i) | (1 << j)
    return (left & right).bit_count()


def width(n, E):
    # All edge subsets, with certificate order, on the small controls.
    R = {0: (0, ())}
    for v in range(1, 1 << len(E)):
        k = mixed(n, E, v)
        x, H = min(R[v ^ (1 << h)] for h in indices(v))
        R[v] = max(k, x), H + (next(h for h in indices(v) if h not in H),)
    return R[(1 << len(E)) - 1]


def control(sides, E, order=None):
    from ..fiftyone.path import live

    n = len(sides)
    rows = list(parts(sides, E))
    T = tuple(sorted(chain.from_iterable(t for _, t in rows)))
    assert not list(children(T))
    for p in ROUTES:
        sh, t = project(n, T, p)
        check(sh, t)
        assert profile(sh, t) == [[len(t)]] * 3
    if order is None:
        w, H = width(n, E)
    else:
        H = tuple(order)
        assert sorted(H) == list(range(len(E)))
        # This is the actual width of the chosen order, not a minimum.
        w = max(mixed(n, E, sum(1 << h for h in H[:i])) for i in range(len(E)))
    logs = []
    for d, goal in enumerate([29 * n, 28 * n, 27 * n + sum(sides)]):
        U = tuple(sorted(chain.from_iterable(three(n, v)[d][0] for _, v in rows)))
        assert len(U) == goal and not list(children(U))
        check(sh, U)
        assert profile(sh, U) == [[len(U)]] * 3
        singles = [[] for _ in sides]
        pairs = {}
        for _, _, m in U:
            owners = tuple(sorted({i % (4 * n) // 4 for i in indices(m)}))
            if len(owners) == 1:
                singles[owners[0]].append(m)
            else:
                assert len(owners) == 2 and owners not in pairs
                pairs[owners] = m
        assert set(pairs) == {(i, j) for i, j, _ in E}
        local = [
            project(n, (block(n, i, d0)[0],), (1, 2))[1][0][2]
            for i, d0 in enumerate(sides)
        ]
        for (i, j), m in pairs.items():
            for a in (i, j):
                assert local[a] in singles[a] and m & local[a]
        seq = []
        visited = set()
        for h in H:
            i, j, _ = E[h]
            for a in (i, j):
                if a not in visited:
                    seq.extend(singles[a])
                    visited.add(a)
            seq.append(pairs[i, j])
        assert sorted(seq) == sorted(t[2] for t in U)
        sizes = [live(seq, k) for k in (1, 2)]
        assert all(w + 1 <= s <= 12 * (w + 2) + k for k, s in enumerate(sizes, 1))
        logs.append([goal, sizes])
    return [sides, E, w, H, logs]


def run(times, inputs):
    from ._torus import examples

    log = check_stars()
    paths = []
    for n in (1, 2, 3, 4, 8, 16):
        data = costs(n, pieces)
        assert [x[0] for x in data] == [29 * n, 28 * n, 27 * n + n // 2]
        paths.append([n, data])
    templates = guarantee(pieces)
    assert max(r[-2] for r in templates) <= 6
    # A path, an even cycle, complete bipartite graph and the cube.
    trials = []
    for n in (6, 8):
        line = [(i, i + 1, i % 2) for i in range(n - 1)]
        cycle = line + [(0, n - 1, 1)]
        for E in (line, cycle):
            trials.append(control([i % 2 for i in range(n)], E))
    trials.append(
        control(
            [0] * 3 + [1] * 3,
            [(i, j + 3, (i + j) % 3) for i, j in product(range(3), repeat=2)],
        )
    )
    trials.append(
        control(
            [i.bit_count() % 2 for i in range(8)],
            [
                (i, i ^ (1 << c), c)
                for i, c in product(range(8), range(3))
                if not i >> c & 1
            ],
        )
    )
    local = [project(1, (host()[j],), (1, 2))[1][0][2] for j in (0, *BRIDGE)]
    assert all(local[0] & v for v in local[1:])
    return {
        "core": REST,
        "active": ACTIVE,
        "bridge": BRIDGE,
        "stars": log,
        "graphs": trials,
        "masks": local,
        "paths": paths,
        "templates": templates,
        "torus": examples(control),
    }
