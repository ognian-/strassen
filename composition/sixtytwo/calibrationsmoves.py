"""Recurrently damaged rows, adversarial pairs, and clock cuts."""

from collections import Counter
from functools import cache

from ..sixty.calibrationskits import H, O, P, U, extend, names
from ..sixtyone.calibrationsjets import bits, budgets, old, prev, project
from ..sixtyone.calibrationsrights import mask
from ._write import emit


@cache
def game(n, a, mark, cap, G, mode):
    full = (1 << (1 << n)) - 1
    levels = []
    while True:
        valid = []
        for g in G:
            v = full
            offer = 0
            for z in bits(mark):
                pair = mark ^ (1 << z)
                k = pair & a
                s = prev(n, a, k, cap, g)
                if mode == 1 and k:
                    s = 0
                    for i in bits(k):
                        s |= prev(n, a, 1 << i, cap, g)
                v &= s
                offer |= s
            valid.append(v if mode != 2 else offer)
        start = full
        for v in valid:
            start &= v
        levels.append(start)
        nxt = list(G)
        for i in range(len(G)):
            for j in range(len(G)):
                if i != j:
                    nxt[i] &= valid[j]
        if G == tuple(nxt) or not start:
            break
        G = tuple(nxt)
    return levels[0], levels[min(1, len(levels) - 1)], levels[-1]


def jets():
    data = []
    for name, n, G in budgets()[1]:
        counts = Counter()
        examples = {}
        for prefix, *_ in old(60, "calibrationsjets")["prefixes"][name]["prices"]:
            W = project(prefix, G)
            for marked in range(1 << n):
                if marked.bit_count() != 3:
                    continue
                for cap in range(1, n + 1):
                    for mode in range(3):
                        levels = [(1 << (1 << n)) - 1] * 3
                        for a, g in W:
                            for i, u in enumerate(game(n, a, marked, cap, g, mode)):
                                levels[i] &= u
                        key = mode, cap
                        for i, q in enumerate([1, *levels]):
                            counts[*key, i] += int(bool(q))
                        if levels[-1]:
                            examples.setdefault(key, [prefix, marked, levels])
        data.append(
            [
                name,
                [
                    [m, c, [counts[m, c, i] for i in range(4)], examples.get((m, c))]
                    for m in range(3)
                    for c in range(1, n + 1)
                ],
            ]
        )
    return data


def repair(A, K, L):
    K = mask(K)
    spare = mask(i for i, p in enumerate(P) if i not in A and p <= 3377)
    catalog = mask(i for i, p in enumerate(P) if i not in A)
    must = []
    allrights = Counter()
    proof = []
    for t, pairs, rights in L:
        if len(pairs) == 1 and tuple(pairs[0]) == H:
            # H has no ordinary all-old repair if 9 also goes. Allow a different dropped row for each dispatch.
            assert rights == [31]
            t = None
        for k in U if t is None else (U if len(pairs) > 1 else O):
            if (t is None and k != 9) or (t and k in t):
                continue
            co = [t] if t else [[*H, j] for j in O if j != 9]
            cand = []
            for v in co:
                B = tuple(A[j] for j in U if j not in (*v, k))
                ext = extend(B) & catalog
                if all(ext >> i & 1 for i in rights):
                    cand.append((v, ext))
            assert cand, (k, t, pairs, rights)
            # H can choose its seven rows after k=9. All other leaves keep the actual seven.
            u = 0
            for v, e in cand:
                u |= e
            for x in rights:
                s = u ^ (1 << x)
                if K & s:
                    continue
                must.append(s)
                allrights[len(names(s & spare))] += 1
                proof.append([t, k, x, names(s & spare)])
    need = [s for s in set(must) if not any(w != s and w & s == w for w in set(must))]

    def solve(t):
        if 0 in t:
            return None
        if not t:
            return []
        m = min(t, key=int.bit_count)
        return min(
            ([i, *solve([v for v in t if not v >> i & 1])] for i in names(m)), key=len
        )

    cap = (
        max((min(P[i] for i in names(s)) for s in need), default=3377)
        if 0 not in need
        else 0
    )
    pay = mask(i for i, p in enumerate(P) if p <= cap)
    plan = solve([s & pay for s in need])
    return [
        len(must),
        sorted(allrights.items()),
        [cap, [names(s & pay) for s in sorted(need)]],
        plan,
        proof[:2],
    ]


def losses():
    rows = []
    for i, b in enumerate(old(59, "cohort")["spares"]):
        K, A = b["kit"], b["start"]
        L = [
            [v, w, h[0]]
            for (v, w, x), h in zip(
                old(58, "calibrations_spares")[i]["leaves"], b["rows"], strict=True
            )
        ]
        M = old(60, "calibrationsrights")[i]["receipt"]
        rows.append(
            [
                repair(A, K, L),
                repair(A, K, M),
                *[
                    repair(A, *r["matched"][0][1])
                    for r in old(61, "calibrationsrights")[i]
                ],
            ]
        )
    return rows


def clock():
    z = old(61, "calibrationsclock")
    n, k = z["size"], len(z["early"])
    data = []
    # Sample the regime at job i before scheduling the remaining n-i-1.
    for i in range(n - k):
        step = i + 1
        score = []
        for b in range(2):
            cuts = 0
            for t in range(n + 1):
                a = step if (i < t) ^ b else n - k
                cuts += int(all((j < t) ^ b for j in range(a, a + k)))
            score.append(cuts)
        assert score == [n - k + 1 - step, n - k + 1]
        data.append([step, score, z["schedule"][step]])
    return data


def run():
    return {"jets": jets(), "rights": losses(), "clock": clock()}


if __name__ == "__main__":
    emit(run)
