"""Exact angular-frequency ranks with displacement hidden, including defective placements."""

import argparse
import json
from itertools import combinations_with_replacement, product
from math import gcd
from pathlib import Path

import numpy as np

from ..fiftyeight import _horizons_freq as ff

COMMON = [4, 6, 11, 13, 16, 24, 40, 51, 53, 87, 100, 103, 115, 117]
BLIND = COMMON + [1, 2, 3, 5, 7, 8]
EXTEND = BLIND + [j for j in range(1, 129) if j not in BLIND]
PRIME = 257
L = 144


def jets():
    # w^n + w^{-n} as a polynomial of v = w + w^{-1} - 2
    J = np.zeros((L, 34), dtype=np.int64)
    J[0, 0] = 2
    J[1, :2] = [2, 1]
    for j in range(2, L):
        z = 2 * J[j - 1] - J[j - 2]
        z[1:] += J[j - 1, :-1]
        J[j] = z % PRIME
    J[0, 0] = 1  # the constant contributes once
    return J.T.copy()


def geometry():
    dest = {}
    for name, v in ff.schedules(4):
        if name not in ("2_4", "3_5"):
            continue
        for u, s in [(-1, 0), *product(range(8), (-1, 1))]:
            x = 8 * np.arange(8) + v
            x[u] += s
            x -= x.min()
            C = ff.integers(x)
            assert np.array_equal(C, C[::-1])
            ns = 2 * np.arange(len(C)) - sum(x)
            H = np.zeros((L, 14), dtype=np.int64)
            ix = np.flatnonzero((ns >= 0) & C.any(axis=1))
            H[ns[ix]] = C[ix]
            dest[f"{name}/{u}/{s}"] = (x, H)
    assert len(dest) == 34
    return dest


def sparse(H):
    return [{int(i): int(h[i]) for i in np.flatnonzero(h)} for h in H.T]


