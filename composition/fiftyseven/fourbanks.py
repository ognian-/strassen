"""Concealed geometry, one erasure and four spare coordinates."""

from collections import defaultdict
from itertools import combinations
from random import Random

from ..fiftyfive.blindsuffix import assign, verify
from ..fiftyfour._clauses import pack_words
from ..fiftysix.threebanks import components, worlds
from ..fiftysix.twostars import obstruction
from ..fiftysix.twostars import verify as signed
from ..fortyseven.common import get
from .bankfour import assignment

REQUIRES = ("bankfour",)


def partition(T, k):
    """First pass of the LVI weighted discrepancy ordering, four bins."""
    d = k // 4
    V = defaultdict(list)
    for i, row in enumerate(T):
        for x in row:
            V[x].append(i)
    rng = Random(56)
    order = sorted(
        V,
        key=lambda x: (
            -max(len(T[j]) for j in V[x]),
            -sum(len(T[j]) for j in V[x]),
            rng.random(),
        ),
    )
    used = [[0] * 4 for _ in T]
    load = [0] * len(T)
    A = {}
    for x in order:
        scores = [
            sum((used[j][a] * k - load[j] * d) / (k + 1 - len(T[j])) ** 4 for j in V[x])
            for a in range(4)
        ]
        b = min(range(4), key=lambda a: (scores[a], rng.random()))
        A[x] = b
        for j in V[x]:
            used[j][b] += 1
            load[j] += 1
    assert max(map(max, used)) == d
    return A


def banks(T, k, known):
    d = k // 4
    K = []
    if k == 16:
        for cols, code in known:
            K.append(assignment("edges", sum(1 << x for x in cols), code))
    else:
        C = partition(T, k)
        for t in range(4):
            F = {tuple(x for x in f if C[x] == t) for f in T}
            count, X = assign(F, d, 0)
            assert X and count == len(X)
            K.append(X)
    A = {
        x: (i * (d + 1) + a, i * (d + 1) + b)
        for i, H in enumerate(K)
        for x, (a, b) in H.items()
    }
    assert set(A) == set().union(*T)
    return A


def products(T, A, n, k):
    # Edge-insensitive complete products, including isolated vertices.
    x = set()
    for t in T:
        if len(t) == k:
            x.add(tuple(components(0, n, [A[v] for v in t])))
    return len(x)


def crossing(T, A, n, k):
    """Seek a bridge outside a saturated component with actual history."""
    d = k // 4

    def pairs(x):
        involved = [f for f in T if x in f]
        top = len(involved[0])
        if top >= k:
            return
        subs = []
        for f in involved:
            g = components(0, n, [A[y] for y in f if y != x])
            subs.append({a: v for v in g for a in v})
        old = A[x][0] // (d + 1)
        for b in range(4):
            if b == old:
                continue
            for i in range(old * (d + 1), (old + 1) * (d + 1)):
                for j in range(b * (d + 1), (b + 1) * (d + 1)):
                    if all(len(L[i]) + len(L[j]) <= d + 1 for L in subs):
                        yield sorted((i, j))
                        return

    include = set().union(*(set(f) for f in T if len(f) == k))
    X = set(A) - include
    for t in T:
        for x in t:
            if x not in X:
                continue
            X.remove(x)
            for i, j in pairs(x):
                C = A.copy()
                C[x] = (i, j)
                if len(components(0, n, C.values())) < 4:
                    return C, [[x, i, j]]
    raise AssertionError


def fullswitch(T, A):
    # Look for a switch of two different-bank leaf assignments on
    # saturated lists, holding all of the other endpoint names fixed.
    for x, y in combinations(sorted(A), 2):
        if A[x][0] // 5 == A[y][0] // 5:
            continue
        if not any(len(t) == 16 and x in t and y in t for t in T):
            continue
        for a, b in (A[x], A[x][::-1]):
            for p, q in (A[y], A[y][::-1]):
                B = A.copy()
                B[x] = tuple(sorted((a, p)))
                B[y] = tuple(sorted((b, q)))
                ok = True
                for t in T:
                    if x not in t and y not in t:
                        continue
                    K = components(0, 20, [B[i] for i in t])
                    if len(K) != 20 - len(t) or max(map(len, K)) > 5:
                        ok = False
                        break
                if (
                    ok
                    and products(T, B, 20, 16) > 1
                    and len(components(0, 20, B.values())) < 4
                ):
                    return B, [[w, *B[w]] for w in (x, y)]
    return None


def run(times, inputs):
    known = get("bankfour", inputs)["checks"]["edges"]["sample"]
    out = []
    for m, F in sorted(worlds().items()):
        T = sorted(set(F), key=lambda t: (-len(t), t))
        k = len(T[0])
        n = k + 4
        d = k // 4
        A = banks(T, k, known)
        change = fullswitch(T, A) if m == 1 else None
        M, published = change or crossing(T, A, n, k)
        obs = obstruction(T, A, [d] * 4)
        checks = []
        for sender in (A, M):
            G = sorted(len(v) for v in components(0, n, sender.values()))
            total = verify(F, sender, n)
            check = signed(({x: sender[x] for x in t} for t in T), n)
            assert total[0] == check["worst"] == d
            checks.append(
                {
                    "components": G,
                    "full_partitions": products(T, sender, n, k),
                    "all": total,
                    "signed_distinct": check,
                }
            )
        assert (
            checks[0]["components"] == [d + 1] * 4
            and max(checks[1]["components"]) > d + 1
        )
        data = pack_words(
            [x + (a << 15) + (b << 26) for x, (a, b) in sorted(A.items())], 5
        )
        out.append(
            {
                "length": m,
                "lists": len(F),
                "columns": len(A),
                "distinct": len(T),
                "symbols": k,
                "rows": n,
                "checks": checks,
                "obstruction": obs,
                "changed": published,
                "map": data,
            }
        )
    return out
