"""One agenda, either profile and one announced denial."""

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

    def build(F, weak):
        U = pur.union(K[i] for i in F)
        P = pur.private(tuple(K[i] for i in F))
        R = P[2] & ~K[weak]
        useful = [
            (j, a, (t, m))
            for j, x in enumerate(K)
            for a, m, t in E[x]
            if (t, m) in arrive and t in (1, 9)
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

        return menus, demand, trial

    profiles = [
        build(F, w) for F, w in [(R.BASE, 559), ((451, 487, 563, 577, 703, 775), 558)]
    ]
    allmenus, ds, tries = zip(*profiles, strict=True)
    assert allmenus[0] == allmenus[1]
    mandatory = [(s, i) for s in (1, 9) for i in (2, 4)]
    rest = [j for j in allmenus[0] if j not in mandatory]

    def trial(menu):
        if not all(set(row) & set(menu) for d in ds for row in d):
            return False
        return all(t(menu) for t in tries)

    def robust(menu):
        return all(trial(tuple(u for u in menu if u != j)) for j in menu)

    a = next(m for m in combinations(allmenus[0], 3) if trial(m))
    b = next(
        (
            tuple(mandatory) + t
            for t in combinations(rest, 2)
            if robust(tuple(mandatory) + t)
        ),
        None,
    )
    print(a, b, flush=True)

    def recipes(m):
        return [t(m) for t in tries]

    return {
        "sources": src,
        "origins": origins,
        "demand": ds,
        "clean": recipes(a),
        "plans": [[k, p] for k, p, _ in bills],
        "tested": list(mandatory) + rest,
        "three": a,
        "six": b,
        "after": [[j, recipes(tuple(u for u in b if u != j))] for j in b] if b else [],
    }


if __name__ == "__main__":
    emit(run)
