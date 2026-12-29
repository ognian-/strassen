"""Repeatable individual tuples, positive shortcut representatives and 18 pins."""

from collections import Counter
from itertools import permutations, product
from operator import itemgetter

from ..fortyseven.common import past
from .sixturns import loops, permuting, record

REQUIRES = ()


def classes(X, P, n):
    perms = list(permuting(n - 1))
    mark = [
        Counter(record(P, x) for x in X if (2 * x[0] > P) == s) for s in (False, True)
    ]
    W = {}
    out = []
    for A in mark:
        for i, v in enumerate(perms):
            role = 1 << i
            f = itemgetter(*v)
            for w in A:
                u = bytes(f(w))
                W[u] = W.get(u, 0) | role
        out.append(
            [len(A), len(W), sorted(Counter(v.bit_count() for v in W.values()).items())]
        )
    known = Counter()
    for B in mark:
        for v, a in B.items():
            nforms = len({bytes(itemgetter(*p)(v)) for p in perms})
            known[len(perms) // nforms] += a
    return {"unknown": out, "known": sorted(known.items())}


def shortcut(n):
    table = {}
    for x in range(1, (1 << n) + 1):
        a, b, v, digits = 1, 0, x, 0
        for i in range(n):
            d = v & 1
            digits |= d << i
            v = (3 * v + 1) // 2 if d else v // 2
            a, b = (3 * a, 3 * b + (1 << i)) if d else (a, b)
        assert v * (1 << n) == a * x + b
        table[digits] = (x, v)
    assert len(table) == 1 << n
    return table


def carrybits(W, P):
    K = J = B = D = r = u = 0
    for i, x in enumerate(W):
        old = 2 * r // P
        k, r = divmod(r + x, P)
        j, u = divmod(u + 2 * x % P, P)
        d, b = 2 * x // P, 2 * r // P
        assert 2 * k == old + d + j - b
        K |= k << i
        J |= j << i
        B |= b << i
        D |= d << i
    return K, J, B, D


def priced(rows, n):
    keys = list(rows)
    S = shortcut(n)
    assert {q[-1] for q in rows} == set(S)
    worst = []
    for keep in (False, True):
        T = []
        for mask in range(1 << (n - 1)):
            U = {}
            for K, J, B, D in keys:
                view = J | ((B & mask) << n) | ((K if keep else 0) << (2 * n))
                U[view] = U.get(view, 0) | (1 << D)
            T.append(max(int.bit_count(z) for z in U.values()))
        worst.append(
            [min(x for k, x in enumerate(T) if k.bit_count() == i) for i in range(n)]
        )
    return {"support": len(rows), "tuples": sum(rows.values()), "worst": worst}


def sixprefix(X, P):
    table = shortcut(6)
    H = Counter()
    for v in X:
        if v[0] * 2 > P:
            continue
        a, b = [
            carrybits([v[i] for i in row], P)
            for row in ((0, 2, 1, 3, 4, 5), (0, 3, 1, 2, 4, 5))
        ]
        d, e = table[a[3]][0], table[b[3]][0]
        H[(d, e, (a[0] & 7).bit_count() - (b[0] & 7).bit_count())] += 1
    alive = Counter()
    for (d, e, k), v in H.items():
        alive[d, e] += v * k
    return {
        "different_third": sum(v for (_, _, k), v in H.items() if k),
        "same_shortcut_different_third": sum(
            v for (d, e, k), v in H.items() if d == e and k
        ),
        "opposite": sorted((d, e, v) for (d, e), v in alive.items() if v),
        "full_delta": sorted((d, e, k, v) for (d, e, k), v in H.items() if k),
    }


def pin(data):
    a = data["coeff"]
    support = list(product(*a))
    words = [support[i] for i in data["words"]]
    z = data["weights"]
    assert all(sum(w) % 7 == data["offset"] for w in words)
    response = []
    for k in range(1, 64):
        U = [sum(w[i] for i in range(6) if k >> i & 1) for w in words]
        q = sum(v * (s // 7) for s, v in zip(U, z, strict=True)) % 7
        r = sum(v * (2 * (s % 7) // 7) for s, v in zip(U, z, strict=True)) % 7
        par = sum(v * ((s // 7) % 2) for s, v in zip(U, z, strict=True)) % 7
        response.append((q, r, par))
    assert response[-1][0] == 1
    assert all(v == (0, 0, 0) for i, v in enumerate(response, 1) if i.bit_count() <= 2)
    triples = [(i, *v) for i, v in enumerate(response, 1) if i.bit_count() == 3]
    for g in permutations(range(6)):
        K = [carrybits([w[i] for i in g], 7) for w in words]
        for j in range(6):
            assert (
                sum(t * ((v[0] >> j) & 1) for t, v in zip(z, K, strict=True)) % 7
                == (
                    response[sum(1 << l for l in g[: j + 1]) - 1][0]
                    - (response[sum(1 << l for l in g[:j]) - 1][0] if j else 0)
                )
                % 7
            )
    return {
        "offset": data["offset"],
        "support": words,
        "triples": triples,
        "full": response,
        "nonzero": [
            [
                sum(bool(w[i]) for k, w in enumerate(response, 1) if k.bit_count() == j)
                for j in range(1, 7)
            ]
            for i in range(3)
        ],
    }


def run(times, inputs):
    result = []
    for n in (5, 6):
        P, X = loops(n)
        T = list(permutations(range(1, n)))
        B = Counter(carrybits([v[0], *(v[i] for i in w)], P) for v in X for w in T)
        assert all(t[2] < (1 << (n - 1)) for t in B)
        result.append([n, classes(X, P, n), priced(B, n)])
    return {
        "single": result,
        "prefix": sixprefix(X, P),
        "pins": [pin(d) for d in past(56, "eighteenpins")["classification"]["hits"]],
    }
