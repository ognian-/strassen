"""Common panels after positional damage, with exact finite-field certificates."""

import json
from itertools import product

import numpy as np
from sympy import Matrix

from ..fiftyfive.ulamrank import diagrams
from ..fiftyseven.horizons_geometry import BASE
from ..fiftysix.siteaddress import schedules

P = 1543
F = 195
M = tuple(diagrams(4))
N = len(M)


def integers(x):
    C = np.zeros((sum(x) + 1, N), dtype=np.int64)
    for k, W in enumerate(M):
        for e in product((0, 1), repeat=4):
            C[sum(x[w[z]] for w, z in zip(W, e, strict=True)), k] += (-1) ** sum(e)
    return C


def rref(A, p=P):
    V = A.copy() % p
    piv = []
    for j in range(len(V.T)):
        i = len(piv)
        h = np.flatnonzero(V[i:, j])
        if not len(h):
            continue
        piv.append(j)
        V[[i, i + h[0]]] = V[[i + h[0], i]]
        V[i] = V[i] * pow(int(V[i, j]), -1, p) % p
        z = V[:, j].copy()
        z[i] = 0
        V = (V - z[:, None] * V[i]) % p
        if len(piv) == len(V):
            break
    return V, piv


def series(C):
    R = np.array([pow(F, j, P) for j in range(257)])
    return R[np.arange(1, 129)[:, None] * np.arange(len(C)) % 257] @ C % P


def restore(A, used):
    _, p = rref(A[used])
    if len(p) != len(used):
        return None
    S = A[:, p]
    U, q = rref(np.hstack([S[used], np.eye(len(used), dtype=np.int64)]))
    assert q == list(range(len(used)))
    return S @ U[:, len(used) :] % P


def prices():
    files = json.loads((BASE / "commonlist.json").read_text())
    menu = {key: np.array(files[key]["list"]) - 1 for key in ("joint", "2_4", "3_5")}
    sets = dict(schedules(4))
    E = {}
    orig = []
    moved = {}
    null = {}
    for name in ("2_4", "3_5"):
        origin = 8 * np.arange(8) + sets[name]
        for j, s in [(-1, 0), *product(range(8), (-1, 1))]:
            x = origin.copy()
            x[j] += s
            C = integers(x)
            h = len(rref(C)[1])
            tag = f"{name}/{j}/{s}"
            if h != N:
                ker = Matrix(C.tolist()).nullspace()
                assert len(ker) == N - h
                null[tag] = [list(map(str, v)) for v in ker]
                continue
            moved[tag] = series(C)
            if s == 0:
                orig.append(tag)
                E[tag] = C
    results = {}
    for key, used in menu.items():
        masks = []
        failed = []
        for tag, V in moved.items():
            B = restore(V, used)
            if B is None:
                failed.append(tag)
                continue
            masks.append((tag, B))
        base = np.stack([B for tag, B in masks if tag in orig])
        all_ = np.stack([B for _, B in masks])
        good = np.flatnonzero(np.all(all_ != 0, axis=(0, 2)))
        assert len(good)
        i, j = np.triu_indices(14, 1)
        both = []
        for u, v in zip(*np.triu_indices(len(good), 1), strict=True):
            X = all_[:, good[u]]
            Y = all_[:, good[v]]
            if np.all((X[:, i] * Y[:, j] - X[:, j] * Y[:, i]) % P):
                both = [int(good[u] + 1), int(good[v] + 1)]
                break
        results[key] = {
            "nominal": int(np.all(base != 0, axis=(0, 2)).sum()),
            "spares": (good + 1).tolist(),
            "pair": both,
            "unproved": failed,
        }
    # Blindly using one of two origins: characterize every physical ambiguity.
    D = np.hstack(list(E.values()))
    K = Matrix(D.tolist()).nullspace()
    assert len(K) == 2 * N - len(rref(D)[1])
    rank = 2 * N - len(K)
    V = series(D)
    used = menu["joint"].tolist()
    _, add = rref(V[used + list(range(128))].T)
    assert add[:N] == list(range(N)) and len(add) == rank
    used.extend(i - N for i in add[N:])
    spares = np.flatnonzero(np.all(restore(V, used) != 0, axis=1))
    return {
        "null": null,
        "full": len(moved),
        "results": results,
        "blind": {
            "rank": rank,
            "basis": [list(map(str, k)) for k in K],
            "list": [x + 1 for x in used],
            "spares": (spares + 1).tolist(),
        },
    }
