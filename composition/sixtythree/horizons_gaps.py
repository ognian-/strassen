"""Does measuring the complete increment suffice?"""

from itertools import product

from pysat.solvers import Solver

from ..sixtyone import horizons_prime as P
from ._write import emit


def run():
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
        assert g["date"] == 31
        B = []
        for j in range(128):
            delta = int(r[j, v] - r[j, u])
            l, h = int(a[j, 31]), int(b[j, 31])
            D = set(range(l, 65 if h == 63 else h + 3))
            if (l, h) == (31, 33):
                D.remove(32 + delta % 3)
            B.append((D, delta, (l, h) == (31, 33)))
        menus.append(B)

    def query(i, j, tag):
        vals = [(r[:, j] - r[:, i]).tolist() for r in R]

        def y(b, x):
            return 1 + 128 * b + x

        def z(b, x):
            return 300 + vals[b][x]

        def plan(b, cell):
            def common(ids, start, n):
                if not n:
                    return []
                D = set.intersection(*(menus[b][x][0] for x in ids))
                Q = [u for u in sorted(D) if u > start]
                if 64 in Q:
                    Q.extend([64] * 2)
                return Q[:n] if len(Q) >= n else None

            initial = common(cell, -1, 1)
            if initial is None:
                return
            jobs = {}
            for x in cell:
                _, d, g = menus[b][x]
                key = (d, g) if tag else d
                jobs.setdefault(key, []).append(x)
            pairs = []
            for key, ids in jobs.items():
                sub = common(ids, min(63, initial[-1]), 2)
                if sub is None:
                    return
                pairs.append([key, sub])
            return [initial, pairs]

        with Solver(name="g3") as S:
            for b, p in enumerate(tables):
                S.add_clause([y(b, 0)])
                for l, h in p:
                    for date in (True, False):
                        H = (
                            lx.adv.graph(l[:, :j], h[:, :j])
                            if date
                            else lx.adv.graph(l, h)
                        )
                        for x, u in enumerate(H):
                            for q in lx.adv.vertices(u & ((1 << x) - 1)):
                                for s in (1, -1):
                                    line = [s * y(b, x), s * y(b, q)]
                                    if date:
                                        S.add_clause(line)
                                    else:
                                        for t in (1, -1):
                                            S.add_clause(
                                                line + [t * z(b, x), t * z(b, q)]
                                            )
            reasons = []
            cuts = 0
            while S.solve():
                m = set(S.get_model())
                cells = []
                ok = True
                for b in range(2):
                    for a, c in product(range(2), repeat=2):
                        U = [
                            x
                            for x in range(128)
                            if (y(b, x) in m) == a and (z(b, x) in m) == c
                        ]
                        if not U:
                            continue
                        good = plan(b, U)
                        if good:
                            cells.append([b, a, c, len(U), good])
                            continue
                        for q in U.copy():
                            sub = [x for x in U if x != q]
                            if sub and not plan(b, sub):
                                U = sub
                        jobs = [r(b, x) for x in U for r in (y, z)]
                        reasons.append([b, U])
                        S.add_clause([-k if k in m else k for k in jobs])
                        cuts += 1
                        ok = False
                if ok:

                    def ones(v, m=m):
                        return sorted({q for q in v if q in m})

                    return {
                        "tag": tag,
                        "cuts": cuts,
                        "ordinary": [v - 1 for v in ones(range(1, 257))],
                        "dry": [
                            v - 300
                            for v in ones(z(b, x) for b in range(2) for x in range(128))
                        ],
                        "plans": cells,
                    }
            return {"reasons": reasons}

    return [
        [i, j, [query(i, j, h) for h in [False, True]]]
        for i, j in [(1, 11), (2, 12), (1, 13), (0, 14)]
    ]


if __name__ == "__main__":
    emit(run)
