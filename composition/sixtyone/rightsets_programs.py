"""Measure interaction order and pair legality on explicit positive return diagrams."""

import functools
import operator
from collections import Counter
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixty.rightsets_eleven import det
from .rightsets_common import emit


def expand(ops):
    # A negative partner code means subtraction. Indices start at zero but a
    # partner is encoded as its index plus one to keep its sign available.
    k = [0]
    gates = []
    for i, b in ops:
        a = k[i]
        j = k[abs(b) - 1]
        if a == j:
            assert b > 0
            gates.append((a, None, 1))
            j = len(gates)
        gates.append((a, j, 1 if b > 0 else -1))
        k.append(len(gates))
    return gates, k


def responses(gates):
    n = len(gates)
    values = [1]
    G = [[0] * n]
    rows = []
    for t, (a, b, d) in enumerate(gates, 1):
        assert a != b
        r = [0] * (n + 1)
        r[t] = 1
        r[a] = -1
        v = values[a]
        g = G[a].copy()
        if b is not None:
            r[b] = -d
            v += d * values[b]
            g = [x + d * y for x, y in zip(g, G[b], strict=True)]
        g[t - 1] = 1
        rows.append(r)
        values.append(v)
        G.append(g)
    return rows, values, G


def native(rows):
    # A fresh zero leaf is permitted. It is not a new unobserved variable.
    for i, j in combinations(range(len(rows)), 2):
        for d in (1, -1):
            a = [x + d * y for x, y in zip(rows[i], rows[j], strict=True) if x + d * y]
            if max(map(abs, a)) > 1:
                continue
            if len(a) == 2 or len(a) == 3 and abs(sum(a)) == 1:
                yield i, j, d
                break


