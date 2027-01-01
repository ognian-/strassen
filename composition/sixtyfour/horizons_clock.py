"""One fixed residue observation, two conditional release dates, four ceilings."""

from itertools import product

from pysat.solvers import Solver

from ..sixtyone import horizons_prime as P
from ._write import emit

WINDOWS = ((1, 11), (2, 12), (1, 13), (0, 14))


def board():
    lx = P.lx
    word = lx.register()
    R = [lx.adv.windows(word, i) for i in (73728, 90112)]
    tables = [
        [
            (a, b)
            for h, k in ((64, 33), (128, 64))
            for c, a, b in [lx.adv.boxes(r, h, k, 2)]
        ]
        for r in R
    ]
    gaps = [P.gap(p, r) for p, r in zip(tables, R, strict=True)]
    menus = []
    for p, r, g in zip(tables, R, gaps, strict=True):
        a, b = p[0]
        u, v = g["read"]
        B = []
        for j in range(128):
            delta = int(r[j, v] - r[j, u])
            l, h = int(a[j, 31]), int(b[j, 31])
            D = set(range(l, 65 if h == 63 else h + 3))
            if (l, h) == (31, 33):
                D.remove(32 + delta % 3)
            B.append((D, delta))
        menus.append(B)
    blocks = []
    for j, (i, k) in enumerate(WINDOWS):
        vals = [(r[:, k] - r[:, i]).tolist() for r in R]
        edges = []
        for b, p in enumerate(tables):
            for l, h in p:
                for early in (0, 1):
                    H = lx.adv.graph(l[:, :k] if early else l, h[:, :k] if early else h)
                    for x, u in enumerate(H):
                        for q in lx.adv.vertices(u & ((1 << x) - 1)):
                            edges.append((b, x, q, early))
        blocks.append((vals, edges))
    return menus, blocks


def test(data, mod, indices=range(4), width=4):
    menus, blocks = data

    def var(i, b, x):
        return 1000 * (i + 1) + 128 * b + x

    def dry(i, b, x):
        return 1000 * (i + 1) + 300 + blocks[i][0][b][x]

    def live(b, x, k):
        return 1 + 2 * (menus[b][x][1] % mod) + k

    def check(b, U, model):
        if not U:
            return []

        def date(V, t):
            W = set.intersection(*(menus[b][x][0] for x in V))
            return min((a for a in W if a > t), default=None)

        a = date(U, -1)
        if a is None:
            return
        out = []
        for c in (0, 1):
            ids = [x for x in U if (live(b, x, 0) in model) == c]
            if not ids:
                continue
            q = date(ids, min(a, 63))
            if q is None:
                return
            z = []
            for e in (0, 1):
                V = [x for x in ids if (live(b, x, 1) in model) == e]
                if not V:
                    continue
                h = date(V, min(q, 63))
                if h is None:
                    return
                z.append([e, h])
            out.append([c, q, z])
        return [a, out]

    reasons = []
    with Solver(name="g3") as S:
        for i in indices:
            for b in (0, 1):
                S.add_clause([var(i, b, 0)])
            S.add_clause([dry(i, 0, 0)])
            for b, x, q, early in blocks[i][1]:
                for s in (1, -1):
                    line = [s * var(i, b, x), s * var(i, b, q)]
                    if early:
                        S.add_clause(line)
                    else:
                        for t in (1, -1):
                            S.add_clause(line + [t * dry(i, b, x), t * dry(i, b, q)])
        for r in range(mod):
            x = 1 + 2 * r
            if width == 3:
                S.add_clause([x, -x - 1])
            else:
                S.add_clause([x, -x])
            S.add_clause([x + 1, -x - 1])
        while S.solve():
            m = set(S.get_model())
            report = []
            cuts = 0
            for i in indices:
                plans = []
                for b, y, z in product(range(2), repeat=3):
                    U = [
                        x
                        for x in range(128)
                        if (var(i, b, x) in m) == y and (dry(i, b, x) in m) == z
                    ]
                    if not U:
                        continue
                    p = check(b, U, m)
                    if p:
                        plans.append([b, y, z, len(U), p])
                        continue
                    for x in U.copy():
                        ids = [a for a in U if a != x]
                        if ids and not check(b, ids, m):
                            U = ids
                    fixed = sorted(
                        {
                            n
                            for x in U
                            for n in (
                                var(i, b, x),
                                dry(i, b, x),
                                live(b, x, 0),
                                live(b, x, 1),
                            )
                        }
                    )
                    S.add_clause([-n if n in m else n for n in fixed])
                    cuts += 1
                    reasons.append([i, b, U, [n for n in fixed if n in m]])
                report.append(
                    [
                        i,
                        [
                            128 * b + x
                            for b, x in product(range(2), range(128))
                            if var(i, b, x) in m
                        ],
                        sorted(
                            {
                                d
                                for block in blocks[i][0]
                                for d in block
                                if 1000 * (i + 1) + 300 + d in m
                            }
                        ),
                        plans,
                    ]
                )
            if not cuts:
                return {
                    "m": mod,
                    "width": width,
                    "names": [
                        2 * (1 + 2 * r in m) + (2 + 2 * r in m) for r in range(mod)
                    ],
                    "runs": report,
                    "cuts": len(reasons),
                }
        return {"m": mod, "width": width, "cuts": len(reasons), "first": reasons[:2]}


def run():
    data = board()
    out = []
    for width in (4, 3):
        q = []
        for m in range(2, 50):
            t = test(data, m, width=width)
            q.append(t)
            if "runs" in t:
                break
        assert "runs" in t
        out.append(q)
    return {
        "shared": out,
        "separate": [
            [test(data, m, [i]) for i in range(4)]
            for m in range(2, out[0][-1]["m"] + 1)
        ],
    }


if __name__ == "__main__":
    emit(run)
