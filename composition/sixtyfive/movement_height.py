"""One compulsory height after reopening the entire menu of reference words."""

from fractions import Fraction as Q
from itertools import combinations, pairwise

from ..sixtyfour import movement_strip as o
from ._write import emit

m = o.m
z = m.z
U = "011101111111011"


def alternatives(cells, x):
    return sorted({u for a, b, u, j in m.allowed(cells) if a < x < b})


def force(cells):
    d = Q(1, 10000)
    wider = o.expand(cells, d)
    rights = m.allowed(wider)
    cut = sorted(
        {
            Q("1.732"),
            Q("1.762"),
            *(
                v
                for a, b, u, j in rights
                for v in (a, b)
                if Q("1.732") < v < Q("1.762")
            ),
            *(
                v
                for x, t, a, b in z.library().values()
                for v in (a, b)
                if Q("1.732") < v < Q("1.762")
            ),
        }
    )
    fits = []
    for a, b in pairwise(cut):
        q = (a + b) / 2
        if {u for l, h, u, _ in rights if l < q < h} == {U}:
            fits.append([len(z.rivals(q, q, U)), a, b])
    rivals, a, b = max(fits)
    q = (a + b) / 2
    pts = o.outputs(o.read("observations_digits", 61)["tails"])
    old = o.read("movement_strip", 64)
    import numpy as np

    fats = {
        y: sorted(set(row.values()))
        for y, row in pts.items()
        if len(set(row.values())) == 7
    }
    assert len(fats) == 12
    early = {}
    witnesses = {}
    local = []
    refusals = []

    def visit(a, b, u):
        t = z.library()[u]
        nr = len(u)
        tests = tuple(z.rivals(Q(a), Q(b), u))
        assert not any((4096 * y) % (1 << j) for j, y, _ in tests)
        cand = np.flatnonzero(z.weights(nr) == t[1])
        cache = {}

        def off(v):
            if v not in cache:
                V = 1 + 8 * v
                d = cand
                for j, y, c in tests:
                    d = d[z.weights(j)[(d + V * y) & ((1 << j) - 1)] < c]
                assert len(d)
                cache[v] = frozenset(map(int, (d - V * t[0]) & ((1 << nr) - 1)))
            return cache[v]

        return off

    seen = set()
    for rivals, a, b in sorted(fits, reverse=True):
        q = (a + b) / 2
        tests = tuple(z.rivals(q, q, U))
        if tests in seen:
            continue
        seen.add(tests)
        off = visit(q, q, U)
        for y, S in fats.items():
            row = pts[y]
            for i, j in combinations(row, 2):
                if not off(row[i]) & off(row[j]):
                    early.setdefault((i, j), [y, row[i], row[j], str(q)])
            edges = [
                (i, j)
                for i, j in combinations(range(7), 2)
                if not off(S[i]) & off(S[j])
            ]
            for i, j in edges:
                witnesses.setdefault((y, i, j), [str(q), U])
            clique = (
                max(
                    (
                        (len(g), list(g))
                        for t in (5, 6, 7)
                        for g in combinations(range(7), t)
                        if all(e in edges for e in combinations(g, 2))
                    ),
                    default=(0, []),
                )
                if len(edges) >= 10
                else (0, [])
            )
            local.append([*clique, y, str(q), len(edges)])
    print("forced", len(early), max(local), len(witnesses), flush=True)
    assert len(early) == 28
    broad = [
        (Q(a, 10000), Q(b, 10000)) for a, b in o.read("movement_fifteen", 62)["cells"]
    ]
    no_cut = []

    def clash(a, b, u):
        off = visit(a, b, u)
        win = []
        for y, S in fats.items():
            shared = next(
                (
                    [i, j, min(off(i) & off(j))]
                    for i, j in combinations(S, 2)
                    if off(i) & off(j)
                ),
                None,
            )
            if shared is None:
                return y
            win.append([y, *shared])
        return win

    for i, (_, _, lo, hi, u, _, _, rank) in enumerate(old["charts"]):
        a, b = Q(lo), Q(hi)
        x = clash(a, b, u)
        if isinstance(x, list):
            no_cut.append([i, len(x), x[0]])
            continue
        crossings = sorted(
            {
                a,
                b,
                *(
                    t
                    for v, (_, _, l, h) in z.library().items()
                    if v[0] == u[0] and len(v) <= len(u) and v != u
                    for t in (l, h)
                    if a < t < b
                ),
            }
        )
        cuts = [a, *((l + h) / 2 for l, h in pairwise(crossings)), b]
        eps = min(y - x for x, y in pairwise(cuts)) / 3
        sub = []
        for l, h in pairwise(cuts):
            g, e = max(a, l - eps), min(b, h + eps)
            p = clash(g, e, u)
            sub.append([str(g), str(e), p if isinstance(p, int) else p[0]])
        y = x
        off = visit(a, b, u)
        F = [sorted(off(v)) for v in fats[y]]
        right = m.allowed(wider)
        forced = sorted({w for a1, b1, w, k in right if a1 < (a + b) / 2 < b1})
        print(
            "bad chart",
            i,
            x,
            forced,
            [j for j in sub if isinstance(j[2], int)],
            flush=True,
        )
        refusals.append([i, x, fats[y], F, sub])
    best = max((sum(h == y for h, i, j in witnesses), y) for y in fats)
    return {
        "early": [[i, j, *v] for (i, j), v in sorted(early.items())],
        "late": best,
        "panel": sorted(fats.items()),
        "witnesses": [[i, j, *v] for (y, i, j), v in witnesses.items() if y == best[1]],
        "fixed": no_cut,
        "splits": refusals,
        "strong": sorted(local, reverse=True)[:5],
        "refs": alternatives(broad, Q(max(local)[3])),
        "forced": len(fits),
    }


