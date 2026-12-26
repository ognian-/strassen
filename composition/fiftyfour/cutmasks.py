"""What can be certified by forgetting compiler dates and legal transitions?"""

from functools import cache, reduce
from itertools import combinations
from multiprocessing import Pool

from ..fiftythree._batch import matching
from ..fiftythree._cut import bits, layers, preprocess, source, table
from ..fortyseven.common import get
from ._excess import Near, closed, corridor
from ._serialbatch import Pairs, Project, batch, tensor
from .common import old


def hull(row):
    fixed = reduce(int.__and__, row)
    free = reduce(int.__or__, row) ^ fixed
    k = next(iter(row)).bit_count() - fixed.bit_count()
    return {fixed | sum(x) for x in combinations(bits(free), k)}


def powers(S):
    subsets = [frozenset()]
    for x in S:
        subsets.extend([y | {x} for y in subsets])
    return subsets


def distance(rows, dates):
    D = {frozenset(): 0}
    out = []
    for i in dates:
        F = {}
        for s, z in D.items():
            for r in powers(s):
                F[r] = min(F.get(r, z), z)
        D = {
            t: min(F[r] - len(r) for r in powers(t) if r in F) + len(t) for t in rows[i]
        }
        out.append(min(D.values()))
    return out


def words(A):
    def rec(u, w):
        if u == 1:
            yield w
        for x, v in A.nodes[u]:
            yield from rec(v, (*w, x))

    return list(rec(A.total, ()))


def shrink(A, B, M, K):
    def triple(K):
        return [
            Project(L, t, K)
            for L, t in [(M, M.total), (A, A.front[-1]), (B, B.front[-1])]
        ]

    def impossible(K):
        _, w = batch(Pairs(*triple(K)), None)
        return w is None

    K = list(K)
    for t in K[:]:
        R = [j for j in K if j != t]
        if impossible(R):
            K = R
    assert impossible(K)
    m, x, y = triple(K)
    a, b = words(x), words(y)
    # Restrict attention to the coordinatewise interval between some
    # pair of endpoints. No monotone route can leave this set.
    permitted = [
        w
        for w in words(m)
        if any(
            all(not (u ^ s) & ~(s ^ t) for u, s, t in zip(w, r, q))
            for r in a
            for q in b
        )
    ]
    return [K, a, b, m.sizes[m.total], permitted]


def panel(args):
    j, c, S, P, b, r = args
    data = [preprocess(table(S, l)) for l in range(2)]
    rows = []
    for z, (p, w, k) in enumerate(zip(P[1:], b["cases"], r["cases"], strict=True)):
        for l, (v, t) in enumerate(zip(w["sides"], k["sides"])):
            if not v["contacts"]:
                continue
            W = closed(layers(data[l], p)[1], t)
            D = [tensor(L) for L in W]

            @cache
            def opts(R, Q):
                return {u for x in R for y in Q for u in matching(x, y)}

            pairs = []
            cuts = []
            lifts = []
            for d, a, e, *_ in v["contacts"]:
                A, B = D[a], D[e]
                # Drop an optional date even if some masks differ there.
                K = [m for m, (x, y) in enumerate(zip(A, B)) if x.isdisjoint(y)]
                H = {m: opts(frozenset(hull(A[m])), frozenset(hull(B[m]))) for m in K}
                U = {m: opts(frozenset(A[m]), frozenset(B[m])) for m in K}
                h = distance(H, K)
                u = distance(U, K)
                assert [0, *h][-1] <= [0, *u][-1] <= d
                pairs.append([a, e, d, [0, *h][-1], [0, *u][-1]])
                if (j, c, z, l) == (1874, 12, 5, 1) and 2 in (a, e):
                    assert u[-1] == d
                    for m in K[:]:
                        F = [q for q in K if q != m]
                        if distance(U, F)[-1] == d:
                            K = F
                    cuts.append(
                        [
                            a,
                            e,
                            K,
                            distance(U, K),
                            distance(H, K),
                            [[sorted(A[m]), sorted(B[m])] for m in K],
                        ]
                    )
            for info in v["tests"]:
                if info["limit"] is not None or "route" in info:
                    continue
                a, e = info["edge"]
                h = info["reserve"]
                M = Near(corridor(data[l], p, h))
                J = shrink(W[a], W[e], M, info["restricted"][0])
                lifts.append([a, e, h, J])
            rows.append([z, l, pairs, cuts, lifts])
            opts.cache_clear()
    return rows


def run(times, inputs):
    with Pool(4) as Q:
        return Q.map(
            panel,
            [
                (*t, b, r)
                for t, b, r in zip(
                    source(), get("paidcuts", inputs), old("openings"), strict=True
                )
            ],
        )
