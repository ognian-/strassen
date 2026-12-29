"""Prices when a missing extra address cannot be requested again."""

from math import gcd
from time import perf_counter

import numpy as np

from ..fiftyfive.eightorders import schedule
from ..fiftyfour import _addresses as ad
from ..fiftysix import readback as rb
from ..fortyseven.common import get
from ._rebuilt import Revised, intervals, ratio
from .rebuilt import config

REQUIRES = ("rebuilt",)


def distances(n, frozen):
    full = 2 * n
    starts = [sum(1 << ((k + i) % full) for i in range(n)) for k in range(full)]
    d = {k: 0 for k in starts}
    for v in starts:
        for i in range(full - 1):
            if frozen and i == n - 1:
                continue
            if (v >> i ^ v >> (i + 1)) & 1:
                w = v ^ (3 << i)
                if w not in d:
                    d[w] = d[v] + 1
                    starts.append(w)
    return d


def paths(name, end, labels):
    orders, _ = ad.route(8, schedule(name))
    orders.append(end)
    d = np.zeros(65536, dtype=np.int16)
    table = distances(8, name == "frozen")
    assert len(table) == 12870
    for v, r in table.items():
        d[v] = r
    L = np.array(labels, dtype=np.int64)
    costs = np.vstack(
        [d[sum(((L >> v) & 1) << i for i, v in enumerate(q))] for q in orders]
    )
    return orders, costs.min(axis=0).tolist()


def individual(d, f, g, x):
    """Minimum response for one requested scalar, including the new slot."""
    opts = []
    for z in [x, x - d]:
        u = [ratio(a - z * b, d) for a, b in zip(f, g, strict=True)] + [z]
        opts.append((max(map(abs, u)), sum(map(abs, u)), u.index(max(u, key=abs)), z))
    price = min(opts)
    assert d * max(d, *map(abs, g)) - max(map(abs, f)) > d * price[0]
    return price


def peak(obj, j, g, targets, values):
    d = obj.D
    bounds = obj.values[1]
    vertex = max(range(len(g)), key=lambda i: abs(g[i]))
    largest = abs(g[vertex])
    second = max([d] + [abs(v) for i, v in enumerate(g) if i != vertex])
    cap = 0
    maximum = 0
    inv = pow(obj.Z[j], -1, d)
    for i, (v, a) in enumerate(zip(targets, values, strict=True)):
        x = v * inv % d
        if x * 2 > d:
            x -= d
        maximum = max(maximum, abs(x))
        h = abs(ratio(a - x * g[vertex], d))
        if h > cap:
            cap = h
            slot = i
    assert (d - maximum) * largest > (cap + bounds) * d
    assert maximum * second + bounds * d <= cap * d
    return [cap, slot, vertex]


def analyze(name, previous):
    _, d, A, w, V, labels, base, end = config(name)
    labels = list(map(int, labels))
    pivot = previous["pivot"]
    obj = Revised(A, d, w, pivot, V)
    lost = labels.index(previous["by_target"]["population"][0][1])
    Z, D = obj.Z, obj.D
    assert gcd(Z[lost], D) == 1
    eligible = [j for j, z in enumerate(Z) if j != lost and gcd(z, D) == 1]
    radii = [None]
    if end is not None:
        orders, cost = paths(name, end, labels)
        radii.extend(range(4))
    tests = []
    todo = set()
    objectives = [[Z[lost]], obj.z, Z]
    for r in radii:
        U = eligible if r is None else [j for j in eligible if cost[j] <= r]
        if not U:
            continue
        groups = intervals(D, Z, objectives, U, obj.values)
        assert all(len(v) >= 1 for v in groups)
        todo |= {j for S in groups for j, _, _ in S}
        tests.append((r, len(U), groups))
    buys = sorted(todo)
    f, *G = list(obj.relations([lost, *buys]))
    H = []
    for g in G:
        k = max(range(len(g)), key=lambda i: abs(g[i]))
        t = np.zeros(len(A), dtype=np.int64)
        t[k] = 1
        H.append(t)
    records = {}
    for j, g, y in zip(buys, G, obj.project(np.stack(H)), strict=True):
        x = Z[lost] * pow(Z[j], -1, D) % D
        sparse = individual(D, f, g, x)
        response = rb.evaluate(V, y)
        row = {
            "address": labels[j],
            "scalar": sparse,
            "population": peak(obj, j, g, obj.z, y),
            "catalogue": peak(obj, j, g, Z, response),
        }
        if end is not None:
            options = [
                (*rb.moves(o, labels[j], name == "frozen"), i)
                for i, o in enumerate(orders)
            ]
            z, word, phase, k = min(options)
            assert z == cost[j]
            order = ad.permute(orders[k], word)
            rotation = order[phase:] + order[:phase]
            assert sum(1 << v for v in rotation[8:]) == labels[j]
            assert ad.permute(order, word[::-1]) == orders[k]
            row["leg"] = [z, word, phase, k]
        records[j] = row
    front = []
    for r, n, groups in tests:
        picks = []
        for u, B in zip(("scalar", "population", "catalogue"), groups, strict=True):
            actual = []
            for j, lo, hi in B:
                val = records[j][u][0]
                assert lo <= val <= hi
                actual.append([val, labels[j]])
            picks.append(min(actual))
        front.append([r, n, picks])
    return {"erased": labels[lost], "prices": front, "readings": list(records.values())}


def run(times, inputs):
    result = {}
    previous = get("rebuilt", inputs)
    for name in previous:
        t = perf_counter()
        result[name] = analyze(name, previous[name])
        times[name] = perf_counter() - t
    return result
