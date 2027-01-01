"""Smallest physical middle menu with permanently fixed seed."""

from collections import defaultdict
from functools import lru_cache
from itertools import combinations

from ..sixtyone import horizons_roster as R
from ._write import emit


def run():
    pur = R.pur
    data = pur.past(54, "priorityclauses")
    E, _ = pur.letters(
        "recent", data, [pur.expand(q, len(data["marks"])) for q in data["parts"]]
    )
    raw, sig, _, arrive = pur.alphabets()
    K = list(E)
    bills = R.tariff()["plans"]
    origins = sorted({(g, i) for _, _, plan in bills for g, c, i in plan})
    src = sorted({i for g, i in origins})

    @lru_cache(None)
    def near(r, a):
        return min(
            (len(pur.swaps(raw[r], raw[i])), i) for i, t in enumerate(sig) if t == a
        )

    def build(F, weak, seed):
        U = pur.union(K[i] for i in F)
        P = pur.private(tuple(K[i] for i in F))
        R = P[2] & ~K[weak]
        useful = [
            (j, a, m)
            for j, x in enumerate(K)
            for a, m, t in E[x]
            if t == seed and (t, m) in arrive
        ]
        menus = sorted({m for j, a, m in useful})
        by = defaultdict(list)
        for j, a, m in useful:
            if K[j] & ~U:
                assert not R & ~K[j]
            for r in src:
                d, i = near(r, a)
                if d <= 3:
                    by[m, r].append([j, m, i, d])
        demand = []
        for g in range(6):
            mandatory = P[g] if g != 2 else P[g] & K[weak]
            sets = [
                (j, m) for j, a, m in useful if mandatory & ~K[j] and K[j] & (R | ~U)
            ]
            demand.append(sorted({m for j, m in sets}))

        @lru_cache(None)
        def trial(menu):
            allrows = {r: [a for m in menu for a in by[m, r]] for r in src}
            X = {r: {} for r in src}
            for r, v in allrows.items():
                for item in v:
                    if y := K[item[0]] & ~U:
                        X[r].setdefault(y, item)
            S = sorted(set.intersection(*(set(M) for M in X.values())))
            neutral = [
                next((v for v in row if not K[v[0]] & (~U | P[2])), None)
                for row in allrows.values()
            ]
            first = []
            for g, r in origins:
                choices = [
                    (v, K[v[0]] & ~U)
                    for v in allrows[r]
                    if (P[g] if g != 2 else P[g] & K[weak]) & ~K[v[0]]
                    and K[v[0]] & ~U in S
                ]
                first.append(
                    next(
                        (
                            [v, [S.index(q) for q in (x, y, z)]]
                            for v, x in choices
                            for y in S
                            if x & ~y and y & ~x
                            for z in S
                            if z & ~(x | y)
                        ),
                        None,
                    )
                )
            if not all(first + neutral):
                return
            return {
                "menu": menu,
                "first": first,
                "neutral": neutral,
                "common": S,
                "later": [[X[r][s] for s in S] for r in src],
            }

        can = []
        for size in range(1, 5):
            if not all(demand):
                break
            ok = [
                menu
                for menu in combinations(menus, size)
                if all(set(q) & set(menu) for q in demand)
            ]
            full = next(([q] for q in ok if trial(q)), [])
            print(seed, F[0], size, len(ok), len(full), flush=True)
            can.append([size, len(ok), len(full)])
            if full:
                break
        return {
            "seed": seed,
            "first": F[0],
            "demand": demand,
            "counts": can,
            "winner": trial(full[0]) if can and full else None,
        }

    return {
        "sources": src,
        "origins": origins,
        "plans": [[k, p] for k, p, q in bills],
        "tests": [
            build(F, w, s)
            for F, w in [(R.BASE, 559), ((451, 487, 563, 577, 703, 775), 558)]
            for s in (1, 9)
        ],
    }


if __name__ == "__main__":
    emit(run)
