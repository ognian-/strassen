"""Literal paired populations on polygons and the complete five-vertex graph."""

from collections import Counter
from functools import lru_cache
from itertools import combinations
from math import gcd, prod

from ..fortyseven.common import get
from .pairpath import replay

REQUIRES = ("pairpath", "dualgate")

P = (2, 3, 5, 7, 11)
E = list(combinations(range(5), 2))
N = prod(P)


def polygon(axes):
    n = len(axes)
    p = prod(axes)
    u = [p // j for j in axes]
    t = [(u[i] - u[(i + 1) % n]) % p for i in range(n)]
    V = [(t[i], (t[i] + u[i]) % p) for i in range(n)]
    for i, w in enumerate(V):
        assert all(p // gcd(x, p) == axes[i] * axes[(i + 1) % n] for x in w)
    return p, V


def support(p, U):
    bins = [0, 0]
    J = []
    for mask in range(1 << len(U)):
        v = sum(w[(mask >> i) & 1] for i, w in enumerate(U)) % p
        if not v:
            bins[mask.bit_count() & 1] += 1
            J.append(mask)
    assert J == [0]
    return {"size": len(U), "grid": p, "slots": U, "closing": J, "hits": bins}


def populations(values):
    J = [sum(v for q, v in enumerate(values) if q.bit_count() % 2 == i) for i in (0, 1)]
    return [*J, J[0] - J[1]]


def whole(q):
    S = [i for i in range(10) if q >> i & 1]
    result = [0] * 10
    price = 1
    for v, p in enumerate(P):
        T = [i for i in S if v in E[i]]
        d = len(T)
        h = ((p - 1) ** d + (p - 1) * (-1) ** d) // p
        if not h:
            return 0, None
        price *= h
        signs = (
            [1, -1] * (d // 2) if d % 2 == 0 else [1, 1, -2] + [1, -1] * ((d - 3) // 2)
        )
        assert all(x % p for x in signs) and sum(signs) == 0
        for i, x in zip(T, signs, strict=True):
            result[i] = (result[i] + x * (N // p)) % N
    assert sum(result) % N == 0
    assert all(N // gcd(result[i], N) == P[E[i][0]] * P[E[i][1]] for i in S)
    return price, result


def table():
    W = [0]
    minimal = {}
    answers = [0]
    for q in range(1, 1024):
        h, w = whole(q)
        W.append(h)
        if h and not any(u & q == u for u in minimal):
            minimal[q] = w
        answers.append(next((i for i in minimal if q & i == i), 0))
    assert len(minimal) == 37
    A = list(map(int, map(bool, answers)))
    V = list(map(int, map(bool, W)))
    record = {"cycles": sorted(minimal.items()), "witness": answers, "whole_counts": W}
    for v in range(3, 6):
        B = [
            int(any(t & q == t for t in minimal if t.bit_count() == v))
            for q in range(1024)
        ]
        record[str(v)] = populations(B)
    for u, H in (("any", A), ("whole", V), ("all_assignments", W)):
        coeff = H.copy()
        for i in range(10):
            for m in range(1024):
                if m >> i & 1:
                    coeff[m] -= coeff[m ^ (1 << i)]
        assert coeff[-1] == populations(H)[-1]
        record[u] = {
            "positive": populations(H),
            "size_law": [
                sum(a for i, a in enumerate(H) if i.bit_count() == k) for k in range(11)
            ],
            "nonzero": sum(bool(v) for v in coeff),
        }
    assert record["any"]["positive"][-1] == -51
    return record, A, V


def uniform(T):
    # Number of queries summed over all compatible input masks.
    @lru_cache(None)
    def visit(known, yes):
        n = 1 << (10 - known.bit_count())
        if n == 1:
            return (0, T[yes], -1)
        best = None
        for j in range(10):
            b = 1 << j
            if known & b:
                continue
            u, v, _ = visit(known | b, yes)
            a, w, _ = visit(known | b, yes | b)
            if v == w and v != -1:
                return 0, v, -1
            r = (n + u + a, -1, j)
            best = min(best, r) if best is not None else r
        return best

    count, _, root = visit(0, 0)
    lengths = Counter()
    for q in range(1024):
        h = 0
        while True:
            _, v, j = visit(h, h & q)
            if j < 0:
                break
            h |= 1 << j
        assert v == T[q]
        lengths[h.bit_count()] += 1
    assert count == sum(k * v for k, v in lengths.items())
    return [count, root, sorted(lengths.items())]


def run(times, inputs):
    z = get("pairpath", inputs)["prices"][-1]
    x = get("dualgate", inputs)[-1]
    assert x["k"] == z["k"] == 10
    R, A, V = table()
    priced = []
    for w in [z["tour"][-1]["word"], x["word"]]:
        seen = set()
        mark = []
        chosen = set(z["tour"][-1]["read"]) if not priced else set(x["receipt"])
        for i, (p, k) in enumerate(replay(list(range(20)), w), 1):
            if i not in chosen:
                continue
            if k >= 0 and k not in seen:
                mark.append([i, k, (-1) ** k.bit_count(), A[k], V[k]])
                seen.add(k)
        assert len(seen) == 1024 and p == list(range(20))
        signed = [sum(row[2] * row[j] for row in mark) for j in (3, 4)]
        assert signed == [R[g]["positive"][-1] for g in ("any", "whole")]
        priced.append([len(w), mark[-1][0], signed, mark])
    projections = []
    for k in range(1, 11):
        u = (1 << k) - 1
        # A bit is an address. Each projection with at least one hidden
        # bit receives equally many histories of the two signs.
        E = Counter(w & u for w in range(1024) if not w.bit_count() % 2)
        O = Counter(w & u for w in range(1024) if w.bit_count() % 2)
        assert (E == O) == (k < 10)
        projections.append([k, len(E), max(E.values()), sum((E - O).values())])
    extra = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31)
    literal = [support(30, [(5, 25), (3, 9), (22, 4)])]
    literal.extend(support(*polygon(extra[:k])) for k in range(3, 11))
    return {
        "six_and_longer": literal,
        "graph": R,
        "addresses": projections,
        "replays": priced,
        "uniform": [uniform(T) for T in (A, V)],
    }