def pivots(columns):
    # Sparse fraction-free rational elimination
    basis = {}
    independent = []
    for j, a in enumerate(columns):
        while a:
            i = min(a)
            if i not in basis:
                basis[i] = a
                independent.append(j)
                break
            b = basis[i]
            w, z = a[i], b[i]
            new = {k: z * u for k, u in a.items()}
            for k, u in b.items():
                new[k] = new.get(k, 0) - w * u
                if not new[k]:
                    del new[k]
            d = gcd(*new.values())
            a = {k: u // d for k, u in new.items()} if d > 1 else new
    return independent


def readings(x):
    delta = np.array([[x[a] - x[b] for a, b in d] for d in ff.M])
    return np.prod(
        2 * np.sin(np.pi * np.arange(1, 129)[:, None, None] * delta / PRIME), axis=-1
    )


def precheck():
    data = geometry()
    J = jets()
    v = {k: J @ H % PRIME for k, (_, H) in data.items()}
    assert not any(U[:2].any() for U in v.values())
    cols = {k: sparse(H) for k, (_, H) in data.items()}
    ledger = {}
    for a, b in combinations_with_replacement(data, 2):
        j = pivots(cols[a] + cols[b])
        H = np.hstack((v[a], v[b]))[2:, j]
        _, pos = ff.rref(H.T, PRIME)
        ledger[a, b] = j, pos
    return data, ledger


def split_jet(H, mask, r, s):
    return np.vstack((H[:r], H[:s] * mask))


def split_tests(data, ledger):
    J = jets()
    v = {k: (J @ H % PRIME)[2:] for k, (_, H) in data.items()}
    for (a, b), (j, _) in ledger.items():
        pa, pb = [int(sum(data[x][0]) % 2) for x in (a, b)]
        if pa == pb:
            continue
        H = np.hstack((v[a], v[b]))[:, j]
        mask = np.array([(-1) ** (pa if c < 14 else pb) for c in j])
        h = len(j)
        for r in range(1, h):
            V = split_jet(H, mask, r, h - r)
            yield a, b, h, r, h - len(ff.rref(V, PRIME)[1])


def paid(names, ledger, h):
    import networkx as nx

    G = nx.Graph()
    G.add_nodes_from(range(len(names)))
    G.add_edges_from(
        (names.index(a), names.index(b))
        for (a, b), (j, _) in ledger.items()
        if len(j) > h
    )
    cl = max((tuple(sorted(q)) for q in nx.find_cliques(G)), key=lambda c: (len(c), c))
    base = {u: i for i, u in enumerate(cl)}
    deg = dict(G.degree())
    calls = 0

    def put(k):
        nonlocal calls
        calls += 1
        if len(base) == len(names):
            return True
        blocked = {u: {base[v] for v in G[u] if v in base} for u in G if u not in base}
        u = max(blocked, key=lambda u: (len(blocked[u]), deg[u]))
        for c in range(min(k, max(base.values()) + 2)):
            if c in blocked[u]:
                continue
            base[u] = c
            if put(k):
                return True
            del base[u]
        return False

    count = len(cl)
    while not put(count):
        count += 1
    assert all(base[u] != base[v] for u, v in G.edges)
    return {
        "clique": list(cl),
        "colors": count,
        "tag": [base[j] for j in G],
        "visits": calls,
    }


def short_tests(data, ledger, exceptional):
    from itertools import combinations

    out = {}
    for h in range(14, 29):
        menu = EXTEND[: h + 2]
        tested = set()
        corrections = []
        for (a, b), (j, pos) in ledger.items():
            k = len(j)
            if k != h:
                continue
            if pos[-1] == k:
                x, H = data[a]
                G = data[b][1]
                assert (sum(x) - sum(data[b][0])) % 2 == 0
                powers = np.array([pow(ff.F, n, ff.P) for n in range(257)])
                assert pow(ff.F, 257, ff.P) == 1 and ff.F != 1
                for i, q in combinations(menu, 2):
                    keep = np.array([w for w in menu if w not in (i, q)])
                    if (keep @ keep) % 257:
                        continue
                    # At w=-zeta^129 modulo 1543 the common sign can be omitted
                    order = 129 * keep[:, None] * np.arange(L)
                    B = powers[order % 257] + powers[-order % 257]
                    B[:, 0] = 1
                    Z = B @ np.hstack((H, G))[:, j] % ff.P
                    assert len(ff.rref(Z)[1]) == k
                    corrections.append([a, b, i, q])
            if (a, b) in exceptional:
                even = sum(t % 2 == 0 for t in menu)
                tested.update(range(even - 2, even + 1))
                assert not tested.intersection(exceptional[a, b])
        out[h] = {"even": sorted(tested), "extra": corrections}
    for control in [COMMON + [1, 9], list(range(2, 33, 2))]:
        assert all(
            (sum(z * z for z in control) - i * i - j * j) % 257
            for i, j in combinations(control, 2)
        )
    return out


def performance(data, ledger):
    from itertools import combinations

    A = {name: readings(x) for name, (x, _) in data.items()}
    out = {}
    for name in A:
        k = len(ledger[name, name][0])
        entry = {}
        for menu, ix in (
            ("old", COMMON),
            ("first", list(range(1, 15))),
            ("even", list(range(2, 29, 2))),
        ):
            d = np.linalg.svd(A[name][np.array(ix) - 1], compute_uv=False)
            entry[menu] = float(d[0] / d[k - 1])
        out[name] = entry
    X = {}
    for a, b in [("2_4/-1/0", "3_5/-1/0"), ("2_4/-1/0", "2_4/0/-1")]:
        h = len(ledger[a, b][0])
        B = np.hstack((A[a], A[b]))
        U, s, _ = np.linalg.svd(B, full_matrices=False)
        U = U[:, :h]
        controls = {}
        for menu, ix in (
            ("old", EXTEND[: h + 2]),
            ("first", list(range(1, h + 3))),
            ("even", list(range(2, 2 * h + 5, 2))),
        ):
            low = []
            for j, k in combinations(ix, 2):
                v = [u - 1 for u in ix if u not in (j, k)]
                z = float(np.linalg.svd(U[v], compute_uv=False)[-1])
                low.append([z, j, k])
            controls[menu] = {
                "min": min(low),
                "median": float(np.median([w for w, *_ in low])),
            }
        X[f"{a}:{b}"] = {"s": s.tolist(), "measure": controls}
    return out, X


def run():
    data, ledger = precheck()
    names = list(data)
    bad = {}
    n = 0
    for a, b, h, r, d in split_tests(data, ledger):
        n += 1
        if d:
            bad.setdefault((a, b), []).append(r)
    for (a, b), (j, pos) in ledger.items():
        assert pos in (list(range(len(j))), [*range(len(j) - 1), len(j)])
        if sum(data[a][0]) % 2 != sum(data[b][0]) % 2:
            assert pos == list(range(len(j)))
            z = bad.get((a, b), [])
            assert all(i + 1 not in z for i in z)
    checks = short_tests(data, ledger, bad)
    tagged = {h: paid(names, ledger, h) for h in range(14, 29)}
    menu = {}
    for mask in range(8):

        def g(a, mask=mask):
            return tuple(s for i, s in enumerate(a.split("/")) if (mask >> i) & 1)

        menu[mask] = max(
            (len(j), a, b) for (a, b), (j, _) in ledger.items() if g(a) == g(b)
        )
    individual, paired = performance(data, ledger)
    return {
        "names": names,
        "extended": EXTEND[:30],
        "pair": [
            [names.index(a), names.index(b), len(j)]
            for (a, b), (j, _) in ledger.items()
        ],
        "jet_exception": [
            [a, b, len(j)] for (a, b), (j, pos) in ledger.items() if pos[-1] == len(j)
        ],
        "split_checks": n,
        "split_exception": [
            [a, b, len(ledger[a, b][0]), z] for (a, b), z in bad.items()
        ],
        "repairs": checks,
        "disclosed": menu,
        "tags": tagged,
        "individual": individual,
        "paired": paired,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(
        json.dumps(run(), sort_keys=True, indent=2, allow_nan=False) + "\n"
    )
