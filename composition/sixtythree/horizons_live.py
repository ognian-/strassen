"""Fix both Boolean live questions before the clock ceiling is known."""

from pysat.solvers import Solver

from ..sixtyone import horizons_prime as P
from ..sixtyone.horizons_stocks import old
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

    cells = []
    for i, j, z in old(63, "horizons_gaps"):
        s = z[0]
        for b, y, u, size, ([t], _) in s["plans"]:
            ids = [
                x
                for x in range(128)
                if ((x + b * 128) in s["ordinary"]) == y
                and (int(R[b][x, j] - R[b][x, i]) in s["dry"]) == u
            ]
            assert len(ids) == size
            good = {}
            for x in ids:
                D, d, _ = menus[b][x]
                assert t in D
                good[d] = D & good.get(d, D)
            cells.append([j, b, y, u, t, good])
    pool = sorted({d for *_, g in cells for d in g})

    def solve(ceilings, width):
        def var(d, p):
            return 1 + 3 * d + p

        def slots(G, word):
            data = []
            for j, b, y, u, t, m in G:
                ans = []
                for prefix in (0, 1):
                    C = [d for d in m if (word[d] > 0) == prefix]
                    if not C:
                        continue
                    v = sorted(
                        set.intersection(*(m[d] for d in C)) - {x for x in range(t + 1)}
                    )
                    if not v:
                        return
                    plans = []
                    for w in {word[d] for d in C}:
                        H = [d for d in C if word[d] == w]
                        L = sorted(
                            set.intersection(*(m[d] for d in H))
                            - {x for x in range(v[0] + 1)}
                        )
                        if not L:
                            return
                        plans.append([w, L[0]])
                    ans.append([prefix, v[0], plans])
                data.append([j, b, y, u, t, ans])
            return data

        boards = [g for g in cells if g[0] in ceilings]
        with Solver(name="g3") as S:
            for d in pool:
                S.add_clause([var(d, p) for p in range(width)])
                for p in range(width):
                    for q in range(p):
                        S.add_clause([-var(d, p), -var(d, q)])
            cuts = 0
            while S.solve():
                M = set(S.get_model())
                key = {d: next(p for p in range(width) if var(d, p) in M) for d in pool}
                for *lhs, g in boards:
                    if slots([[*lhs, g]], key):
                        continue
                    H = g.copy()
                    for d in g:
                        Q = {i: u for i, u in H.items() if i != d}
                        if not slots([[*lhs, Q]], key):
                            H = Q
                    S.add_clause([-var(d, key[d]) for d in H])
                    cuts += 1
                    break
                else:
                    return [width, cuts, sorted(key.items()), slots(boards, key)]
            return [width, cuts]

    H = [11, 12, 13, 14]
    return [[q, [solve(q, b) for b in (2, 3)]] for q in [H, *[[i] for i in H]]]


if __name__ == "__main__":
    emit(run)
