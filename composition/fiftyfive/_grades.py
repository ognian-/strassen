"""Loss rows, unreduced rational maxima and prior certificate checks."""

from fractions import Fraction
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyfour._window import schedule
from ..fortyseven.common import past
from .gradebook import book


def options():
    base = [sum(1 << j for j in v) for v, _ in past(54, "repurchases")["core"]]
    return [s for s in range(1, 1 << 15) if all(s & b for b in base)]


def ledger(data, fee=0):
    return [
        (d, k, np.asarray(a, dtype=np.int64).T)
        for d, k, a in (schedule(t, fee) for t in data)
    ]


def windows(data):
    a = sorted({k for d, k, t in data})
    T = {(d, k): t for d, k, t in data}
    return np.array([np.concatenate([T[d, k] for d in (4, 5)]) for k in a])


def price(roster, arr):
    with TemporaryDirectory() as d:
        path = Path(d) / "price"
        check_call(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).with_name("gradeprices.cpp"),
                "-o",
                path,
            ]
        )
        text = f"{len(roster)} {len(arr)}\n" + " ".join(map(str, roster)) + "\n"
        text += "\n".join(" ".join(map(str, x)) for x in arr.reshape(-1, 15).tolist())
        result = check_output([path], text=True, input=text)
        return np.fromstring(result, dtype=np.int64, sep=" ").reshape(
            len(arr), len(roster), 3
        )


def upper(a):
    return [
        max((Fraction(int(n), int(d)), j, int(i)) for j, (n, d, i) in enumerate(t))
        for t in a.transpose(1, 0, 2)
    ]


def controls(data):
    masks = {(d, k): v for d, k, _, v in past(54, "baskets")["windows"]}
    R = {}
    for d, k, t in data:
        low = t.min(1)
        high = t.max(1)
        w = np.maximum(1, high - low)
        A = high[:, None] - t
        Z = (A == w[:, None]).astype(int)
        assert np.array_equal(Z @ (1 << np.arange(15)), masks[d, k])
        for i in range(len(t)):
            R[d, k, i] = (A[i], w[i], Z[i])
    five = [0, 6, 8, 13, 14]
    first = min(k for (d, k, i), (_, _, z) in R.items() if z[five].all())
    assert first == 5232
    proof = past(54, "firstcap")
    out = []
    for mode, cases in enumerate(proof):
        for j, (end, f, q, primal, active, dual, _) in enumerate(cases):

            def unpack(v):
                return [Fraction(int(x), int(v[1])) for x in v[0]]

            a = unpack(primal)
            b = unpack(dual)
            v = Fraction(*map(int, q))
            assert min(a + b) >= 0 and sum(a) == sum(b) == 1 and float(v) == f

            def values(index, m=mode):
                r, z, s = R[tuple(index)]
                return s.tolist() if m else [Fraction(int(e), int(z)) for e in r]

            U = [values(x) for x in active]
            assert (
                min(
                    sum(p * x for x, p in zip(z, b, strict=True))
                    for z in zip(*U, strict=True)
                )
                == v
            )
            num = list(map(int, primal[0]))
            den = int(primal[1])
            count = 0
            for key, (row, z, s) in R.items():
                if key[1] > end or (j == 2 and key[1] < 5232):
                    continue
                N, D = (s, 1) if mode else (row, int(z))
                c = sum(int(x) * p for x, p in zip(N, num, strict=True))
                assert c * v.denominator <= v.numerator * den * D
                count += 1
            out.append([end, count, len(active)])
    return out


def historical():
    return ledger(book())
