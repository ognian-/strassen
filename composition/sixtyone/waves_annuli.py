"""Two lost records before choosing a 14-site generator, and local position changes."""

import argparse
import json
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import breadth_first_order, maximum_flow

from composition.sixty.instruments_lifts import UNITS, setup
from composition.sixty.instruments_sites import BANDS, model, supply

BOOK = Path("artifacts/campaign57/allbank.json")
CAP = 853


def catalogue():
    A, v = setup()
    R = {k: abs((k * A @ v + 10) % 21 - 10) for k in UNITS}
    X = json.loads(BOOK.read_text())["lifts"]
    amounts = np.abs(np.array([x[2] for x in X]) @ A.T)
    for (n, k, u), x in zip(X, amounts, strict=True):
        assert x.sum() == n and not np.any((np.array(u) - k * v) % 21)
    # Distinct classes need space for this 1-Lipschitz distance as well as both masses.
    delta = min(abs(R[i] - R[j]).sum() for i, j in combinations(UNITS, 2))
    clean = 2 * CAP - X[0][0] - delta
    assert clean <= 815
    mixed = min(
        (int(np.maximum(amounts[i], amounts[j]).sum()), i, j)
        for i, j in combinations(range(len(X)), 2)
        if X[i][1] != X[j][1] and max(X[i][0], X[j][0]) <= clean
    )
    assert mixed[0] > CAP
    # In a common class at most 18 nonzero nearest entries can still be active above 815.
    cheap = {}
    eligible = []
    for k, r in R.items():
        edits = sorted(21 - 2 * x for x in r if x)
        atmost = (CAP - 816) // 2
        floor = int(sum(r) + sum(edits[:-atmost]))
        assert floor > CAP
        cheap[k] = floor
        for i, x in enumerate(amounts):
            if X[i][1] != k:
                continue
            val = int(np.maximum(x, r + 2 * (r > 0)).sum())
            if val <= CAP:
                eligible.append([i, k, val, int(x.sum() + 2 * np.count_nonzero(x))])
    pairs = []
    for (i, k, *_), (j, h, *_) in combinations(eligible, 2):
        if k != h:
            continue
        r = R[k]
        threshold = int(
            np.maximum(np.maximum(amounts[i], amounts[j]), r + 2 * (r > 0)).sum()
        )
        assert threshold > CAP
        pairs.append([i, j, threshold])
    assert [i for i, k, q, x in eligible if x <= CAP] == [0]
    return {
        "mixed_distance": int(delta),
        "clean": int(clean),
        "mixed": mixed,
        "floors": cheap,
        "eligible": eligible,
        "pairs": pairs,
    }


def maxshare(C, d, programs):
    # Each nonprogrammable address is an edge. A programmable radius permits
    # a free assignment between *capacities* on the two charts.
    n = len(d)
    m = 2 * n + 2 + len(programs)
    k = m - 2
    R = np.zeros((m, m), dtype=np.int32)
    R[k, :n] = R[n : 2 * n, k + 1] = d
    data = C.copy()
    for i, Q in enumerate(programs, 2 * n):
        data -= Q
        R[:n, i] = Q.sum(axis=1)[:n]
        R[i, n : 2 * n] = Q.sum(axis=0)[:n]
    R[:n, n : 2 * n] = data[:n, :n]
    cs = csr_matrix(R)
    w = maximum_flow(cs, k, k + 1)
    cut = breadth_first_order(cs - w.flow, k, return_predecessors=False)
    assert k + 1 not in cut and w.flow_value == int(
        R[cut].sum() - R[np.ix_(cut, cut)].sum()
    )
    return int(w.flow_value), sorted(cut.tolist())


def newbill(C, d, programs):
    import networkx as nx

    n = len(d)
    R = nx.DiGraph()
    for i, x in enumerate(d):
        R.add_node(i, demand=-int(x))
        R.add_node(i + n, demand=int(x))
    F = C.copy()
    for k, H in enumerate(programs, 1):
        a, b = 2 * k * n, (2 * k + 1) * n
        x = -k
        for i, j in zip(*np.nonzero(H[:n, :n]), strict=True):
            R.add_edge(a + int(i), b + int(j), capacity=int(H[i, j]))
        for i, c in enumerate(H.sum(axis=1)[:n].tolist()):
            R.add_edge(i, a + i, capacity=c)
            R.add_edge(a + i, x, capacity=c, weight=1)
        for j, c in enumerate(H.sum(axis=0)[:n].tolist()):
            R.add_edge(x, b + j, capacity=c)
            R.add_edge(b + j, n + j, capacity=c)
        F -= H
    for i, j in zip(*np.nonzero(F[:n, :n]), strict=True):
        R.add_edge(int(i), n + int(j), capacity=int(F[i, j]))
    best, X = nx.network_simplex(R)
    used = [(i, j, c) for i in X for j, c in X[i].items() if c]
    balance = {i: 0 for i in R.nodes}
    for i, j, c in used:
        assert 0 < c <= R[i][j]["capacity"]
        balance[j] += c
        balance[i] -= c
    assert all(v == R.nodes[i].get("demand", 0) for i, v in balance.items())
    assert sum(c for i, j, c in used if j < 0) == best
    # Verify an integer potential using reverse residual edges.
    pot = {i: 0 for i in R.nodes}
    arcs = []
    for i, j, a in R.edges(data=True):
        if X[i][j] < a["capacity"]:
            arcs.append((i, j, a.get("weight", 0)))
        if X[i][j]:
            arcs.append((j, i, -a.get("weight", 0)))
    for _ in range(len(pot)):
        difference = 0
        for i, j, c in arcs:
            if pot[i] + c < pot[j]:
                pot[j] = pot[i] + c
                difference += 1
        if not difference:
            break
    assert all(pot[i] + c >= pot[j] for i, j, c in arcs)
    return {
        "minimum": int(best),
        "edges": len(used),
        "changed": [
            sum(c for i, j, c in used if j == -t) for t in range(1, len(programs) + 1)
        ],
    }


