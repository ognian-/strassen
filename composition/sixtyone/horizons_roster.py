"""Pricing protected replacements in the actual six-group incidences."""

from collections import Counter
from functools import lru_cache

from ..fiftynine.durable import hits, pur
from .horizons import emit

BASE = (450, 486, 563, 576, 702, 774)
GROUPS = ((17,), (18,), (20,), (20,), (19, 24), (26,))
DUALS = ((-1, 0, -1, -1, -3, -2), (0, 0, 0, 0, -2, -2))


def tariff():
    from scipy.optimize import linear_sum_assignment

    raw, sig, roster, _ = pur.alphabets()
    H = [
        [
            min((len(pur.swaps(x, raw[i])), i) for i, a in enumerate(sig) if a in g)
            for g in GROUPS
        ]
        for x in roster
    ]
    A = []
    for h in DUALS:
        v = [min(a - b for (a, _), b in zip(l, h, strict=True)) for l in H]
        assert sum(v) * 10 + 15 * sum(h) == 340
        A.append([h, v])
    bills = []
    for k in (11, 16, 21, 15):
        T = (H * ((6 * k + 8) // 9))[: 6 * k]
        _, a = linear_sum_assignment([[z[0] for z in b] * k for b in T])
        plan = [[int(j % 6), *row[j % 6]] for row, j in zip(T, a, strict=True)]
        bill = sum(c for g, c, i in plan)
        assert Counter(g for g, c, i in plan) == dict.fromkeys(range(6), k)
        assert bill == max(
            sum(h) * k + sum(v[i % 9] for i in range(6 * k)) for h, v in A
        )
        bills.append([k, bill, plan])
    return {"matrix": H, "dual": A, "plans": bills}


def brackets(d):
    k = 11 + 5 * d
    start = (d + 2,) * 4 + (d + 3,)
    frontier = {(start, 0)}
    trace = []
    for t in reversed(range(1, k)):
        nxt = set()
        combos = Counter()
        for v, u in frontier:
            for j in range(6):
                if j < 5 and v[j] == 0:
                    continue
                q = tuple(x - (i == j) for i, x in enumerate(v))
                h = k - sum(q)
                w = k - t - h
                a = u
                move = 0
                if t == k - 1:
                    a = 1
                    move = 1
                elif t == 1:
                    move = 2
                elif w and t >= d + 2:
                    levels = [u + sum(q[:i]) for i in range(5)]
                    if u < t - d and not any(t - d <= x <= t for x in levels):
                        assert t - d - 1 in levels
                        a += 1
                        move = 1
                assert a <= 6
                x = min(a, 2)
                y = a - x
                if t > 1 and w and t < k - 1:
                    score = x + (y if y <= t else 0)
                    assert max(
                        [score]
                        + [a + sum(q[:i]) for i in range(1, 5) if a + sum(q[:i]) <= t]
                    ) >= max(1, t - d)
                combos[move] += 1
                nxt.add((q, a))
        frontier = nxt
        trace.append(
            [t, len(nxt), max(v for q, v in nxt), [combos[i] for i in range(3)]]
        )
    return trace


def four_gaps(mode, E, near):
    path = pur.Path(pur.__file__).parent.parent / "fiftysix/_privatepanels.txt"
    K = list(E)
    rows = []
    for line in path.read_text().splitlines():
        task, *key = line.split()
        if task != mode:
            continue
        F = tuple(K[int(i)] for i in key)
        P = pur.private(F)
        U = pur.union(F)
        for q, b in enumerate(K):
            if b & ~U:
                continue
            for i, p in enumerate(P):
                if (
                    (p & ~b).bit_count() != 4
                    or not p & b
                    or not all(r == p or r & ~b for r in P)
                ):
                    continue
                top = [
                    j for j, y in enumerate(K) if (y & pur.union(P)) == p and not y & ~U
                ]
                assert top == [563]
                assert {r[0] for r in E[K[563]]} == {20}
                z = [j for j, y in enumerate(K) if y & (p & ~b) and (p & b) & ~y]
                assert all(K[j] & ~U and not (p & ~b) & ~K[j] for j in z)
                prices = []
                if z:
                    prices = [
                        [a, min((near(a, ag), j) for j in z for ag, _, _ in E[K[j]])]
                        for a in (35, 59)
                    ]
                    assert min(c[0][0] for a, c in prices) == 3
                rows.append([list(map(int, key)), i, q, len(z), prices])
    assert len(rows) == 2
    return rows


def provision(plan):
    raw, sig, _, arrive = pur.alphabets()
    origins = sorted({(g, i) for _, _, p in plan for g, c, i in p})
    starters = sorted({i for g, i in origins})

    @lru_cache(None)
    def near(r, a):
        return min(
            (len(pur.swaps(raw[r], raw[i])), i) for i, x in enumerate(sig) if a == x
        )

    data = pur.past(54, "priorityclauses")
    masks = [pur.expand(q, len(data["marks"])) for q in data["parts"]]
    result = {}
    for mode in ("first", "recent"):
        E, _ = pur.letters(mode, data, masks)
        result[mode] = four_gaps(mode, E, near)
    K = list(E)
    P = pur.private(tuple(K[i] for i in BASE))
    U = pur.union(K[i] for i in BASE)
    R = P[2] & ~K[559]
    C = P[2] & K[559]
    assert all((K[j] & R).bit_count() == j - 559 for j in range(559, 564))
    assert all(K[j] & C == C for j in range(559, 564))
    assert [i for i, x in enumerate(sig) if x == 20] == [35, 59]

    def allowed(r, j):
        a, b, c = E[K[j]][0]
        return (c, b) in arrive and near(r, a)[0] <= 3

    outsiders = [i for i, x in enumerate(K) if x & ~U]
    assert all(K[i] & R == R for i in outsiders)
    available = {
        r: {K[i] & ~U: i for i in reversed(outsiders) if allowed(r, i)}
        for r in starters
    }
    shared = sorted(set.intersection(*(set(v) for v in available.values())))
    neutral = {
        r: next(i for i, x in enumerate(K) if not x & (R | C | ~U) and allowed(r, i))
        for r in starters
    }

    def selection(g, r):
        for i in outsiders:
            if not (C if g == 2 else P[g]) & ~K[i] or not allowed(r, i):
                continue
            x = K[i] & ~U
            if x not in shared:
                continue
            for y in shared:
                if x & ~y and y & ~x:
                    z = next((a for a in shared if a & ~(x | y)), None)
                    if z:
                        return i, [
                            [s, *[available[s][a] for a in (x, y, z)]] for s in starters
                        ]
        raise ValueError([g, r, len(shared)])

    policy = []
    for g, r in origins:
        i, t = selection(g, r)
        first = []
        for d in (0, 1, 2):
            k = 5 * d + 11
            issue = [K[a] for a in BASE for _ in range(k)]
            issue[2 * k : 3 * k] = [
                K[j] for j in range(559, 564) for _ in range(d + 2 + (j == 559))
            ]
            assert len(hits(issue, k)) == 6 * k
            counts = []
            for pos in range(g * k, (g + 1) * k):
                if pos != g * k and issue[pos] == issue[pos - 1]:
                    continue
                v = issue.copy()
                v[pos] = K[i]
                counts.append(len(hits(v, k - 1)))
            assert min(counts) >= k
            first.append(counts)
        policy.append([g, r, i, t, first])
    members = set(BASE) | set(range(559, 564)) | set(neutral.values())
    for _, _, i, t, _ in policy:
        members.add(i)
        members.update(q for r, *v in t for q in v)
    tags = [[j, E[K[j]][0]] for j in sorted(members)]
    assert all((c, b) in arrive for _, (a, b, c) in tags)
    return {
        "tests": result,
        "neutral": neutral,
        "policy": policy,
        "shared": len(shared),
        "tags": tags,
    }


def run():
    data = tariff()
    return {
        "issue": data,
        "policy": provision(data["plans"]),
        "brackets": [brackets(d) for d in range(3)],
    }


if __name__ == "__main__":
    emit(run)
