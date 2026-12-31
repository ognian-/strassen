"""Tied address menus, local equal-byte transpositions, and actual passage reads."""

import argparse
import json
from functools import cache
from hashlib import sha256
from itertools import combinations, pairwise
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyfour._pascalstates import body, check, native, variants
from ..fiftyfour.pascaldata import unpack
from ..fiftynine import sharedlengths as ref
from ..fortyseven.common import past


def schedules(grid, expected):
    C = np.array(grid)
    C = np.where(C < 0, 10**9, C)
    N = 4095
    totals = np.zeros((N + 1, len(C)), np.int64)
    G = [(0, [])]
    for b in range(1, N + 1):
        totals[b] = totals[b & (b - 1)] + C[:, (b & -b).bit_length() - 1]
        G.append(
            (
                int(totals[b].min()),
                np.flatnonzero(totals[b] == totals[b].min()).tolist(),
            )
        )

    @cache
    def solve(z, k):
        if k == 1:
            return G[z][0]
        m = 10**14
        x = (z - 1) & z
        while x:
            if x & (z & -z) and (z - x).bit_count() >= k - 1:
                m = min(m, solve(z - x, k - 1) + G[x][0])
            x = (x - 1) & z
        return m

    def seq(z, k):
        if k == 1:
            for i in G[z][1]:
                yield [(z, i)]
            return
        m = solve(z, k)
        x = (z - 1) & z
        while x:
            if (
                x & (z & -z)
                and (z - x).bit_count() >= k - 1
                and solve(z - x, k - 1) + G[x][0] == m
            ):
                for t in seq(z - x, k - 1):
                    for i in G[x][1]:
                        yield [(x, i)] + t
            x = (x - 1) & z

    orders = [
        list(range(12)),
        sorted(range(12), key=lambda j: (j % 3, j)),
        list(reversed(range(12))),
    ]
    out = []
    for k in range(1, 12):
        data = []
        cost = solve(N, k)
        assert cost == expected[k - 1][0]
        for Z in seq(N, k):
            plan = [next(i for b, i in Z if b & (1 << j)) for j in range(12)]
            assert len(set(plan)) == k
            assert sum(grid[q][i] for i, q in enumerate(plan)) == cost
            data.append(plan)
        out.append([cost, data])
    solve.cache_clear()
    return out, orders


def changes(out, orders, pairs):
    def dist(i, j):
        return sum(a != b for a, b in zip(pairs[i], pairs[j], strict=True))

    def ordercost(v, T):
        return [dist(v[i], v[j]) for i, j in pairwise(T)]

    records = []
    for cost, data in out:
        transitions = []
        for i, j in combinations(range(len(data)), 2):
            D = [k for k in range(12) if data[i][k] != data[j][k]]
            transitions.append([i, j, D, sum(dist(data[i][k], data[j][k]) for k in D)])
        records.append(
            [cost, data, [[ordercost(v, T) for T in orders] for v in data], transitions]
        )
    return records


SWAP = r"""
    // After the ordinary output, emit only the neighboring schedules that tie.
    int p=0;
    for(int j=0;j+2<len;++j) {
       int u=((cut>>j)&1)?b:a, v=((cut>>(j+1))&1)?b:a;
       if (u!=v) {
           int prior=value(p,u)+value(p+u,v);
           int changed=value(p,v)+value(p+v,u);
           assert(changed>=prior);
           if (prior==changed) {
             cout<<"swap "<<j;
             Pick Q;
             value(p,v,&Q);
             cout<<" "<<v;
             for(auto x:Q) cout<<" "<<x;
             value(p+v,u,&Q);
             cout<<" "<<u;
             for(auto x:Q) cout<<" "<<x;
             cout<<"\n";
           }
       }
       p+=u;
    }
    cout<<"end\n";
"""


def witness(pairs, grid, menus):
    files = past(54, "pascaldata")
    records = []
    selected = [(j, sorted({v[j] for _, M in menus for v in M})) for j in range(12)]
    requests = []
    for j, S in selected:
        _, _, n, data, _ = files[j]
        requests.append(f"{n} {len(S)} 1\n")
        requests.append(
            " ".join(map(str, np.frombuffer(bytes.fromhex(data), dtype="<i2").tolist()))
        )
        requests.append("\n" + "".join(f"{pairs[i][0]} {pairs[i][1]}\n" for i in S))
    with TemporaryDirectory() as d:
        folder = Path(d)
        exe = folder / "menus"
        src = folder / "menus.cpp"
        orig = Path(ref.__file__).with_name("_sharedlengths.cpp").read_text()
        assert orig.count("\n  }\n};\nint main") == 1
        src.write_text(
            orig.replace("\n  }\n};\nint main", SWAP + "\n  }\n};\nint main")
        )
        check_output(["g++", "-std=c++20", "-O3", "-o", exe, src])
        lines = iter(
            check_output([exe], input="".join(requests), text=True).splitlines()
        )
        fn = native(folder)
        for (j, S), (_, _, X) in zip(selected, unpack(files), strict=True):
            orders = (
                np.array([len(X)], dtype=np.int32),
                np.arange(len(X), dtype=np.uint16),
            )
            for i in S:
                a, b = pairs[i]
                z, *words = map(int, next(lines).split())
                assert grid[i][j] == z
                V = [words[l : l + 5] for l in range(0, len(words), 5)]

                def read(W, a=a, b=b, z=z, X=X, orders=orders):
                    states = [r[1] for r in W]
                    layout = (a, b, z, [[h, u, v, k] for h, _, u, v, k in W])
                    blob = variants(
                        body(X, states, layout), layout, states, "select", pin=True
                    )
                    assert len(blob) == z
                    recovered, ledger, flags = check(fn, blob, 0, orders)
                    assert np.array_equal(recovered, np.asarray(X)[:, :2])
                    assert flags == sum(
                        1 << l for l, (h, *_) in enumerate(W[:-1]) if h == b
                    )
                    return [sha256(blob).hexdigest(), ledger.tolist()]

                price = read(V)
                moves = []
                while (s := next(lines)) != "end":
                    name, l, *v = s.split()
                    assert name == "swap"
                    w = list(map(int, v))
                    k = int(l)
                    U = [w[:5], w[5:]]
                    assert [r[0] for r in U] == [V[k + 1][0], V[k][0]]
                    W = V[:k] + U + V[k + 2 :]
                    moves.append([k, U, read(W)])
                records.append([j, i, z, V, price, moves])
        assert next(lines, None) is None
    return records


def run():
    old = past(59, "sharedlengths")
    pairs = list(combinations(old["widths"], 2))
    menus, orders = schedules(old["grid"], old["menus"])
    return {
        "orders": orders,
        "plans": changes(menus, orders, pairs),
        "witness": witness(pairs, old["grid"], menus),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
