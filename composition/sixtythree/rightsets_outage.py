"""One point and a second erased report. Half-specific estimators."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations

from ..sixtytwo.rightsets_outage import Lvalue, P, T, native, read, requirements, routed
from ._write import emit


def cover(cuts, native_set):
    # All obligations need multiplicity two, including a cut of size one.
    rows = []
    for d in sorted(set(cuts), key=lambda d: (len(d), sorted(d))):
        if not any(r <= d for r in rows):
            rows.append(d)
    m = defaultdict(int)
    for i, d in enumerate(rows):
        for e in d:
            m[e] |= 1 << i

    @cache
    def solve(left, two):
        if not left:
            return (0, 0, [])
        i = (left & -left).bit_length() - 1
        L = []
        for e in sorted(rows[i]):
            c, w, more = solve((left & ~m[e]) | two, two & ~m[e])
            L.append((c + 1, w + int(e not in native_set), [e] + more))
        return min(L)

    size = 2 ** len(rows) - 1
    c, w, menu = solve(size, size)
    assert all(sum(a in d for a in menu) >= 2 for d in cuts)
    return {
        "cost": c,
        "external": w,
        "menu": menu,
        "rows": len(rows),
        "cache": solve.cache_info().currsize,
    }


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
        data = cover(covers, native_set)
        M = data["menu"]
        # Additional loss can also be one of the intact raw residuals.
        weak = []
        margins = []
        for i in K:
            w = rows[i][1]
            for j, col in enumerate(demands[i][0]):
                S = {a for a in range(len(col)) if col[a] == 0}
                for x in sorted(S):
                    assert w[x] % p
                    spare = sum(a in S and b in S and x in (a, b) for a, b, d in M)
                    margins.append(spare)
                    if not spare:
                        weak.append([i, j, x, sorted(S)])
        data["weak"] = weak
        data["spares"] = sorted(Counter(margins).items())
        data["original"] = old["prices"][len(out)][2:4]
        out.append(data)
    return {"p": p, "routes": out}


@cache
def backup(j, L):
    terms = []
    for count in (1, 2):
        for c in combinations(range(len(T)), count):
            if len({P[u] for u in (*c, j)}) != count + 1:
                continue
            t = (Lvalue(c) ^ T[j]) & L
            if t == 0 or t == L:
                terms.append((c, int(bool(t))))
    return terms


def restrict(i, S, tree, local, cap):
    reserved = {P[j] for j in [i, *S]}

    def arm(node, used, part, half):
        if isinstance(node, int):
            assert part == 1 << node
            return node
        j, _p, _q, a, b = node
        F = [
            (q, b)
            for q, b in backup(j, part if local else half)
            if len(q) <= cap and all(P[k] not in used for k in q)
        ]
        for (u, r), (v, s) in combinations(F, 2):
            new = {P[k] for k in u + v}
            if len(new) != len(u + v):
                continue
            x = arm(a, used | new, part & T[j], half)
            if x is None:
                continue
            y = arm(b, used | new, part & ~T[j], half)
            if y is not None:
                return [j, [u, r], [v, s], x, y]
        return None

    return [
        arm(node, reserved, part, part)
        for node, part in zip(tree, (T[i], 65535 ^ T[i]), strict=True)
    ]


def replay(i, A):
    stats = Counter()
    stock = {i}
    for x in range(16):
        for mode in (1, 2):
            for bad in [-1, *sorted(set(P) - {P[i]})]:
                used = {P[i]}
                v = A[1 - (T[i] >> x & 1)]
                while isinstance(v, list):
                    j, u, w, a, b = v
                    labels = []
                    for U, c in [([j], 0), u, w][: 1 + mode]:
                        assert (Lvalue(U) ^ T[j]) >> x & 1 == c
                        assert all(P[t] not in used for t in U)
                        used.update(P[t] for t in U)
                        stock.update(U)
                        hit = any(P[t] == bad for t in U)
                        if hit and mode == 1:
                            continue
                        labels.append((Lvalue(U) >> x & 1) ^ c ^ int(hit))
                    pick = 2 * sum(labels) >= len(labels)
                    v = a if pick else b
                assert v == x
                stats[mode, len(used)] += 1
    return {"stock": sorted(stock), "bills": sorted(stats.items())}


def windows(old):
    out = []
    for i, S, tree, *_ in old["windows"]:
        for local in (False, True):
            for k in (1, 2):
                A = restrict(i, S, tree, local, k)
                if None not in A:
                    out.append([i, S, local, k, A, replay(i, A)])
                    break
            else:
                out.append([i, S, local, 3, None, None])
    return out


def run():
    old = read("rightsets_outage", 62)
    pairs = [
        routed_case(c, e)
        for c, e in zip(
            read("rightsets_programs", 61)["exchange"], old["routes"], strict=True
        )
    ]
    return {"pairs": pairs, "windows": windows(old)}


if __name__ == "__main__":
    emit(run)
