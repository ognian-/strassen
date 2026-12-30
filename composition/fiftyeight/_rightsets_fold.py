"""Count whole installations, including opposite partial letters."""

from collections import Counter
from itertools import combinations

from ..fiftyfive.otherorigins import build
from ..fiftyseven.rightsets import read
from ..fiftysix.oneslot import BITS, repeat


def panels():
    data = read("fibrecost", 54)["groups"]
    C = read("dispatch", 24)["cells"]
    banks = read("oneslot")["banks"]
    roots = {tuple(q): p for p, L, *_ in banks for q in L}
    raw = {}
    fixed = None
    for drop in roots:
        G, H, _ = build(data, C, drop)
        ok, n = repeat(G, H, C)
        assert ok
        # Every transition into a movable root is a loop at that root.
        # Strip the roots, retaining the actual common rows and group names.
        core = []
        homes = []
        for i, g in enumerate(G):
            row = dict(zip(BITS, H[i], strict=True))
            if tuple(g) not in roots:
                assert all(tuple(G[y]) not in roots for y in row.values())
                core.append((g, [G[y] for y in row.values()]))
                continue
            p = roots[tuple(g)]
            q = p ^ 258
            assert all(y == i for j, y in row.items() if j != q)
            assert G[row[q]][-1] == g[0] | 258 and row[q] != i
            homes.append([g, p, G[row[q]]])
        if fixed is None:
            fixed = core
        assert core == fixed and len(homes) == 27
        raw[drop] = [n, homes]
    dest = {}
    for _, homes in raw.values():
        for g, p, w in homes:
            key = tuple(g)
            assert dest.setdefault(key, (p, w)) == (p, w)
    rows = []
    for r in (3, 4):
        counts = Counter()
        examples = {}
        for selected in combinations(roots, r):
            order = sorted(selected, key=roots.get)
            bills = []
            rights = set()
            for drop in order:
                row = []
                for idx, g in enumerate(v for v in order if v != drop):
                    p, w = dest[g]
                    rights.add((idx, p ^ 258))
                    row.append([g, p, w])
                bills.append([drop, row])
            mixed = len({roots[q] for q in selected}) == 2
            assert len(rights) == r - 1 + mixed
            counts[len(rights)] += 1
            examples[len(rights)] = [bills, sorted(rights)]
        rows.append([r, [[k, n, examples[k]] for k, n in sorted(counts.items())]])
    return {"repeats": [[k, x[0]] for k, x in raw.items()], "lists": rows}
