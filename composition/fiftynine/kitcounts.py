"""Enumerate every smallest common stock, preserving the per-loss charges."""

import json
from collections import Counter
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import numpy as np

from ._binmenu import divisors, minimal
from ._binprices import Instrument

REQUIRES = ("binkit",)


def solver(path):
    source = Path(__file__).with_name("_bincover.cpp").read_text()
    a = "value += y.count();"
    assert source.count(a) == 1
    source = source.replace(
        a,
        a
        + """
    for (int j=0;j<6;j++) {
        U b=y.x[j];
        while (b) {
          cout<<"!";
          for(int k:current) cout<<" "<<k;
          cout<<" "<<p<<" "<<64*j+countr_zero(b)<<"\\n";
          b&=b-1;
        }
    }
    """,
    )
    name = Path(path) / "kits.cpp"
    name.write_text(source)
    exe = Path(path) / "kits"
    check_output(["g++", "-std=c++20", "-O3", "-o", str(exe), str(name)])
    return exe


def exhaustive(exe, n, A):
    B = minimal(A)
    assert B[0] > 0
    data = [f"{n} {len(B)} 7"]
    for s in B:
        data.append(
            " ".join(map(str, [s.bit_count(), *[i for i in range(n) if s >> i & 1]]))
        )
    got = check_output([exe], input="\n".join(data) + "\n", text=True).splitlines()
    runs = []
    winners = set()
    for r in got:
        t = r.split()
        if t[0] == "!":
            kit = tuple(sorted(map(int, t[1:])))
            assert kit not in winners and len(set(kit)) == len(kit)
            winners.add(kit)
        else:
            runs.append(list(map(int, t)))
    d, _nodes, amount, *first = runs[-1]
    assert 3 <= d <= 6 and len(winners) == amount and tuple(sorted(first)) in winners
    assert len(runs) == d and all(z[2] == 0 for z in runs[:-1])
    assert all(len(k) == d and A[:, k].any(axis=1).all() for k in winners)
    return runs, sorted(winners)


def payments(V, g, K):
    n = len(K)
    z = np.full(len(g), n + 1)
    for k in range(1, n + 1):
        for subset in combinations(K, k):
            fixed = np.gcd(g, np.gcd.reduce(V[list(subset)], axis=0)) == 1
            z[fixed] = np.minimum(z[fixed], k)
        if max(z) <= k:
            break
    assert max(z) <= n
    return tuple(int(np.count_nonzero(z == k)) for k in range(1, n + 1))


def count(exe, B, earlier):
    J, R = B.residues()
    extra = sorted(set(range(len(B.U))) - set(B.physical))
    g = np.asarray(B.index, dtype=np.int64)[J]
    V = R[extra].T
    one = np.gcd(V, g[:, None]) == 1
    joint = np.array(
        [v % q != 0 for v, b in zip(V, g, strict=True) for q in divisors(int(b))]
    )
    out = []
    for A, old in zip((one, joint), earlier["stock"][:2], strict=True):
        runs, W = exhaustive(exe, len(extra), A)
        d = runs[-1][0]
        assert old["size"] == d and (old["ways"] is None or old["ways"] == len(W))
        hist = Counter()
        first = {}
        support = Counter()
        for K in W:
            charge = payments(V.T, g, K)
            hist[charge] += 1
            first.setdefault(charge, [extra[k] for k in K])
            support.update(extra[k] for k in K)
        out.append(
            {
                "size": d,
                "count": len(W),
                "visits": [z[1] for z in runs],
                "prices": [[v, hist[v], first[v]] for v in sorted(hist, reverse=True)],
                "usage": sorted(support.items()),
            }
        )
    if out[0]["size"] == out[1]["size"]:
        assert out[0]["count"] == out[1]["prices"][0][1]
    else:
        assert out[1]["prices"][0][0][0] < len(g)
    return {"n": B.n, "clients": len(g), "bills": out}


def run(times=None, inputs=None):
    data = json.loads((inputs / "binkit.json").read_text())
    with TemporaryDirectory() as td:
        exe = solver(td)
        return [count(exe, Instrument(p), g) for p, g in enumerate(data, 6)]
