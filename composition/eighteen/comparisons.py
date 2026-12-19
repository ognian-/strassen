"""Pack nonzero comparison coordinates and measure online planning."""

from array import array
from math import ceil
from time import perf_counter
from statistics import median
import json
from ..campaign17 import ARCHIVE
from ..seventeen.comparisons import j, encode, solve, prices_from_groups


def sparse(table):
    # Store sorted nonzero positions followed by a sentinel, separately from charges.
    keys = array("I")
    values = array("i")
    for i, c in enumerate(table):
        if c:
            keys.append(i)
            values.append(c)
    keys.append(len(table))
    return keys, values


def unpack(packet):
    keys, values = packet
    which = 0
    end = keys[0]
    for i in range(keys[-1]):
        if i == end:
            yield values[which]
            which += 1
            end = keys[which]
        else:
            yield 0


def run(times, inputs):
    panel = json.loads((ARCHIVE / "schedules.json").read_text())
    g, roots, _ = j.p.graph()
    cal = j.calibration()
    results = []
    for i, (name, record) in enumerate(panel["fresh"].items()):
        rows = j.fresh_batch(i, name)
        if j.record(g, roots, rows) != record["reference"]:
            raise ArithmeticError("trace")
        masks, work, width = j.t.compile_batch(g, roots, rows)
        cost, _ = j.e.charge(g, [dict(zip(j.ascii_lowercase, q)) for q in rows], cal)
        for mode, charges in (("width", width), ("calibrated", cost)):
            batch = masks, work, charges
            times0 = []
            for _ in range(3):
                start = perf_counter()
                greedy = j.t.optimize(batch, "width", True)
                a = perf_counter()
                prices = prices_from_groups(batch)
                b = perf_counter()
                base, values = encode(prices)
                dense = array("i", values)
                c = perf_counter()
                packet = sparse(dense)
                d = perf_counter()
                dense_result = solve(14, dense)
                e = perf_counter()
                winner = solve(14, unpack(packet))
                t = perf_counter()
                if dense_result != winner or array("i", unpack(packet)) != dense:
                    raise ArithmeticError("codec")
                times0.append([a - start, b - a, c - b, d - c, e - d, t - e])
            delta, order, ties = winner
            r = record[mode]
            if (base + delta, list(order), ties, greedy["cost"]) != (
                r["exact"]["cost"],
                r["exact"]["order"],
                r["ties"],
                r["greedy"]["cost"],
            ):
                raise ArithmeticError("oracle")
            extra = greedy["cost"] - base - delta
            v = list(map(median, zip(*times0)))
            measure = dict(seconds=v)
            if extra and mode == "calibrated":
                measure["reuses"] = ceil(1e9 * (v[1] + v[2] + v[3] + v[5] - v[0]) / extra)
            times.setdefault(name, {})[mode] = measure
            results.append(
                dict(
                    name=name,
                    mode=mode,
                    price=base + delta,
                    extra=extra,
                    ties=ties,
                    dense=len(dense) * dense.itemsize,
                    sparse=sum(len(t) * t.itemsize for t in packet),
                )
            )
    return results