def boundary(cells, data):
    words = {r["sample"]["trail"][0][0] for r in data["entries"]}
    R = m.allowed(cells)
    _, needs = m.compulsory(cells, R)
    removed = [m.shrink(needs, set(range(6)) - {j}) for j in range(6)]
    assert all(not x for x in removed)
    grid = []
    for h in (
        17100,
        17400,
        17500,
        17600,
        17700,
        17800,
        17900,
        17957,
        17958,
        17959,
        17960,
        17970,
        18000,
    ):
        M = cells[:-1] + [(cells[-1][0], Q(h, 10000))]
        try:
            N = m.allowed(M)
            req, _ = m.compulsory(M, N)
            free = m.solve(req)
            W = words | set(m.solve([row for row in req if not row & words]))
        except AssertionError as e:
            grid.append([h, None, str(e)])
            continue
        try:
            cert = m.certify(M, W, N)
            chart = len(cert)
        except (AssertionError, ValueError):
            chart = None
        grid.append([h, len(free), len(W), chart])
    print("grid", grid, flush=True)
    starts = []
    seed = o.read("movement_entry", 58)["entrance"]["progressions"][-1][2][0][0]
    for row in data["entries"]:
        w = row["entry"]
        n = len(w)
        P, _, k, r = z.old.evolve(w, seed, 39)[1][-1]
        height = Q(P, 1 << n)
        choices = []
        for u, (x, t, a, b) in z.library().items():
            if u[0] == "1" or not a < height < b or len(u) > 15:
                continue
            val = z.old.weights(len(u))[
                (pow(3, k, 1 << len(u)) * x + r) % (1 << len(u))
            ]
            if val >= t:
                choices.append([len(u), u, int(u.count("1") - val)])
        chosen = [v for v in choices if v[0] == min(q[0] for q in choices)]
        print("entry", n, chosen, flush=True)
        starts.append([n, str(height), chosen, len(row["free"][1])])
    return {"remove": removed, "entry": starts, "sweep": grid}


def run():
    data = o.read("movement_fifteen", 62)
    full = [(Q(a, 10000), Q(b, 10000)) for a, b in data["cells"]]
    cells = [full[i] for i in o.KEEP]
    return {"forced": force(cells), "boundary": boundary(cells, data)}


if __name__ == "__main__":
    emit(run)