def search(C, d, blocks, base, cut, one):
    n = len(d)
    q = int(d.sum())
    rads = sorted(blocks, key=one.get)
    ledgers = []

    def record(c):
        A = [i for i in range(n) if i in c]
        B = [i for i in range(n) if i + n not in c]
        U = d[A].sum() + d[B].sum() - q - C[np.ix_(A, B)].sum()
        assert U > 0
        weights = []
        for r in rads:
            P = blocks[r]
            weights.append(
                int(min(P[A, :].sum(), P[:, B].sum()) - P[np.ix_(A, B)].sum())
            )
        ledgers.append((int(U), weights, A, B))

    record(cut)
    for k in range(2, 7):
        for S in combinations(range(len(rads)), k):
            if any(sum(w[i] for i in S) < need for need, w, _, _ in ledgers):
                continue
            R = [rads[i] for i in S]
            T = [blocks[r] for r in R]
            flow, c = maxshare(C, d, T)
            if flow == q:
                return {
                    "order": rads,
                    "cut_count": len(ledgers),
                    "choice": R,
                    "charge": newbill(C, d, T),
                    "constraints": [[a, b] for a, b, _, _ in ledgers],
                }
            record(c)
            assert len(ledgers) < 800
    raise AssertionError


def addresses(a, P, orbit):
    tags = np.full(len(orbit), P.size, dtype=np.int32)
    tags[P.ravel()] = np.arange(P.size)
    rows = []
    tables = {}
    for r, h in supply.rings(a, a + 255, 7):
        steps = (h & -h).bit_length() + 6
        m = 2 << steps
        if steps not in tables:
            y = np.arange(m)
            for _ in range(steps):
                y = supply.shortcut(y)
            tables[steps] = y & 1
        idx = (2 * r - 1) ** 2 + 1 + np.arange(h + 1)
        V = 0
        for i in range(14):
            V = V + ((tables[steps][(idx + i * h) % m]) << i)
        # Direct literal checks at both ends, including the last shifted position.
        X = idx[[0, -1]][:, None] + h * np.arange(14)
        for _ in range(steps):
            X = supply.shortcut(X)
        assert np.array_equal((X & 1) @ (1 << np.arange(14)), V[[0, -1]])
        p = tags[orbit[V]]
        rows.append(
            np.column_stack(
                (np.full(h, r), np.arange(1, h + 1), V[:-1], V[1:], p[:-1], p[1:])
            )
        )
    return np.vstack(rows)


def package(a, P, orbit, d):
    M = addresses(a, P, orbit)
    n = len(d)
    rads = np.unique(M[:, 0]).tolist()

    def matrix(x):
        return np.bincount((n + 1) * x[:, 4] + x[:, 5], minlength=(n + 1) ** 2).reshape(
            n + 1, n + 1
        )

    C = matrix(M)
    blocks = {r: matrix(M[M[:, 0] == r]) for r in rads}
    assert np.array_equal(C, sum(blocks.values()))
    seam = matrix(M[M[:, 1] > 1]).sum(1)[:n]
    assert np.all(seam >= d)
    q = int(d.sum())
    base, cut = maxshare(C, d, [])
    one = {r: q - maxshare(C, d, [blocks[r]])[0] for r in rads}
    return {
        "solution": search(C, d, blocks, base, cut, one),
        "radii": rads,
        "base": 2 * q - base,
        "cut": cut,
        "loss": one,
        "physical_slack": int((seam[d > 0] - d[d > 0]).min()),
    }


def run():
    cat = catalogue()
    _, P, orbit, need = model()
    d = np.repeat(need["first"] + 2 * (need["first"] > 0), 2)
    assert int(d.sum()) == 2 * CAP
    return {"proof": cat, "charts": {a: package(a, P, orbit, d) for a in BANDS}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, separators=(",", ":")) + "\n")
