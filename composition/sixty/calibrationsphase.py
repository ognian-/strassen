"""Common code pairs at arbitrary population size."""

import argparse
import json
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

from ..fiftyeight import calibrations_banks as bm
from ..fiftynine.cohort import three
from ..fiftythree.overlaps import edit
from ..fiftytwo.protocols import codes
from ..fortyseven.common import past


def tables():
    data = past(55, "latebank")["fronts"]
    cases = past(53, "overlaps")["cases"]
    for stop in (0, 1):
        ids = {}
        g = bm.Profiles()
        for i, (k, u, v, f, d, pad, *_) in enumerate(data):
            if f != stop:
                continue
            h, r, w, _, E, _ = cases[k]
            key = tuple(
                g.identify(h | 32, edit(r, w), E, bank, stop, d, pad) for bank in (u, v)
            )
            ids.setdefault(key, []).append(i)
        entries = {pair: [] for pair in ids}
        for A, B in product(codes(3 + stop), codes(3)):
            fees = g.fees(A, B)
            for (p, q), rows in entries.items():
                joint = [
                    (x, y, r + s, i == j)
                    for (i, x, r), (j, y, s) in product(fees[p], fees[q])
                ]
                early = three((x, y, c) for x, y, c, _ in joint)
                late = three((x, y, c) for x, y, c, b in joint if b)
                assert early and late
                rows.append((A, B, early, late))
        for key, rows in entries.items():
            yield ids[key], rows


def dominates(E, D):
    # A common stochastic two by two matrix for every column in E.
    # Check corners of the possible rectangles.
    allowed = [(Q(0), Q(1), Q(0), Q(1))]
    for x, y, c in E:
        new = set()
        for l, h, a, b in allowed:
            for z, t, k in D:
                if k > c:
                    continue
                if x == y:
                    if max(z, t) <= x:
                        new.add((l, h, a, b))
                elif x > y:
                    u = max(l, Q(z - y, x - y))
                    v = max(a, Q(t - y, x - y))
                    if u <= h and v <= b:
                        new.add((u, h, v, b))
                else:
                    u = min(h, Q(z - y, x - y))
                    v = min(b, Q(t - y, x - y))
                    if l <= u and a <= v:
                        new.add((l, u, a, v))
        if not new:
            return None
        allowed = sorted(new)
    return tuple(map(str, allowed[0]))


def bottleneck(E):
    return max(min(x for x, y, c in E), min(y for x, y, c in E))


def high(E, D, k):
    # Raise at most to k. Every chosen replacement must still admit
    # a paid clipping of both peaks down to k or their respective originals.
    cost = []
    for u, v, m in D:
        price = min(
            (c for x, y, c in D if x <= min(u, k) and y <= min(v, k)), default=None
        )
        if price is not None:
            cost.append((u, v, m, price - m))
    for toll in sorted({p for *_, p in cost}):
        if all(
            any(
                u <= max(k, x)
                and v <= max(k, y)
                and m + toll * (max(0, u - x) + max(0, v - y)) <= c
                and p <= toll
                for u, v, m, p in cost
            )
            for x, y, c in E
        ):
            return toll
    return None


def low(E, T, k):
    # A supporting plane beneath one installed pair at adjacent peak caps.
    # A row usable at both caps may also be used with a one-axis lower test.
    for j, D in enumerate(T):
        a = min((c for x, y, c in D if max(x, y) <= k), default=None)
        if a is None:
            continue
        b = min(c for x, y, c in D if max(x, y) <= k + 1)
        for r in range(a - b + 1):
            s = a - b - r
            if all(c >= a + r * (k - x) + s * (k - y) for x, y, c in E):
                return [j, k, a, b, r, s]
        for side in (0, 1):
            # For P≤k+1, lower bound totals by a per job via just one bank.
            u = max(
                [Q(0)]
                + [
                    Q(a - c, t[side] - k - 1)
                    for t in E
                    for c in [t[2]]
                    if t[side] > k + 1
                ]
            )
            if all(t[2] >= a + u * (k + 1 - t[side]) for t in E):
                return [j, k, a, a, side, str(u), "flat"]


def certificate(E, T):
    for j, D in enumerate(T):
        if E == D:
            return ["same", j]
    for j, D in enumerate(T):
        if min(c for x, y, c in D) > min(c for x, y, c in E):
            continue
        ok = dominates(E, D)
        if ok:
            return ["linear", j, *ok]
    begin = bottleneck(E)
    for k in range(begin, begin + 4):
        for j, D in enumerate(T):
            toll = high(E, D, k)
            if toll is not None:
                hi = [j, k, toll]
                break
        else:
            continue
        lo = [low(E, T, r) for r in range(begin, k)]
        if all(lo):
            return ["clipped", hi, lo]
        return ["open", hi, lo]
    return ["open", None, []]


