"""Sharp full inverse prices for the one-extra physical instruments of LV."""

import json
from math import gcd
from time import perf_counter

import numpy as np

from ..fiftyfive import _oddminor as om
from ..fiftyfive import diagonalorders as old
from ..fiftyfive.eightorders import schedule
from ..fiftyfour import _addresses as ad
from ..lv_pilot import diagonals as dl
from ._twominor import PRIOR


def bound(A):
    n = len(A)
    b = np.linalg.inv(A)
    z = 1 << 27
    q = np.rint(z * b).astype(np.int64)
    r = om.exact(A, q) - z * np.eye(n, dtype=int)
    h = int(np.max(abs(q).sum(axis=0)))
    f = int(np.max(abs(r).sum(axis=0)))
    assert f < z
    return h // (z - f) + 1, (q, z, f)


def instruments():
    history = json.loads((PRIOR / "eightorders.json").read_text())
    _, H, M = ad.panel(8)
    for name in ("open", "frozen"):
        data = history[name]
        d = data["minors"]["det_abs"]
        step = data["final_move"]
        O, W = ad.route(8, schedule(name))
        end = ad.permute(O[-1], step)
        w = ad.observe(end)[int(step, 16) % 8]
        assert w == data["new_mask"]
        yield name, d, H[W], H[w], H[M[:6435]], M[:6435], W, end
    history = json.loads((PRIOR / "diagonalorders.json").read_text())
    for p in (6, 7, 8):
        _, H, M = ad.panel(p)
        forms = list(old.measured(p, dl.representatives(p), H, M, False))
        U = np.vstack([u for _, u in forms[: 2 + (p == 8)]])
        I = om.binary(U)[0]
        data = history[str(p)]
        if p == 8:
            data = data["plus_twice"]
        d = data["minors" if p == 8 else "diagonal_certificate"]["det_abs"]
        yield str(p), d, U[I], U[data["added_row"]], U, list(range(len(U))), I, None


def evaluate(V, c):
    out = []
    for row in V:
        out.append(sum(int(row[i]) * c[i] for i in np.flatnonzero(row).tolist()))
    return out


