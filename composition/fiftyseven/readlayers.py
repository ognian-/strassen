"""The nonunit factors prescribe different lower marginal addresses."""

from itertools import combinations

import numpy as np

from ..fiftysix.siteaddress import table
from ..fortyseven.common import get
from ._address import resolve, setup

REQUIRES = ("moreaddresses",)


def insert(B, u, p):
    a = u % p
    while True:
        z = np.flatnonzero(a)
        if not len(z):
            return False
        j = int(z[0])
        b = B.get(j)
        if b is None:
            B[j] = a if a[j] == 1 else (-a) % p
            return True
        a = (a - int(a[j]) * b) % p


def hints(U, m, Y, p):
    first = {}
    ix, base = [], []
    for j, key in enumerate(Y):
        k = first.setdefault(key, j)
        if j != k:
            ix.append(j)
            base.append(k)
    W = U[:, ix] - U[:, base]
    saved = {}
    needed = []
    levels = []
    for j in range(m - 1, -1, -1):
        for r, a in enumerate(W):
            if r.bit_count() == j and insert(saved, a, p) and j < m - 1:
                assert (m - j) % p == 0
                needed.append(r)
        levels.append([j, len(ix) - len(saved)])
    assert levels[-1][1] == 0
    return {"levels": levels, "basis": needed}


def subsets(n):
    T, masks, _, D, _ = table(n // 2)
    I = np.arange(1 << n)[:, None]
    U = ((I & masks) == I).astype(np.int16)
    assert np.array_equal(
        U[[sum(1 << j for j in q) for q in combinations(range(n), n // 2 - 1)]], D
    )
    return T, U, D


def priced(n, info):
    m = n // 2
    T, U, D = subsets(n)
    tables = []
    for w, record in info["raw"]:
        v = setup(n, info["picked"], w)
        bins = (np.arange(n) * (sum(w) + 1) + v)[T].sum(axis=1)
        plan = {p: hints(U, m, bins, p) for p in (2, 3)}
        miss, F = record["raw"]
        assert not miss and set(F) <= {2, 6}
        for p in plan:
            assert plan[p]["levels"][0][1] == sum(x % p == 0 for x in F)
        readings = plan[2]["basis"] + plan[3]["basis"]
        assert all(r > 0 for r in readings)
        assert resolve(np.vstack([D, U[readings]]), bins) == (0, [])
        tables.append((list(w), plan, readings, bins))
    common = tables[1][2]
    two = tables[1][1][2]["basis"]
    three = tables[1][1][3]["basis"]
    mixed = U[two].copy()
    if three:
        mixed[: len(three)] += U[three]
    control = {}
    for w, plan, readings, bins in tables:
        assert resolve(np.vstack([D, mixed]), bins) == (0, [])
        assert resolve(np.vstack([D, U[common]]), bins) == (0, [])
        control["/".join(map(str, w))] = {
            "primes": plan,
            "minimum": len(readings),
            "common": len(common),
        }
    A, B = (t[3] for t in tables)
    assert len(set(zip(A, B, strict=True))) == len(set(A))
    return control


def run(times, inputs):
    old = get("moreaddresses", inputs)
    return {k: priced(int(k), v) for k, v in old.items()}
