"""All candidate labels and joint lifts after releasing seven of thirteen pairs."""

from collections import Counter
from functools import cache
from itertools import combinations, product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..fiftyfive._sixlabels import (
    T,
    basis_products,
    cost,
    decompose,
    goal,
    matrank,
    normal,
    quotient,
    span,
    src,
)
from ..fiftyfour.common import past
from ..fiftythree.lift import act, charge


def subspace7():
    D = set()
    for _, _, t, _ in T:
        X = [u for u, _, _ in t]
        M = [src.outer(y, z) for _, y, z in t]
        for I in combinations(range(13), 7):
            rank = len(span(X[i] for i in I))
            if rank > 5:
                continue
            B = tuple(sorted(M[i] for i in range(13) if i not in I))
            b = span(B)
            key = tuple(
                normal({i: v for i, v in b.items() if i != j}, u)
                for j, u in sorted(b.items())
            )
            if key in D:
                continue
            D.add(key)
            yield B


def case(lows, k):
    lower = [0, *lows]
    n = len(lower)
    pivot = [0]
    while len(pivot) < n:
        h = max(
            (i for i in range(1, n) if i not in pivot),
            key=lambda i: sum(1 << lower[j ^ i] for j in pivot),
        )
        pivot.extend([h ^ j for j in pivot])
    basis = [1 << i for i in range(n.bit_length() - 1)]
    code = {
        sum(((pivot[t] & j).bit_count() % 2) * t for t in basis): j for j in range(n)
    }
    return [k, n, *[lower[j] for j in pivot[1:]], *[code[i] for i in range(n)]]


def branch(B, rows, stats):
    A = span(B)
    P = basis_products(B)
    S = quotient(B, goal)
    K = {s: normal(A, u) for s, u in S.items()}

    @cache
    def low(y):
        return min(matrank(y ^ v) for v in P)

    # A minimal decomposition of a rank-k representative contains u v^t
    # precisely when the two length-k coefficient vectors pair to one.
    @cache
    def axis(y):
        k = low(y)
        if k == 1:
            return (y,)
        choices = set()
        for v in P:
            if matrank(y ^ v) != k:
                continue
            u, w = zip(*decompose(y ^ v), strict=True)
            L = [act(a, u) for a in range(1 << k)]
            R = [act(a, w) for a in range(1 << k)]
            for a, x in enumerate(L):
                for b, z in enumerate(R):
                    if (a & b).bit_count() % 2:
                        choices.add(normal(A, src.outer(x, z)))
        return tuple(sorted(choices))

    Q = sorted(K.keys() - {0}, key=lambda k: (low(K[k]), k))
    for V in rows:
        sol = []
        Z = [None] * len(V)

        def search(req, depth, V=V, Z=Z, sol=sol):
            J = {}
            labels = []
            # Previously assigned columns are already subtracted.
            # Equal remaining subsets require equal remaining cosets.
            for c, y in req:
                if c in J:
                    if J[c] != y:
                        return
                    continue
                J[c] = y
                k = c.bit_count()
                if not k:
                    if y:
                        return
                    continue
                if not y:
                    return  # Independent columns have no zero subsum.
                if k > 6:
                    continue
                h = low(y)
                if h > k:
                    return
                if h == k:
                    labels.append((k, c, y))
            if len(J) == 1 and 0 in J:
                assert None not in Z
                sol.append(tuple(Z))
                return
            new = [None] * len(V)
            labels.sort()
            for k, c, y in labels:
                if k >= 4 and any(s is not None and len(s) <= 10 for s in new):
                    break
                if k > 5:
                    break
                U = axis(y)
                while c:
                    h = c & -c
                    c ^= h
                    i = h.bit_length() - 1
                    if new[i] is None:
                        new[i] = set(U)
                    else:
                        new[i].intersection_update(U)
                    if not new[i]:
                        return
                if k == 1:
                    break
            # This assertion is a finite stopping certificate. A feasible
            # branch without a tight label would require another test.
            assert any(a is not None for a in new)
            j = min(
                (i for i, a in enumerate(new) if a is not None),
                key=lambda i: len(new[i]),
            )
            free = [(m, u) for m, u in J.items() if m >> j & 1]
            fixed = [(m, u) for m, u in J.items() if not m >> j & 1]
            free.sort(key=lambda i: i[0].bit_count())
            stats["size", len(V), depth] += len(new[j])
            for z in sorted(new[j]):
                Z[j] = z
                search([(m ^ (1 << j), u ^ z) for m, u in free] + fixed, depth + 1)
            Z[j] = None

        req = [
            (sum(((s & v).bit_count() % 2) << j for j, v in enumerate(V)), K[s])
            for s in Q
        ]
        search(req, 0)
        if sol:
            yield V, sol
    axis.cache_clear()
    low.cache_clear()


