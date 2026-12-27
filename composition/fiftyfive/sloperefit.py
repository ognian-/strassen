"""Reprice Pascal partitions against a sweep and probe a rankless directory."""

from hashlib import sha256
from itertools import chain
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyfour._pascalstates import body, calls, check, native, variants
from ..fiftyfour.common import past
from ..fiftyfour.pascaldata import unpack


def limits(h, w, v, D):
    first = max(0, (64 * (D - 1) - h * w) // 22 + 1)
    last = min(h, 1 << v, (64 * D - h * w) // 22)
    if first <= last:
        return first, last
    return None


def global_cost(costs, totals):
    # Possible Hamming weights of unresolved bits. Block queries are independent.
    if len(totals) == 1:
        if totals[0] in (0, len(costs)):
            return 0
        return sum(costs) - max(costs)
    # Any adjacent weights suffice for the all-bits adversary.
    assert any(v + 1 in totals for v in totals)
    return sum(costs)


def probes(a, b, B):
    n = sum(z[0] for z in B)
    k = len(B)
    costs = []
    actual = []
    known = 0
    unresolved = []

    def cap(h, q):
        r, u, v, t = q
        return limits(h, u + v, v, (r * (u + v) + 22 * t + 63) // 64)

    for j, q in enumerate(B[:-1]):
        A = cap(a, q)
        L = cap(b, q)
        if A and L:
            if A[0] <= L[1]:
                unresolved.append(j)
            costs.append(a - A[0] + 1)
            actual.append(int(q[0] == b))
        else:
            assert cap(q[0], q)
            known += int(L is not None)
    if unresolved:
        return {"overlap": unresolved}
    totals = []
    for t in range(len(costs) + 1):
        h = n - a * (k - 1) - (known + t) * (b - a)
        if 0 < h <= b and cap(h, B[-1]):
            totals.append(t)
    assert sum(actual) in totals
    return {"charges": costs, "totals": totals, "exact": global_cost(costs, totals)}


def menu():
    return sorted(
        {
            h
            for t in ("twosizes", "twotariffs")
            for r in past(54, t)
            for q in r[-2:]
            for h in q[:2]
        }
    )


def native_results(folder, streams):
    path = Path(folder) / "prices"
    check_call(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-march=native",
            Path(__file__).with_name("_slopeprices.cpp"),
            "-o",
            path,
        ]
    )
    M = menu()
    a = [len(M), *M]
    for _, _, X in streams:
        a.append(len(X))
        a.extend(chain.from_iterable(z[:2] for z in X))
    return check_output([path], text=True, input=" ".join(map(str, a))).splitlines()


def validate(folder, streams, lines):
    fn = native(folder)
    source = past(54, "pascalstates")["files"]
    rows = []
    seq = iter(lines)
    for j, (n, m, X) in enumerate(streams):
        data = list(map(int, next(seq).split()))
        costs = []
        order = calls(n, m, j, X)
        record = source[j]["models"]["pair.select"]
        stat = probes(*record["lengths"], [r[1:] for r in record["blocks"]])
        for arg in range(6):
            i = arg // 2
            a, b, z, k, *R = map(int, next(seq).split())
            assert len(R) == 5 * k
            S = [R[t : t + 5] for t in range(0, len(R), 5)]
            states = [q for _, q, *_ in S]
            P = [[h, u, v, e] for h, q, u, v, e in S]
            plan = (a, b, z, P)
            base = body(X, states, plan)
            stream = variants(
                base, plan, states, "own" if i == 2 else "select", pin=i != 2
            )
            v, ledger, flags = check(fn, stream, int(i == 2), order)
            assert (
                np.array_equal(v, np.array(X)[:, :2]) and body(v, states, plan) == base
            )
            assert flags == sum(
                1 << l for l, r in enumerate(P[:-1]) if a < b and r[0] == b
            )
            metric = (ledger[1:] + ledger[:1])[:, [1, 2, 3, 8]].tolist()
            words, _comp, _miss, e = metric[2]
            bill = len(stream) + int(i > 0) * words + int(i == 2) * e
            assert bill == z, (j, arg, z, bill, len(stream), words, e)
            assert data[3 + int(i > 0)] <= bill
            costs.append(
                {
                    "plan": [a, b, S],
                    "bytes": len(stream),
                    "cost": z,
                    "digest": sha256(stream).hexdigest(),
                    "metrics": metric,
                    "probes": probes(a, b, P) if a < b else None,
                }
            )
        rows.append(
            {"stream": [n, m, len(X)], "search": data, "old": stat, "fits": costs}
        )
    assert next(seq, None) is None
    return rows


def run(times, inputs):
    S = list(unpack(past(54, "pascaldata")))
    with TemporaryDirectory() as d:
        return {"menu": menu(), "files": validate(d, S, native_results(d, S))}
