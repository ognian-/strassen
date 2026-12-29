"""Choose an extra reading only after the receiving square has changed."""

from math import gcd
from time import perf_counter

import numpy as np

from ..fiftyfive.eightorders import schedule
from ..fiftyfour import _addresses as ad
from ..fiftysix import readback as rb
from ..fortyseven.common import past
from ._rebuilt import Revised, costs


def config(name):
    for data in rb.instruments():
        if name == data[0]:
            return data
    raise KeyError(name)


def ledger(name):
    name, d, A, w, V, labels, base, end = config(name)
    labels = list(map(int, labels))
    base = list(map(int, base))
    old = past(56, "readback")[name]
    j = old["drops"][1][0]
    if end is None:
        first = past(56, "binpairs")[name]["physical"]["append_bin"]
    else:
        first = past(56, name + "pairs")["extra"]
        base = [min(k, 65535 - k) for k in base]
        first = min(first, 65535 - first)
    keep = [labels.index(k) for k in base]
    bought = labels.index(first)
    dropped = keep[j]
    keep[j] = bought
    assert np.array_equal(V[bought], w)
    obj = Revised(A, d, w, j, V)
    assert np.array_equal(V[keep], obj.R)
    assert obj.D == old["drops"][1][2]
    assert obj.Z[dropped] == 1
    assert all(not obj.Z[k] for k in keep)
    lv = old["extensions"]["population0"]["address"]
    pref = labels.index(lv)
    same = gcd(obj.Z[pref], obj.D)
    group = sorted({dropped, *[i for F in obj.winners for i, _, _ in F]})
    if same == 1 and pref not in group:
        group.append(pref)
    data = costs(obj, group, keep)
    docs = []
    for record, col in data:
        i = record["added"]
        record["address"] = labels[i]
        record["charged"] = labels[keep[record["peak"]]]
        record["expensive"] = labels[record["catalogue"]["location"]]
        for kind in ("population", "catalogue"):
            if i == dropped:
                assert record[kind]["cap"] == old[kind]["minimum"][0]
        if i != dropped and end is not None:
            record["trip"] = trip(
                name, end, labels[i], col, record["charged"], obj.D, keep, labels
            )
        docs.append(record)
    by_target = {}
    for F, target in zip(obj.winners, ["population", "catalogue"], strict=True):
        candidates = []
        for i, lo, hi in F:
            r = docs[group.index(i)]
            price = r[target]["cap"]
            assert lo <= price <= hi
            candidates.append((price, r["address"]))
        by_target[target] = sorted(candidates)
    return {
        "first": first,
        "dropped": base[j],
        "pivot": j,
        "square": obj.D,
        "guard": obj.h,
        "eligible": obj.eligible,
        "preferred_index": same,
        "preferred": lv,
        "by_target": by_target,
        "records": docs,
    }


def trip(name, end, added, c, peak, D, keep, labels):
    code = schedule(name)
    orders, _ = ad.route(8, code)
    orders.append(end)
    frozen = name == "frozen"
    distance, steps, phase, i = min(
        (*rb.moves(o, added, frozen), i) for i, o in enumerate(orders)
    )
    p = ad.permute(orders[i], steps)
    assert ad.permute(p, steps[::-1]) == orders[i]
    readings = p[phase:] + p[:phase]
    assert sum(1 << j for j in readings[8:]) == added
    assert ad.physical(8, [p, end]) == 32
    _, H, M = ad.panel(8)
    hist = rb.evaluate(H[M], c)
    d = dict(zip(M.tolist(), hist, strict=True))
    assert d[peak] == D and sum(hist) == 0
    assert all(d[labels[k]] == D * (labels[k] == peak) for k in keep)
    marginal = {}
    for v, z in d.items():
        for j in range(16):
            if v >> j & 1:
                mask = v ^ (1 << j)
                marginal[mask] = marginal.get(mask, 0) + z
    assert not any(marginal.values())
    permuted = sum(((M >> j) & 1) << readings.index(j) for j in range(16))
    X = ad.offsets(8)
    raw = sum(int(t) * v for t, v in zip(permuted + 1, hist, strict=True))
    amount = sum(int(t) * v for t, v in zip(X[permuted], hist, strict=True))
    assert raw == 0 and amount == 4**7 * d[added]
    moves = len(code.replace(".", "")) + 1
    return {
        "revised_moves": moves,
        "checkpoints": len(orders),
        "detour": [distance, steps, phase, i],
        "paid_return": moves + 2 * distance,
        "record_mass": sum(max(v, 0) for v in hist),
        "physical_difference": amount,
        "raw_difference": raw,
    }


def run(times, inputs):
    result = {}
    for name in ("open", "frozen", "8"):
        t = perf_counter()
        result[name] = ledger(name)
        times[name] = perf_counter() - t
    return result
