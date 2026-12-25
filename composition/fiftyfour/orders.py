"""Cyclic checkpoints at full, constrained and erased integral readback."""

import json
from fractions import Fraction
from pathlib import Path
from subprocess import check_output
from subprocess import run as compile_cpp
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np

from . import _addresses as ad


def census(work, p, c, frozen=False, forced=False, erased=False):
    _, H, _ = ad.panel(p)
    d = H.shape[1]
    row = abs(H) @ (1 << np.arange(d))
    raw = check_output(
        [work],
        text=True,
        input=" ".join(map(str, [p, d, c, int(frozen), int(forced), int(erased), *row]))
        + "\n",
    )
    D = {}
    B = []
    for r in raw.splitlines():
        t, *data = r.split()
        if t == "trials":
            trials = int(data[0])
        elif t == "det":
            det, count = map(int, data)
            D[str(det)] = count
        else:
            assert t == "hit"
            code = data[-1]
            score, cnt, ways, pos, can = map(int, data[:-1])
            orders, R = ad.route(p, code, erased)
            assert len(orders) == c
            assert not frozen or str(p - 1) not in code
            assert not forced or len(code.split(".")[0]) == 1
            X, _ = ad.inverse(p, R[:d])
            assert ad.bound(p, X)["factor"] == score
            if erased:
                assert np.all(abs(X[R[-1]]) == 1)
            B.append([score, cnt, ways, pos, can, code])
    if not erased:
        assert sum(z[2] for z in B) == D.get("1", 0)
    return {"visits": trials, "binary": D, "prices": B}


def rescue(p, code):
    """First occurrence of each distinct address, independent of changed roots."""
    order = list(range(2 * p))
    res = []
    seen = set()
    checkpoints = [order]
    full = (1 << (2 * p)) - 1
    for part in ["", *code.split(".")]:
        if part:
            order = ad.permute(order, part)
            checkpoints.append(order)
        for t in ad.observe(order):
            if t not in seen:
                seen.update([t, t ^ full])
                res.append(t)
    h = ad.physical(p, checkpoints)
    d = ad.panel(p)[1].shape[1]
    assert len(res) == d + 1
    E = ad.inverse(p, res[:d])[0]
    assert np.all(abs(E[res[-1]]) == 1)
    prices = []
    for i in range(d + 1):
        X, _ = ad.inverse(p, res[:i] + res[i + 1 :])
        prices.append(ad.bound(p, X)["factor"])
    assert min(prices) >= d
    return {
        "swaps": len(code.replace(".", "")),
        "orders": len(checkpoints),
        "word": code,
        "addresses": res,
        "deletions": prices,
        "physical": h,
    }


def books(p, kind, cut):
    code = ad.menu(p, kind)
    orders, R = ad.route(p, code)
    d = len(R)
    if kind == "frozen":
        assert len(orders) == cut and format(p - 1, "x") not in code
    else:
        assert len(orders) == (d + p - 1) // p
    count = ad.physical(p, orders)
    X, _A = ad.inverse(p, R)
    price = ad.bound(p, X)
    _, H, _ = ad.panel(p)
    sign = ad.determinant_mod(H[R], 3)
    assert sign in (1, 2)
    if kind == "open" and p > 2:
        # Force the first new answer after just one interchange.
        a, *b = code.split(".")
        assert len(a) > 1
        T, U = ad.route(p, ".".join([a[:1], a[1:], *b]))
        assert sorted(U) == sorted(R) and len(T) == 2 + (d - p - 1 + p - 1) // p
        assert ad.physical(p, T[:2]) == 4 * p
        price["first"] = len(T)
    m = (1 << p) - 1
    distances = [min(v := (r & m).bit_count(), p - v) for r in R]
    return {
        "p": p,
        "readings": d,
        "steps": d - p,
        "orders": len(orders),
        "det": 1 if sign == 1 else -1,
        "physical": count,
        "scale": 4 ** (p - 1),
        "layers": [distances.count(i) for i in range(p // 2 + 1)],
        **price,
    }


def rational():
    # Same cost as the open seven-pair route. Record exact denominator
    # and numerator even when the ratio happens to be an integer.
    out = []
    for q, code in json.loads(Path(__file__).with_name("_orders.json").read_text())[
        "rational"
    ]:
        V, W = ad.route(7, code)
        assert len(V) == 62
        R, _ = ad.inverse(7, W, q)
        t = ad.bound(7, R)
        out.append(
            {
                "multiplier": q,
                "price": str(Fraction(t["factor"], q)),
                "numerator": t,
                "physical": ad.physical(7, V),
            }
        )
    return out


def odd():
    # The least multiplier follows directly from 45 M^{-1} integral and
    # primitive. No numerical determinant is used for this control.
    p = 7
    V, W = ad.route(p, ad.menu(p, "odd"))
    assert all(set(v[:p]) == set(range(p)) for v in V)
    H = ad.panel(p)[1]
    R, _A = ad.inverse(p, W, 45)
    assert ad.determinant_mod(H[W], 2) == 1
    assert ad.determinant_mod(H[W], 3) == ad.determinant_mod(H[W], 5) == 0
    return {
        "orders": len(V),
        "physical": ad.physical(p, V),
        "multiplier": 45,
        "numerator": ad.bound(p, R),
    }


def run(times, inputs):
    result = {}
    t = perf_counter()
    with TemporaryDirectory() as tmp:
        work = str(Path(tmp) / "orders")
        compile_cpp(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                work,
            ],
            check=True,
        )
        for p, c in [(3, 2), (4, 4)]:
            t0 = c + int(p == 4)
            cases = {
                "short": census(work, p, c),
                "extra": census(work, p, c + 1),
                "frozen": census(work, p, t0, True),
                "compulsory": census(work, p, c + 1, forced=True),
            }
            cases["erase"] = [
                census(work, p, k, erased=True) for k in range(c, 6 if p == 4 else 5)
            ]
            assert all(not q["prices"] for q in cases["erase"][:-1])
            cases["short_backup"] = rescue(p, cases["erase"][-1]["prices"][0][-1])
            cases["quick_backup"] = rescue(p, {3: "0213", 4: "035.14325.1346"}[p])
            result[str(p)] = cases
    times["small"] = perf_counter() - t
    t = perf_counter()
    tables = []
    for p in range(2, 8):
        layers, bound = ad.cuts(p)
        tables.append(
            {
                "bands": layers,
                "frozen_bound": bound,
                "open": books(p, "open", bound),
                "frozen": books(p, "frozen", bound),
            }
        )
    negative = odd()
    field = rational()
    times["physical"] = perf_counter() - t
    return {
        "all_six_label_minors": ad.small_minors(),
        "small": result,
        "tables": tables,
        "odd": negative,
        "rational": field,
    }
