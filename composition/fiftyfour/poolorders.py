"""Prospective pool shuffles. Retain the old policies and compare separate refits."""

from math import factorial

import numpy as np

from ..fortyseven.common import get
from ._pack import SEEDS, Price, pools
from ._packtrees import front, replay
from .common import old


def rank(P):
    z = np.zeros(len(P), dtype=np.int32)
    n = P.shape[1]
    for j in range(n - 1):
        for k in range(j + 1, n):
            z += (P[:, j] > P[:, k]).astype(np.int32) * factorial(n - j - 1)
    return z


def transport(A, B):
    # The first pool is the identity list before reordering.
    F = np.asarray(B.G[0])
    Y = rank(F[B.P])
    assert np.array_equal(np.sort(Y), np.arange(len(Y)))
    for k, E in enumerate(B.E):
        e = tuple(sorted(F[list(E)]))
        assert np.array_equal(B.by[k], A.by[A.E.index(e), Y])
    assert A.shared[0] == B.shared[0] and A.pair == B.pair and A.oracle == B.oracle
    return F.tolist()


def tariff(B, target, h):
    free = []
    paid = []
    for D, _, _, V, _ in target["separation"]:
        name = D[0]
        G = B.gaps(name == "cycle")
        choices = [-1] * len(B.E)
        for k, M, _, q, _ in D[-1]:
            assert G[k] == M
            j = int(rank(np.array([q]))[0])
            for i in range(len(B.E)):
                if M >> i & 1:
                    choices[i] = j
        assert min(choices) >= 0
        free.append(sum(B.ledger(choices)))
        f, z, _, _ = replay(B, name, V["rule"])
        paid.append(f + z + V["unit"][2])
    f, z, _, _ = replay(B, "scan", target["scan"]["rule"])
    paid.append(f + z + target["scan"]["unit"][2])
    controls = [
        int(B.total[i]) for i in [0, -1, *rank(np.array([h, target["common"][1]]))]
    ]
    pair = sum(B.ledger(rank(np.asarray([j[3] for j in target["pair"][3]])).tolist()))
    return controls, free, paid, pair


def run(times, inputs):
    result = []
    for target in get("packing", inputs)["work"]:
        n, t, _, _, s = target["size"]
        h = next(
            x["common"][1] for x in old("shorter") if x["n"] == n and x["tick"] == t
        )
        G = pools(n)
        A = Price(n, t, G)
        base = tariff(A, target, h)
        assert base[0][-1] == A.shared[0] and base[-1] == A.pair
        assert base[2][-1] == target["scan"]["unit"][0]
        for seed in SEEDS:
            H = pools(n, seed, "whole")
            assert sorted(H) == sorted(G)
            for name in ("common", "inside"):
                G2 = pools(n, seed, name)
                assert [sorted(g) for g in G2] == [sorted(g) for g in G]
                B = Price(n, t, G2)
                perm = transport(A, B) if name == "common" else None
                policy = tariff(B, target, h)
                free, fit = [], []
                for k, mode in enumerate(("line", "cycle")):
                    free.append(sum(B.leaf(m)[0] for m in B.gaps(k).values()))
                    fit.append(front(B, mode))
                if perm is None:
                    fit.append(front(B, "scan"))
                else:
                    # Transport every query and leaf, preserving the tariff.
                    inv = np.argsort(perm).tolist()

                    def move(T, inv=inv):
                        if len(T) == 3 and type(T[1]) is list:
                            return [inv[T[0]], move(T[1]), move(T[2])]
                        return [inv[i] for i in T]

                    x = target["scan"]
                    T = move(x["rule"])
                    u = replay(B, "scan", T)
                    assert u[:3] == [x["unit"][i] for i in (1, 3, 4)]
                    fit.append({"unit": x["unit"], "rule": T})
                assert all(a <= b for a, b in zip(free, policy[1]))
                assert all(q["unit"][0] <= z for q, z in zip(fit, policy[2]))
                assert B.pair <= policy[-1]
                result.append(
                    {
                        "n": n,
                        "t": t,
                        "seed": seed,
                        "edit": name,
                        "transport": perm,
                        "original": base,
                        "frozen": policy,
                        "refit": [
                            B.shared[0] + s + 1,
                            B.pair,
                            B.oracle,
                            free,
                            [x["unit"] for x in fit],
                        ],
                        "orders": [
                            B.P[B.shared[1]].tolist(),
                            *[x["rule"] for x in fit],
                        ],
                    }
                )
    return result
