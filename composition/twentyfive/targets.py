"""State of a pending nonlinear action with and without a public source."""

from collections import defaultdict, Counter
from ..twentyfour.targets import expand, factor, apply, permute, run as replay
from .common import get

ID = tuple(range(16))


def unpack(n):
    fa, b = divmod(n, 40320)
    flip, a = divmod(fa, 40320)
    return tuple(x + 8 * (j ^ flip) for j, d in enumerate((a, b)) for x in expand(d))


def pack(t):
    return (t[0] // 8 * 40320 + factor([x % 8 for x in t[:8]])) * 40320 + factor(
        [x % 8 for x in t[8:]]
    )


def after(t, v):
    return tuple(t[x] for x in v)


def size(gens):
    # Schreier generators for successive point stabilizers.
    def sift(generators):
        table = {}
        for g in generators:
            for i in ID:
                if i == g[i]:
                    continue
                key = i, g[i]
                if key not in table:
                    table[key] = tuple(g.index(j) for j in ID)
                    yield g
                    break
                g = after(table[key], g)

    chain = []
    while gens:
        x = next(i for i in ID if any(t[i] != i for t in gens))
        orbit = {x: ID}
        todo = [x]
        for u in todo:
            for t in gens:
                if t[u] not in orbit:
                    orbit[t[u]] = after(t, orbit[u])
                    todo.append(t[u])
        inv = {j: tuple(t.index(i) for i in ID) for j, t in orbit.items()}
        chain.append([x, len(orbit)])
        gens = set(
            sift(
                after(inv[t[j]], after(t, s))
                for j, s in orbit.items()
                for t in sorted(gens)
            )
        )
    return chain


def run(times, inputs):
    panel = get("targets")
    old = replay(times, inputs)
    assert old["dictionary"] == panel["dictionary"]
    edges = defaultdict(set)
    for a, b, p, d, i, *_ in panel["records"]:
        u = permute(p, a), permute(p, b)
        assert after(unpack(d), unpack(i)) == ID
        edges[a, b].add((u, d))
        edges[u].add(((a, b), i))
    actions = set()
    by = []
    for base in sorted(edges):
        cur = {base: ID}
        todo = [base]
        for point in todo:
            for dest, n in sorted(edges[point]):
                t = after(unpack(n), cur[point])
                if dest not in cur:
                    cur[dest] = t
                    todo.append(dest)
                assert cur[dest] == t
        row = [[*k, pack(v)] for k, v in sorted(cur.items())]
        by.append([*base, row])
        actions.update(cur.values())
    # If successive edits must be composable their product belongs to
    # the small action table. Check every allowed transition literally.
    unique = sorted(map(pack, actions))
    assert len({tuple(apply(d, i) for i in range(2450)) for d in unique}) == len(unique)
    links = set()
    for a, b, row in by:
        for x, y, j in row:
            for dest, d in edges[x, y]:
                links.add((j, d, pack(after(unpack(d), unpack(j)))))
    assert all(
        all(apply(d, apply(j, i)) == apply(w, i) for i in range(2450))
        for j, d, w in links
    )
    gens = set(map(unpack, panel["dictionary"]))
    chain = size(gens)
    return dict(
        by=by,
        unique=unique,
        links=sorted(links),
        chain=chain,
        swaps=any(t[0] >= 8 for t in gens),
        vertices=Counter(len(r) for a, b, r in by),
        controls=[len(panel["records"]), len(panel["dictionary"]), len(panel["paths"])],
    )
