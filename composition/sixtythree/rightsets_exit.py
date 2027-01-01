"""Regenerate the unrestricted-color conflict problem after releasing one exit."""

from collections import Counter, defaultdict
from functools import cache

from ..sixty.rightsets_equations import bits, close, mask, minimum, positions
from ..sixtyone.rightsets_palette import TRIPLE_PINS, cuts, inspect, lv, read, reference
from ._write import emit


def committed(graph, paid, offers):
    # Quotient only after changing one literal outgoing row.
    rt, edge = close(graph, list(paid.values()))
    colors = {j: rt(row[0]) for j, row in paid.items()}
    roots = list(colors.values())
    assert len(set(roots)) == len(colors)
    residual = {
        i: {a: rt(y) for a, y in edge.get(i, row).items()}
        for i, row in graph.items()
        if rt(i) == i
    }
    taps = [(rt(x), c) for x, c in offers]

    @cache
    def ok(S):
        constraints = defaultdict(list)
        for i in positions(S):
            x, c = taps[i]
            constraints[c].append(x)
        names = colors.copy()
        for c, row in constraints.items():
            if c in names:
                row.insert(0, names[c])
            else:
                names[c] = row[0]
        root, _ = close(residual, constraints.values())
        return len({root(v) for v in names.values()}) == len(names)

    return ok


def rebuild(ok, p, base):
    # All old conflicts are retested. A lost clause can hide a larger conflict.
    # Refine the cover until an attained lower bound, then enumerate its whole face.
    one = [j for j in p["alone"] if ok(1 << j)]
    lifted = [j for j, q in enumerate(p["cores"]) if ok(mask(q))]
    if not (one or lifted) and base:
        return [one, lifted, [], *base]
    single = mask(set(p["alone"]) - set(one))
    Q = {mask(q) for j, q in enumerate(p["cores"]) if j not in lifted}
    comp = (1 << 81) - 1
    extra = []
    while True:
        frozen = frozenset(Q)
        R = minimum()(frozen)
        U = comp ^ (single | R)
        d = 81 - U.bit_count()
        if ok(U):
            options = cuts(
                {
                    "alone": positions(single),
                    "cores": [positions(q) for q in sorted(Q)],
                    "drops": positions(single | R),
                },
                0,
            )
            accepted = sorted(mask(A) for A in options if ok(mask(A)))
            assert accepted
            return [one, lifted, extra, d, len(options), accepted]
        for t in bits(U):
            if not ok(U ^ t):
                U ^= t
        assert U not in Q
        extra.append(positions(U))
        Q.add(U)


def run():
    g = lv.extend()
    nodes = sorted(g.nodes)
    W = {v: lv.name(g, v) for v in nodes}
    id = {v: i for i, v in enumerate(nodes)}
    graph = {id[v]: {a: id[y] for a, y in g.next[v].items()} for v in nodes}
    assert len(graph) == 4129 and sum(map(len, graph.values())) == 17679
    paid_ids = sorted({id[v] for D in g.dates for v in D})
    old = read("rightsets_palette", 61)
    out = []
    rows = read("rightsets_eml", 60)["options"][:3]
    for r, p, instance in zip(
        rows, read("rightsets_equations", 60), old["instances"], strict=True
    ):
        paid = defaultdict(list)
        for t in paid_ids:
            paid[r["codes"][W[nodes[t]]]].append(t)
        Q = r["transfer"]["certificate"]["offers"]
        base = rebuild(committed(graph, paid, Q), p, None)
        assert base[:3] == [[], [], []]
        assert base[3] == len(p["drops"]) and base[4] == instance["trials"][0]["size"]
        assert base[5] == sorted(mask(a[0]) for a in instance["trials"][0]["closed"])
        previous = set(base[5])
        new = []
        totals = Counter()
        for j, (t, c) in enumerate(Q):
            det = graph.copy()
            det[t] = {}
            ok = committed(det, paid, Q)
            row = rebuild(ok, p, base[-3:])
            missing = set(row[-1]) - previous
            if row[3] == base[3]:
                assert previous <= set(row[-1])
            totals[row[3], bool(missing)] += 1
            if row[0] or row[1]:
                new.append([j, t, *row[:-1], sorted(missing)])
        out.append(
            {"original": base[-3:], "changing": new, "counts": sorted(totals.items())}
        )
    control = inspect(g, W, reference(g, W, rows[0]["codes"]), TRIPLE_PINS, 14035)
    return {"graph": control, "colors": out}


if __name__ == "__main__":
    emit(run)