def price(n, E):
    """Nested minimum bills for e=1,2. Check both attainments on one cycle."""
    adj = [set() for i in range(n)]
    for i, j, d in E:
        adj[i].add(j)
        adj[j].add(i)
    assert max(map(len, adj)) <= 2
    seen = set()
    P = []
    for i in range(n):
        if i not in seen and len(adj[i]) < 2:
            path = []
            j = i
            while True:
                path.append(j)
                seen.add(j)
                if not adj[j] - seen:
                    break
                j = next(iter(adj[j] - seen))
            P.append(path)
    assert len(seen) == n and min(map(len, P)) == 1
    m = sum(len(p) // 2 for p in P) + int(
        n % 2 and any(len(p) % 2 and len(p) > 1 for p in P)
    )
    ordered = functools.reduce(
        operator.iadd, sorted(P, key=lambda p: (len(p) % 2, len(p))), []
    )
    legal = {(i, j) for i, j, _ in E}
    assert len(E) == len(legal)
    for ofs in range(n):
        O = ordered[ofs:] + ordered[:ofs]
        U = list(zip(O, O[1:] + O[:1], strict=True))
        W = [(min(a, b), max(a, b)) for a, b in U]
        if len(set(W[::2]) & legal) == m and legal <= set(W):
            return ((n + 1) // 2 - m, n - len(E)), O
    raise AssertionError(P)


def verify(ops, p, keep=False):
    g, K = expand(ops)
    r, V, G = responses(g)
    n = len(g)
    assert V[-1] == p and all(v > 0 and v % p for v in V[:-1])
    assert all(0 < abs(a) < p for a in G[-1])
    assert len(ops) == n - sum(j is None for i, j, t in g)
    assert all(
        sum(x * y for x, y in zip(G[-1], col, strict=True)) == v
        for col, v in zip(zip(*r, strict=True), [-p] + [0] * (n - 1) + [1], strict=True)
    )
    E = list(native(r))
    A = [e for e in E if e[2] > 0]
    c, order = price(n, E)
    cc, order2 = price(n, A)
    out = {"n": n, "p": p, "costs": c, "add_costs": cc}
    if keep:
        assert abs(det([v[:-1] for v in r])) == p
        for i, t in enumerate(G[-1]):
            assert abs(det([v[1:-1] for j, v in enumerate(r) if i != j])) == abs(t)
        out.update(
            program=ops,
            values=[V[j] for j in K],
            response=G[-1],
            signed_pairs=E,
            cycle=order,
            add_cycle=order2,
        )
    return out


def reroute(p, j, k):
    from ..sixty.rightsets_eleven import OTHER, STANDARD, shift
    from ..sixty.rightsets_eleven import expand as old

    paths = [path for path in STANDARD + OTHER if path[-1] == p]
    if p == 577:
        paths.reverse()
    E = []
    for path in paths:
        T, V, _G = old(path)
        r = []
        for i, (a, b, c) in enumerate(T, 1):
            t = [int(q == c) - int(q == a) - int(q == b) for q in range(len(V))]
            r.append([v * t[i] for v in t])
        E.append(set(native(r)))
    X, Y = E
    t = shift(2 * j + 1, k)

    def move(e):
        a, b, d = e
        return min(t[a], t[b]), max(t[a], t[b]), d

    Z = {e for e in X if move(e) in Y}
    return {
        "p": p,
        "early": sorted(X),
        "late": sorted(Y),
        "permutation": t,
        "common": sorted(Z),
        "charges": [price(len(T), e) for e in (X, Y, Z)],
        "add_charges": [price(len(T), [u for u in e if u[2] > 0]) for e in (X, Y, Z)],
    }


def contraction(p, path):
    # Long suffix w=x, y=w+x, z=y+d*t versus y'=x+d*t, z=x+y'.
    i, b = path[-2]
    assert b == i + 1 and path[-1][0] == len(path) - 1
    c = path[-1][1]
    short = path[:-2] + [(i, c), (len(path) - 1, i + 1)]
    a, _ = expand(path)
    b, _ = expand(short)
    _, V, G = responses(a)
    _, W, H = responses(b)
    assert V[-1] == W[-1] == p and G[-1][:-1] == H[-1] and G[-1][-1] == G[-1][-2] == 1
    dt = W[-2] - W[-3]
    assert dt % p
    counts = []
    for h in (1, 2, 4):
        # y' mod p from all units w, holding the earlier points fixed.
        # The omitted point y contributes another free factor N.
        scale = p ** (h - 1)
        L = Counter((w + dt) % p for w in range(1, p))
        R = Counter(range(1, p))
        diff = sum(abs(L[x] - R[x]) for x in range(p))
        assert diff == 2
        counts.append([h, scale * (p - 1), scale * diff // 2])
    return {
        "p": p,
        "early": path,
        "short": short,
        "orders": [len(a), len(b)],
        "variation": counts,
    }


def run():
    with TemporaryDirectory() as d:
        exe = Path(d) / "programs"
        check_output(
            ["c++", "-std=c++20", "-O2", Path(__file__).with_suffix(".cpp"), "-o", exe]
        )
        data = check_output([exe], text=True)
    stats = Counter()
    witnesses = {}
    nodes = {}
    contract = {5: contraction(5, [(0, 1), (1, 2), (2, 1)])}
    for l in data.splitlines():
        b, p, *a = map(int, l.split())
        if not b:
            nodes[str(p)] = a[0]
            continue
        path = list(zip(a[::2], a[1::2], strict=True))
        assert len(path) == b
        r = verify(path, p)
        key = (p, r["n"], *r["costs"], *r["add_costs"])
        stats[key] += 1
        if key not in witnesses:
            witnesses[key] = verify(path, p, True)
        if (
            p not in contract
            and path[-2][1] == path[-2][0] + 1
            and path[-1][0] == b - 1
            and abs(path[-1][1]) < b
        ):
            contract[p] = contraction(p, path)
    assert set(contract) == {5, 317, 383, 571, 577, 641, 643, 769}
    return {
        "nodes": nodes,
        "controls": [563, 569],
        "profiles": [[stats[k], witnesses[k]] for k in sorted(stats)],
        "swaps": [contract[p] for p in sorted(contract)],
        "exchange": [
            reroute(p, j, k) for p, j, k in ((383, 1, 7), (577, 3, 6), (769, 1, 8))
        ],
    }


if __name__ == "__main__":
    emit(run)