def realize(B, labels, choices, t):
    Q = quotient(B, goal)
    P = basis_products(B)
    A = span(B)
    codes = {normal(A, u): s for s, u in Q.items()}
    J = [codes[normal(A, u)] for u in goal]
    X = [sum(((a & u).bit_count() % 2) << j for j, u in enumerate(J)) for a in labels]
    mats = [m for m in P if matrank(m) == 1]
    bases = [(E, basis_products(E)) for E in combinations(mats, 6) if len(span(E)) == 6]
    for v in choices:
        if len(span(v)) != len(v):
            t["dependent"] += 1
            continue
        singles = [[m ^ z for m in P if matrank(m ^ z) == 1] for z in v]
        assert all(singles)
        for actual in product(*singles):
            W = [(a, *decompose(y)[0]) for a, y in zip(X, actual, strict=True)]
            restore = [a ^ b for a, b in zip(goal, src.tensor(W), strict=True)]
            assert set(restore) <= P.keys()
            for E, products in bases:
                extra = [
                    (
                        sum((products[v] >> i & 1) << j for j, v in enumerate(restore)),
                        *decompose(y)[0],
                    )
                    for i, y in enumerate(E)
                ]
                full = W + extra
                if not all(all(u) for u in full):
                    t["zero"] += 1
                    continue
                assert src.tensor(full) == goal
                yield tuple(sorted(full))


def labels(domains):
    parts = []
    size = {}
    for i, B in enumerate(domains):
        L = cost(B)
        assert len(L) in (31, 63)
        size[i] = len(L)
        for k in range(8 if len(L) == 31 else 9, 10):
            parts.append(" ".join(map(str, [i, *case(L, k)])))
    with TemporaryDirectory() as d:
        exe = Path(d) / "labels"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O2",
                "-march=native",
                Path(__file__).with_name("_sevenlabels.cpp"),
                "-o",
                exe,
            ]
        )
        data = check_output([str(exe)], input="\n".join(parts) + "\n", text=True)
    words = {}
    for ln in data.splitlines():
        i, k, n, *vals = map(int, ln.split())
        assert len(vals) == n
        words[i, k] = [[v >> j & 63 for j in range((k - 1) * 6, -1, -6)] for v in vals]
    assert set(words) == {
        (i, k) for i, u in size.items() for k in range(8 if u == 31 else 9, 10)
    }
    return size, words


def run(times, inputs):
    t0 = perf_counter()
    D = list(subspace7())
    size, candidates = labels(D)
    times["weight"] = perf_counter() - t0
    statistics = Counter()
    solutions = set()
    accepted = []
    first = []
    small = []
    t0 = perf_counter()
    for i, B in enumerate(D):
        for k in (8, 9):
            V = candidates.get((i, k), [])
            if not V:
                continue
            if k == 8:
                small.append([i, V])
            elif not first:
                first = [i, B, V[0], V[-1]]
            for v, Z in branch(B, V, statistics):
                found = set(realize(B, v, Z, statistics))
                # An independent eight-column lift would give a 14-dimensional
                # span. Rule it out even with a zero coefficient on a retained
                # column by testing the quotient before reconstruction.
                assert k == 9
                accepted.append([i, v, len(Z), len(found)])
                solutions.update(found)
        if matrank.cache_info().currsize > 300000:
            matrank.cache_clear()
    matrank.cache_clear()
    times["join"] = perf_counter() - t0
    A = [{(y, z) for _, y, z in t} for _, _, t, _ in T]
    prior = {
        tuple(map(tuple, t)) for *_, t, _groups in past(55, "sixpairs")["words"][:184]
    }
    control = tuple(
        sorted(
            map(tuple, next(t for t in past(44, "lift") if t[:2] == [19, 0])[-1][-1])
        )
    )
    assert prior < solutions and control in solutions
    lengths = Counter()
    packed = []
    for W in sorted(solutions):
        S = {(y, z) for x, y, z in W}
        d = 13 - max(len(p & S) for p in A)
        assert d in (5, 6, 7) and (d < 7) == (W in prior)
        lengths[d, sum(charge(W))] += 1
        packed.append([d, *[x + 512 * y + 512**2 * z for x, y, z in W]])
    return {
        "small": small,
        "example": first,
        "counts": [
            [
                n,
                sum(u == n for u in size.values()),
                sum(
                    bool(v)
                    for (i, k), v in candidates.items()
                    if k == 9 and size[i] == n
                ),
                sum(
                    len(v)
                    for (i, k), v in candidates.items()
                    if k == 9 and size[i] == n
                ),
            ]
            for n in [31, 63]
        ],
        "stats": sorted((str(k), v) for k, v in statistics.items()),
        "accept": accepted,
        "unshared": sorted(lengths.items()),
        "packed": packed,
    }
