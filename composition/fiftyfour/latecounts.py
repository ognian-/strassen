"""Literal and indexed commands, and all forced sharing under the blind first query."""

from functools import cache

from ..fortyseven.common import get
from ._counts import FULL, answers, losses, options, share, subs, table


@cache
def representatives():
    E = table()[1]
    Q = sorted({x for row in table()[2] for x in row})
    T = {}
    for i in range(len(E)):
        sig = tuple(z >> i & 1 for z in Q)
        T[sig] = T.get(sig, 0) | 1 << i
    return tuple(T.values())


@cache
def rows(B, w):
    # For each type keep *both* reply prices, with one realizing mask per minimum.
    A = table()[2][w]
    keys = {}
    for v in subs(B):
        if w == v:
            continue
        key = A[v]
        a, b = answers(w, v)
        t, y = keys.get(key, ((20, 0), (20, 0)))
        keys[key] = (min(t, (a, v)), min(y, (b, v)))
    return tuple(
        tuple(
            min((z[j] for m, z in keys.items() if m & P), default=(20, 0))
            for P in representatives()
        )
        for j in (0, 1)
    )


def evaluate(X, k, clip):
    branches = losses(k)
    B = [X & ~D for D in branches]
    key = (len(B) - 1).bit_length()
    Q = options(X, k, clip)
    U = representatives()
    bank = [[[] for _ in U] for _ in range(4)]
    index = [X.bit_count() + b.bit_count() + key for b in B]
    raw = [20 + key] * len(B)
    for u, m in Q.items():
        P = [rows(b, u & b if clip else u) for b in B]
        for j in (0, 1):
            for i, h in enumerate(U):
                if not h & m:
                    continue
                assert h & m == h
                y = [r[j][i] for r in P]
                costs, V = zip(*y)
                assert max(costs) < 20
                for a, S in enumerate((raw, index)):
                    pk = max(c + s for c, s in zip(costs, S))
                    bank[2 * j + a][i].append((pk, sum(costs), u, V))
    results = []
    for j, L in enumerate(bank):
        cap = max(min(F)[0] for F in L)
        W = [min((s, u, V) for p, s, u, V in D if p <= cap) for D in L]
        ans = sum(z[0] * h.bit_count() for z, h in zip(W, U))
        fee = sum(index if j % 2 else raw) * 153
        results.append([cap, ans + fee, ans, W])
    return results


def families(X, k, clip):
    A = table()[2]
    Q = options(X, k, clip)
    output = []
    for D in losses(k):
        B = X & ~D
        C = [{}, {}, {}]
        for u, m in Q.items():
            w = u & B if clip else u
            for v in subs(B):
                z = m & A[w][v]
                if z:
                    for L, h in zip(C, (*share(w, v), w & v)):
                        L[h] = L.get(h, 0) | z
        families = []
        for L in C:
            W = FULL
            remain = {}
            for s in sorted(L):
                x = L[s]
                W &= ~x
                for z, value in remain.items():
                    if z & s == z:
                        x &= ~value
                if x:
                    remain[s] = x
            assert not W
            families.append(
                [
                    153 - remain.get(0, 0).bit_count(),
                    sorted((s, v) for s, v in remain.items() if s),
                ]
            )
        output.append([D, families])
    return output


def run(times, inputs):
    S = get("countsets", inputs)["stocks"]
    data = []
    for row in S[:3]:
        k, clip = row["k"], row["clip"]
        P = []
        for X, _, _ in row["cases"]:
            detail = X in {86, 214, 447, 582, 762, 766, 895, 1006, 1015, 1023}
            R = evaluate(X, k, clip)
            P.append(
                [
                    X,
                    R if detail else [q[:3] for q in R],
                    families(X, k, clip) if detail else [],
                ]
            )
        data.append([k, clip, P])
    return {"types": representatives(), "prices": data}