def column(A, i, d):
    e = np.eye(len(A), dtype=np.int64)[[i]]
    u, c = next(om.lifted(A.T, e, d))
    assert d % u == 0
    return [v * (d // u) for v in c]


def sharp(one, z, d, idx, r, rem, h):
    values = []
    for k, (b, w) in enumerate(zip(one, z, strict=True)):
        options = []
        for x in [w, w - d]:
            q, y = divmod(b - x * r, d)
            assert not y
            options.append((abs(q), k, x, q))
        values.append(min(options))
    peak = max(values)
    assert abs(r) - h > peak[0]
    extra = max(abs(t[2]) for t in values)
    assert h * d + rem * extra <= peak[0] * d
    return {"minimum": list(peak), "column": idx, "largest_last": extra}, values


def price(A, w, V, d):
    h, cert = bound(A)
    den, y = next(om.lifted(A, w[None, :], d))
    assert d == den
    j = max(range(len(y)), key=lambda i: abs(y[i]))
    other = max([d] + [abs(t) for i, t in enumerate(y) if i != j])
    idx = next(i for i, t in enumerate(y) if gcd(d, t) == 1)
    first, peak = (column(A, i, d) for i in [idx, j])
    unit = pow(y[idx], -1, d)
    z = [t * unit % d for t in first]
    Z = [t * unit % d for t in evaluate(V, first)]
    a, _ = sharp(peak, z, d, j, y[j], other, h)
    f, score = sharp(evaluate(V, peak), Z, d, j, y[j], other, h * int(abs(V).max()))
    return {"population": a, "catalogue": f}, y, peak, h, z, Z, score, cert


def moves(order, mask, frozen):
    candidates = []
    for step in range(16):
        want = [int((i - step) % 16 >= 8) for i in range(16)]
        if frozen and sum(want[:8]) != (mask & 255).bit_count():
            continue
        O = order.copy()
        word = []
        for i, k in enumerate(want):
            j = next(j for j in range(i, 16) if ((mask >> O[j]) & 1) == k)
            while j > i:
                j -= 1
                word.append(format(j, "x"))
                O[j], O[j + 1] = O[j + 1], O[j]
        assert not frozen or "7" not in word
        candidates.append((len(word), "".join(word), step))
    return min(candidates)


def journey(name, mask, peak, slot):
    orders, W = ad.route(8, schedule(name))
    frozen = name == "frozen"
    cost, word, phase = moves(orders[-1], mask, frozen)
    stop = ad.permute(orders[-1], word)
    near = min((*moves(o, mask, frozen), i) for i, o in enumerate(orders))
    _, H, M = ad.panel(8)
    hist = dict(zip(M.tolist(), evaluate(H[M], peak), strict=True))
    assert hist[W[slot]] and sum(hist.values()) == 0
    assert all(not hist[v] for j, v in enumerate(W) if j != slot)
    marginals = {}
    for v, z in hist.items():
        for i in range(16):
            if v >> i & 1:
                k = v ^ (1 << i)
                marginals[k] = marginals.get(k, 0) + z
    assert not any(marginals.values())
    offsets = ad.offsets(8)
    tests = []
    for j in range(16):
        root = stop[j:] + stop[:j]
        address = sum(1 << k for k in root[8:])
        pred = hist[address]
        shifted = sum((((M >> i) & 1) << root.index(i)) for i in range(16))
        actual = sum(
            int(t) * v for t, v in zip(offsets[shifted], hist.values(), strict=True)
        )
        assert not sum(
            int(t) * v for t, v in zip(shifted + 1, hist.values(), strict=True)
        )
        assert actual == 4**7 * pred
        tests.append([address, pred])
    assert tests[phase][0] == mask
    return {
        "from_old_last": [cost, word, phase],
        "nearest_return_leg": list(near),
        "rotations": tests,
        "positive_half_mass": sum(v for v in hist.values() if v > 0),
    }


def screen(d, V, z, Z, cert):
    """Simultaneously certify population and physical minima over the whole catalogue."""
    q, s, err = cert
    # Evaluate in pieces to stay inside the exact range of binary64.
    hi, lo = np.divmod(q, 1 << 18)
    U = om.exact(V, lo) + (om.exact(V, hi) << 18)
    scale = np.max(abs(U), axis=1).tolist()
    feasible = [j for j, u in enumerate(Z) if gcd(u, d) == 1]
    guard = 1 << 40
    out = []
    for target, coeffs in [("population", z), ("catalogue", Z)]:
        prices = []
        high = None
        for j in sorted(feasible, key=lambda j: scale[j]):
            inv = pow(Z[j], -1, d)
            m = 0
            for v in coeffs:
                qv = v * inv % d
                m = max(m, min(qv, d - qv))
                low = max(m, (scale[j] * m) // (s + err)) - guard
                if high is not None and low > high:
                    break
            else:
                cost = max(m, -((-scale[j] * m) // (s - err))) + guard
                high = cost if high is None else min(high, cost)
                prices.append((j, low, cost))
        out.append((target, [j for j, low, cost in prices if low <= high]))
    return len(feasible), out


def tariffs(name, d, A, V, labels, z, Z, h, score, cert):
    alternatives = {}
    by_address = {int(u): i for i, u in enumerate(labels)}
    free = max(t for t in score if gcd(d, t[2]) == 1)
    i = free[1]
    alternatives["largest"] = i
    alternatives["worst"] = max(score)[1]
    if name in ("open", "frozen"):
        end, _W = ad.route(8, schedule(name))
        final = {int(k, 16) % 8 for k in schedule(name).split(".")[-1]}
        for j in range(15):
            if j % 8 in final or (name == "frozen" and j == 7):
                continue
            word = format(j, "x")
            a = ad.observe(ad.permute(end[-1], word))[j % 8]
            alternatives[word] = by_address[min(a, 65535 - a)]
    count, finalists = screen(d, V, z, Z, cert)
    for target, group in finalists:
        for i, j in enumerate(sorted(group)):
            alternatives[f"{target}{i}"] = j
    candidates = [j for j in alternatives.values() if gcd(Z[j], d) == 1]
    eligible = sorted(set(candidates))
    trials = dict(zip(eligible, om.lifted(A, V[eligible], d), strict=True))
    rates = {}
    for tag, j in alternatives.items():
        record = rates[tag] = {"address": int(labels[j]), "index": gcd(Z[j], d)}
        if j not in trials:
            continue
        den, y = trials[j]
        assert den == d
        r = max([d, *map(abs, y)])
        inv = pow(Z[j], -1, d)
        for label, coeffs, mul in [
            ("population", z, 1),
            ("catalogue", Z, int(abs(V).max())),
        ]:
            m = max(min(inv * u % d, -inv * u % d) for u in coeffs)
            assert h * mul <= (1 << 40)
            gap = 1 << 40
            record[label] = [(r * m) // d - gap, -((-r * m) // d) + gap]
    assert finalists[0][1] == finalists[1][1] and len(finalists[0][1]) == 1
    v = finalists[0][1][0]
    _, y = trials[v]
    j = max(range(len(y)), key=lambda i: abs(y[i]))
    other = max([d] + [abs(t) for i, t in enumerate(y) if i != j])
    col = column(A, j, d)
    unit = pow(Z[v], -1, d)
    route = {}
    for label, b, words, mul in [
        ("population", col, z, 1),
        ("catalogue", evaluate(V, col), Z, int(abs(V).max())),
    ]:
        row, _ = sharp(b, [x * unit % d for x in words], d, j, y[j], other, h * mul)
        low, high = rates["population0"][label]
        assert low <= row["minimum"][0] <= high
        route[label] = row
    return count, rates, route


def run(times, inputs):
    result = {}
    t = perf_counter()
    for name, d, A, w, V, labels, W, _ in instruments():
        out, y, peak, h, z, Z, score, cert = price(A, w, V, d)

        j = out["population"]["column"]
        out["charged_address"] = int(W[j])
        out["largest_physical"] = int(labels[out["catalogue"]["minimum"][1]])
        out["eligible"], out["extensions"], out["optimal"] = tariffs(
            name, d, A, V, labels, z, Z, h, score, cert
        )
        if name in ("open", "frozen"):
            out["route"] = journey(
                name, out["extensions"]["largest"]["address"], peak, j
            )
            final_orders = ad.route(8, schedule(name))[0]
            witness = {}
            for tag, data in out["extensions"].items():
                if tag.startswith(("population", "catalogue")):
                    mask = data["address"]
                    length, batch, phase = moves(
                        final_orders[-1], mask, name == "frozen"
                    )
                    near = min(
                        (*moves(o, mask, name == "frozen"), i)
                        for i, o in enumerate(final_orders)
                    )
                    W2 = ad.permute(final_orders[-1], batch)
                    assert sum(1 << k for k in (W2[phase:] + W2[:phase])[8:]) == mask
                    assert ad.physical(8, [W2]) == 16
                    witness[tag] = [[length, batch, phase], list(near)]
            out["motion"] = witness
        k = min((abs(x), i) for i, x in enumerate(y) if x)[1]
        l = min((abs(x), i) for i, x in enumerate(y) if gcd(d, x) == 1)[1]
        out["drops"] = [[i, int(W[i]), abs(y[i]), gcd(d, y[i])] for i in [k, l]]
        result[name] = out
        times[name] = perf_counter() - t
        t = perf_counter()
    return result
