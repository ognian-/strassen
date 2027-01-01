"""One more surviving reading, including either an original or a signed pair."""

from collections import Counter, defaultdict
from functools import cache

from ..sixtytwo.rightsets_outage import P, T, native, read, requirements, routed
from ._write import emit


def cover(cuts, native_set, raw, multiplicity):
    base = []
    for d in sorted(set(cuts), key=lambda d: (len(d), sorted(d))):
        if not any(r <= d for r in base):
            base.append(d)
    demands = []
    steps = []
    while True:
        rows = base + demands
        m = defaultdict(int)
        for i, d in enumerate(rows):
            for e in d:
                m[e] |= 1 << i

        @cache
        def solve(left, two, m=m, rows=rows):
            if not left:
                return 0, 0, []
            i = (left & -left).bit_length() - 1
            L = []
            for e in sorted(rows[i]):
                c, w, more = solve((left & ~m[e]) | two, two & ~m[e])
                L.append((c + 1, w + int(e not in native_set), [e] + more))
            return min(L)

        size = 2 ** len(rows) - 1
        c, w, menu = solve(size, (2 ** len(base) - 1) * (multiplicity - 1))
        assert all(sum(a in d for a in menu) >= multiplicity for d in cuts)
        steps.append([len(rows), c, w, solve.cache_info().currsize])
        miss = next((d for d in raw if not d.intersection(menu)), None)
        if miss is None:
            break
        demands.append(miss)
    return {"cost": c, "external": w, "menu": menu, "steps": steps}


def routed_case(case, old):
    p = case["p"]
    rows = [
        routed(path, t)
        for path, t in zip(
            old["routing"],
            [range(len(case["permutation"])), case["permutation"]],
            strict=True,
        )
    ]
    demands = [requirements(R, w, p) for R, w in rows]
    out = []
    for K in ((0,), (1,), (0, 1)):
        native_set = set.intersection(*(set(native(rows[i][0])) for i in K))
        covers = [d for i in K for d in demands[i][1]]
        raw = []
        for i in K:
            w = rows[i][1]
            for j, col in enumerate(demands[i][0]):
                S = [a for a in range(len(col)) if col[a] == 0]
                for x in S:
                    assert w[x] % p
                    raw.append(
                        frozenset(
                            (min(x, y), max(x, y), d)
                            for y in S
                            if y != x
                            for d in (-1, 1)
                        )
                    )
        out.append([cover(covers, native_set, raw, t) for t in (1, 2)])
    return {"p": p, "routes": out}


def run():
    old = read("rightsets_outage", 62)
    pairs = [
        routed_case(c, e)
        for c, e in zip(
            read("rightsets_programs", 61)["exchange"], old["routes"], strict=True
        )
    ]
    profiles = []
    for i in [51, 78, 79]:
        for block in (T[i], 65535 ^ T[i]):
            supports = defaultdict(set)
            for j, t in enumerate(T):
                y = t & block
                if P[j] != P[i] and y.bit_count() == 4:
                    supports[min(y, block ^ y)].add(P[j])
            profiles.append(
                [i, block, sorted(Counter(map(len, supports.values())).items())]
            )
            if block == T[i]:
                assert max(map(len, supports.values())) < 3
    return {"pairs": pairs, "profiles": profiles}


if __name__ == "__main__":
    emit(run)
