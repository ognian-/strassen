"""Delay committing to a spare budget on the minimum-change wire menu."""

from itertools import combinations

from ..fortyseven.common import get
from .wirecycle import rows

REQUIRES = ("wirecycle", "wirebills")


def groups(inputs):
    z = get("wirecycle", inputs)
    initial = []
    for mask, m, r, _ in z["records"]:
        if m == 6:
            for j in rows(mask):
                if j >= 14:
                    initial.append((mask, mask ^ (1 << j), 0, 1, r))
    return z["projected"], [initial] + [
        r["portfolio"] for r in get("wirebills", inputs) if r["portfolio"]
    ]


def cases(V):
    yield "direct", V
    eligible = [[u for u in g if not u[2]] for g in V]
    yield "single", eligible
    lowest = [min(u[3:] for u in g) for g in eligible]
    yield (
        "best",
        [[u for u in g if u[3:] == v] for g, v in zip(eligible, lowest, strict=True)],
    )


def joint(G):
    # The four fixed duplicate addresses are added outside.
    menus = [sorted({v[0] for v in g}) for g in G]
    panels = [
        [sum(1 << j for j, z in enumerate(group) if z >> k & 1) for k in range(39)]
        for group in menus[1:]
    ]
    samples = []
    for bill in range(15, -1, -1):
        possible = set()
        for m in menus[0]:
            for bits in combinations(rows(m), bill):
                possible.add(sum(1 << j for j in bits))
        result = None
        n = 0
        for p in sorted(possible):
            selection = []
            for g, F in zip(menus[1:], panels, strict=True):
                x = (1 << len(g)) - 1
                for j in rows(p):
                    x &= F[j]
                    if not x:
                        break
                if not x:
                    break
                selection.append(g[(x & -x).bit_length() - 1])
            if len(selection) == len(panels):
                n += 1
                if result is None:
                    result = [p, [next(u for u in menus[0] if p & u == p)] + selection]
        samples.append([bill, len(possible), n])
        if n:
            return {"reads": bill + 4, "trials": samples, "example": result}


def nested(G, require_pivot):
    # Only the three budgets with exactly five new projected addresses.
    counts = {}
    for m, p, *_ in G[0]:
        counts[m, p] = (1, [(m, p)])
    paths = [len(counts)]
    for group in G[1:]:
        next_layer = {}
        for m, p, *_ in group:
            val = 0
            witness = None
            for (prev, q), (n, w) in counts.items():
                if prev & m == prev and (not require_pivot or (p ^ q).bit_count() == 2):
                    val += n
                    if witness is None:
                        witness = w + [(m, p)]
            if val:
                next_layer[m, p] = (val, witness)
        counts = next_layer
        paths.append(sum(n for n, _ in counts.values()))
    return {
        "paths": paths,
        "example": min((w for _, w in counts.values()), default=None),
    }


def run(times, inputs):
    U, V = groups(inputs)
    result = []
    assert len(V) == 4
    for name, G in cases(V):
        result.append(
            {
                "test": name,
                "lengths": [[len(g), len({r[0] for r in g})] for g in G],
                "all": joint(G),
                "late": nested(G[1:], False),
                "single_change": nested(G[1:], True),
            }
        )
    return {"projected": U, "records": result}
