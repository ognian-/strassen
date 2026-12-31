"""Purchasing a physical repair after the loss or before it is known."""

from collections import Counter
from itertools import combinations
from math import gcd, prod
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyfive import _oddminor as om
from ..fortyseven.common import past


def divisors(g):
    # All measured indices are at most 2,874.
    assert 1 < g <= 2874
    for t in range(2, g + 1):
        if g % t == 0:
            yield t
            while not g % t:
                g //= t
            if g == 1:
                return


def minimal(A):
    ordered = sorted(set(om.enc(A)), key=lambda a: (a.bit_count(), a))
    out = []
    for w in ordered:
        if not any(w & q == q for q in out):
            out.append(w)
    return out


def compile_cover(path):
    exe = Path(path) / "menu"
    check_output(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-o",
            str(exe),
            str(Path(__file__).with_name("_bincover.cpp")),
        ]
    )
    return exe


def optimize(exe, n, A, cap):
    B = minimal(A)
    if B[0] == 0:
        return None
    t = [f"{n} {len(B)} {cap}"]
    for s in B:
        t.append(
            " ".join(map(str, [s.bit_count(), *[i for i in range(n) if s >> i & 1]]))
        )
    raw = check_output([exe], input="\n".join(t) + "\n", text=True)
    records = [list(map(int, l.split())) for l in raw.splitlines()]
    price, _nodes, count, *chosen = records[-1]
    assert price == len(records) == len(chosen) == len(set(chosen)) and count > 0
    assert (A[:, chosen].sum(axis=1) > 0).all()
    assert all(r[2:] == [0] for r in records[:-1])
    return {
        "minimum": price,
        "kit": chosen,
        "count": count if price <= cap else None,
        "nodes": [r[1] for r in records],
        "clauses": [len(A), len(B)],
    }


def smallest(values, g):
    # Search all subkits in increasing cardinality. An installed bin
    # index is retained in each receipt.
    for k in range(1, len(list(divisors(g))) + 1):
        for take in combinations(values, k):
            if gcd(g, *(int(y) for x, y in take)) == 1:
                return [int(x) for x, y in take]
    raise ArithmeticError("no correction")


def search(B, J, values, exe, limit=4):
    p = B.p
    installed = B.physical
    spare = np.array(sorted(set(range(len(B.U))) - set(installed)))
    R = values[spare]
    g = np.array(B.index)[J]
    assert np.all((R >= 0) & (R < g))
    one = np.gcd(R, g) == 1
    lengths = [
        v[0]
        for v in past(56, "binpairs")[str(p)]["physical"]["families"][: 2 + int(p == 8)]
    ]
    assert sum(lengths) == len(B.U)
    family = np.searchsorted(np.cumsum(lengths), np.arange(len(B.U)), side="right")
    original = family[np.array(installed)[J]]
    same = family[spare, None] == original[None, :]
    for f in range(len(lengths)):
        assert not B.U[family == f].sum(axis=0).any()
    private = []
    for j, x in enumerate(J):
        q = int(g[j])
        detail = []
        for mask in [one[:, j], one[:, j] & same[:, j]]:
            ok = np.flatnonzero(mask)
            detail.append([len(ok), int(spare[ok[0]]) if len(ok) else None])
        receipt = smallest(
            [(int(t), R[i, j]) for i, t in enumerate(spare) if same[i, j]], q
        )
        private.append([int(x), installed[x], q, *detail, receipt])
    prices = []
    for restrict in (False, True):
        for combine in (False, True):
            panels = []
            options = range(len(lengths)) if restrict else [-1]
            for f in options:
                A = (
                    np.flatnonzero(family[spare] == f)
                    if restrict
                    else np.arange(len(spare))
                )
                W = np.flatnonzero(original == f) if restrict else np.arange(len(J))
                if not len(W):
                    continue
                if combine:
                    demands = np.array(
                        [R[A, j] % q != 0 for j in W for q in divisors(int(g[j]))]
                    )
                else:
                    demands = one[np.ix_(A, W)].T
                ans = optimize(exe, len(A), demands, limit)
                if ans is None:
                    panels.append(None)
                    break
                kit = sorted(int(A[a]) for a in ans["kit"])
                ans["kit"] = [int(spare[a]) for a in kit]
                ans["family"] = f
                charges = [
                    smallest([(int(spare[a]), R[a, j]) for a in kit], int(g[j]))
                    for j in W
                ]
                ans["tariff"] = sorted(Counter(map(len, charges)).items())
                ans["joint"] = [
                    [int(J[j]), r]
                    for j, r in zip(W, charges, strict=True)
                    if len(r) > 1
                ]
                panels.append(ans)
            if None in panels:
                prices.append(None)
            else:
                full = all(a["count"] is not None for a in panels)
                prices.append(
                    {
                        "size": sum(a["minimum"] for a in panels),
                        "ways": prod(a["count"] for a in panels) if full else None,
                        "parts": panels,
                    }
                )
    return {"n": B.n, "families": lengths, "private": private, "stock": prices}


def price(B):
    with TemporaryDirectory() as td:
        return search(B, *B.residues(), compile_cover(td))