def special(T, idx):
    # Orient the exceptional book. Its cheap action on the high side
    # requires 20, and a delayed first decision precludes 19 on that side.
    A, B, E, D = T[idx]
    cert = high(E, D, 20)
    assert cert is not None
    if min(x for x, y, c in D) == 20:
        X = E
        side = 0
    else:
        assert min(y for x, y, c in D) == 20
        X = [(y, x, c) for x, y, c in E]
        side = 1
    v = min(c for x, y, c in X if (x, y) == (20, 20))
    s = min(c for x, y, c in X if (x, y) == (19, 19)) - v
    assert min(x for x, y, c in X) == 19
    r = min(c for x, y, c in X if (x, y) == (19, 20)) - v
    assert 0 < r < s
    assert (20, 20, v) in D and (19, 19, v + s) in E
    assert all(c >= v + (20 - x) * r + (20 - y) * (s - r) for x, y, c in X)
    # The other feasible book is already blind. Check every
    # candidate on the whole open interval [19,20).
    assert sum(bottleneck(e) < 20 for *_, e, d in T) == 3
    assert min(bottleneck(e) for _, _, e, _ in T) == 19
    for j, (A1, B1, H, F) in enumerate(T):
        if j == idx or H != F or bottleneck(H) != 19 or len(H) != 2:
            continue
        a, b = sorted((max(x, y), c) for x, y, c in H)
        if (a[0], b[0]) != (19, 20):
            continue
        u = b[1]
        q = a[1] - u
        if not any(all(t[2] >= u + q * (20 - t[l]) for t in H) for l in (0, 1)):
            continue
        assert all(
            min(c for x, y, c in e) >= u + q
            for m, (_, _, e, d) in enumerate(T)
            if m not in (idx, j) and bottleneck(e) < 20
        )
        assert s > q and u > v
        return [u, q, v, s, (s - q) // (u - v) + 1, idx, j, side, A, B, A1, B1, E, D, H]
    raise AssertionError


def classify(inputs):
    hist = past(58, "calibrations_banks")
    contrary = {i for i, *_ in hist["changes"]}
    paid = {
        i
        for i, R in enumerate(hist["laws"])
        if min(row[-1] for row in R) < min(row[-2] for row in R)
    }
    assert len(contrary) == len(paid) == 37 and not (paid & contrary)
    result = []
    totals = Counter()
    for ids, T in inputs:
        E = [e for _, _, e, d in T]
        D = [d for _, _, e, d in T]

        def hull(V):
            return bm.front((max(x, y), c) for A in V for x, y, c in A)

        early, late = hull(E), hull(D)
        byprice = [
            (min(c for x, y, c in e), min(c for x, y, c in d)) for _, _, e, d in T
        ]
        m, n = [min(t[i] for t in byprice) for i in [0, 1]]
        reg, j = min((max(x - m, y - n), j) for j, (x, y) in enumerate(byprice))
        lines = bm.front(byprice)
        rec = {"ids": ids, "total": [m, n, reg, T[j][:2], lines]}
        for i in ids:
            R = hist["laws"][i]
            assert bm.price(R, 1, 1) == late and bm.price(R, 1, 0) == early
            assert (i in paid) == (m < n)
            assert lines == bm.front((t[-1], t[-2]) for t in R)
        if early != late:
            rec.update(kind="now", early=early, late=late)
        else:
            tests = [certificate(v, D) for v in E]
            missing = [j for j, z in enumerate(tests) if z[0] == "open"]
            if missing:
                assert len(missing) == 1 and set(ids) <= contrary, (ids, tests)
                rec.update(kind="later", special=special(T, missing[0]))
            else:
                rec.update(kind="stable")
            rec["counts"] = dict(sorted(Counter(t[0] for t in tests).items()))
            rec["nontrivial"] = [
                [j, s] for j, s in enumerate(tests) if s[0] == "clipped"
            ]
        totals[rec["kind"]] += len(ids)
        result.append(rec)
    assert sum(totals.values()) == 936
    return {"totals": dict(totals), "cases": sorted(result, key=lambda r: r["ids"][0])}


def run():
    return classify(tables())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
